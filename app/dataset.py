"""Dataset loading and profiling.

DatasetLoader reads an uploaded CSV, Excel or JSON file with pandas.
DatasetProfile describes the rows without knowing their column names in
advance, so the Data Preview page can show any dataset, including the
instructor-provided one, without code changes.
"""
import math
import os

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".json"}
MAX_PREVIEW_ROWS = 50


class DatasetError(Exception):
    """Raised with a user-friendly message when a dataset cannot be used."""


class DatasetLoader:
    """Loads a dataset file into a list of row dictionaries."""

    def check_file(self, path: str) -> str:
        """Checks done before parsing. Returns the file extension."""
        if not path or not os.path.exists(path):
            raise DatasetError("The data file could not be found.")
        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise DatasetError("Unsupported file type. Please use CSV, XLSX or JSON.")
        if os.path.getsize(path) == 0:
            raise DatasetError("The data file is empty.")
        return ext

    def load(self, path: str) -> list[dict]:
        ext = self.check_file(path)
        import pandas as pd  # imported here so the rest of the site runs without pandas

        readers = {".csv": pd.read_csv, ".xlsx": pd.read_excel, ".json": pd.read_json}
        try:
            df = readers[ext](path)
        except Exception as exc:  # pandas raises many different error types
            raise DatasetError("The file could not be read. Please check it is a valid "
                               f"{ext[1:].upper()} file.") from exc

        df.columns = [str(c).strip() or f"Column {i + 1}" for i, c in enumerate(df.columns)]
        return [self._clean_row(r) for r in df.to_dict(orient="records")]

    @staticmethod
    def _clean_row(row: dict) -> dict:
        """Turn pandas' NaN values into None so templates show them as missing."""
        clean = {}
        for key, value in row.items():
            if isinstance(value, float) and math.isnan(value):
                value = None
            elif isinstance(value, float) and value.is_integer():
                value = int(value)
            clean[key] = value
        return clean


class DatasetProfile:
    """Describes rows without knowing their column names in advance."""

    def __init__(self, rows: list[dict], source: str = "Sample data"):
        self.rows = rows
        self.source = source
        self.columns = self._collect_columns(rows)

    @property
    def preview_rows(self):
        return self.rows[:MAX_PREVIEW_ROWS]

    @staticmethod
    def _collect_columns(rows):
        cols = []
        for row in rows:
            for key in row:
                if key not in cols:
                    cols.append(key)
        return cols

    @staticmethod
    def _is_missing(value):
        return value is None or (isinstance(value, str) and value.strip() == "")

    def column_summary(self):
        """For each column: detected type and number of missing values."""
        summary = []
        for col in self.columns:
            values = [r.get(col) for r in self.rows]
            present = [v for v in values if not self._is_missing(v)]
            if present and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in present):
                kind = "number"
            else:
                kind = "text"
            summary.append({"name": col, "type": kind, "missing": len(values) - len(present)})
        return summary
