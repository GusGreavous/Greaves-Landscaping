"""Student performance dataset: loading, cleaning, querying, statistics and charts.

Milestone 4 integrates the instructor-provided dataset
(Student_Performance_Dataset.csv). All data work is done in Python with pandas;
charts are drawn with Matplotlib and sent to the page as PNG images.

Classes
    StudentDataset   loads and cleans the file and keeps a CleaningReport
    StudentQuery     search / filter / sort criteria chosen in the GUI
    StudentQueryValidator  checks the criteria typed into the filter form
    StudentStats     statistical summaries of a (filtered) DataFrame
    ChartBuilder     Matplotlib charts returned as base64 PNG strings
"""
import base64
import io
import os
from dataclasses import dataclass, field

from .dataset import DatasetError

# ---------------------------------------------------------------------------
# Dataset structure
# ---------------------------------------------------------------------------
TEXT_COLUMNS = ["Student_ID", "Program", "Grade"]
NUMBER_COLUMNS = {
    # column: (lowest valid value, highest valid value)
    "Academic_Year": (1, 4),
    "Study_Hours_Per_Week": (0, 80),
    "Attendance_Percent": (0, 100),
    "Assignment_Score": (0, 100),
    "Midterm_Score": (0, 100),
    "Final_Exam_Score": (0, 100),
    "Overall_Score": (0, 100),
}
REQUIRED_COLUMNS = TEXT_COLUMNS[:2] + list(NUMBER_COLUMNS) + ["Grade"]
VALID_GRADES = ["A", "B", "C", "D", "F"]

# Friendly labels used in the GUI (column name -> label)
LABELS = {
    "Student_ID": "Student ID",
    "Program": "Program",
    "Academic_Year": "Year",
    "Study_Hours_Per_Week": "Study hrs/wk",
    "Attendance_Percent": "Attendance %",
    "Assignment_Score": "Assignment",
    "Midterm_Score": "Midterm",
    "Final_Exam_Score": "Final exam",
    "Overall_Score": "Overall",
    "Grade": "Grade",
}
SORTABLE = list(LABELS)


@dataclass
class CleaningReport:
    """What happened to the rows while the file was cleaned."""
    rows_read: int = 0
    duplicates_removed: int = 0
    missing_removed: int = 0
    invalid_removed: int = 0
    notes: list = field(default_factory=list)

    @property
    def rows_kept(self):
        return self.rows_read - self.duplicates_removed - self.missing_removed - self.invalid_removed


class StudentDataset:
    """Loads Student_Performance_Dataset.csv into a clean pandas DataFrame."""

    SUPPORTED = {".csv", ".xlsx", ".json"}

    def __init__(self, path):
        self.path = path
        self.report = CleaningReport()
        self.df = self._clean(self._read(path))
        if self.df.empty:
            raise DatasetError("The dataset has no valid records after cleaning.")

    # ----- loading -----
    def _read(self, path):
        import pandas as pd

        if not path or not os.path.exists(path):
            raise DatasetError("The student dataset file could not be found. "
                               "Check that it is in the data folder.")
        ext = os.path.splitext(path)[1].lower()
        if ext not in self.SUPPORTED:
            raise DatasetError("Unsupported file type. Please use CSV, XLSX or JSON.")
        if os.path.getsize(path) == 0:
            raise DatasetError("The dataset file is empty.")
        readers = {".csv": pd.read_csv, ".xlsx": pd.read_excel, ".json": pd.read_json}
        try:
            df = readers[ext](path)
        except Exception as exc:  # pandas raises many error types
            raise DatasetError(f"The file could not be read as {ext[1:].upper()}.") from exc

        df.columns = [str(c).strip() for c in df.columns]
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise DatasetError("The dataset is missing required columns: " + ", ".join(missing_cols))
        if df.empty:
            raise DatasetError("The dataset has a header row but no records.")
        return df[REQUIRED_COLUMNS].copy()

    # ----- cleaning -----
    def _clean(self, df):
        import pandas as pd

        r = self.report
        r.rows_read = len(df)

        # Tidy text values: trim spaces, blank text becomes missing, grade in upper case
        for col in TEXT_COLUMNS:
            df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
        df["Grade"] = df["Grade"].str.upper()

        # Numbers: anything that is not a number becomes missing (NaN)
        for col in NUMBER_COLUMNS:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # 1. duplicates: identical rows, then repeated Student IDs (keep the first)
        before = len(df)
        df = df.drop_duplicates()
        df = df[~(df["Student_ID"].notna() & df["Student_ID"].duplicated())]
        r.duplicates_removed = before - len(df)

        # 2. missing values in any required column
        before = len(df)
        df = df.dropna(subset=REQUIRED_COLUMNS)
        r.missing_removed = before - len(df)

        # 3. invalid values: outside the allowed range or an unknown grade
        before = len(df)
        valid = df["Grade"].isin(VALID_GRADES)
        for col, (low, high) in NUMBER_COLUMNS.items():
            valid &= df[col].between(low, high)
        df = df[valid]
        r.invalid_removed = before - len(df)

        df = df.astype({c: "int64" for c in NUMBER_COLUMNS if c != "Overall_Score"})
        df["Overall_Score"] = df["Overall_Score"].astype(float)
        for col in TEXT_COLUMNS:
            df[col] = df[col].astype(str)

        if r.rows_kept == r.rows_read:
            r.notes.append("No missing, invalid or duplicate records were found.")
        return df.reset_index(drop=True)

    # ----- helpers for the GUI -----
    def programs(self):
        return sorted(self.df["Program"].unique())

    def years(self):
        return sorted(int(y) for y in self.df["Academic_Year"].unique())

    def column_info(self):
        """Attribute name, pandas type and example value for the structure table."""
        return [{"name": c, "label": LABELS[c], "dtype": str(self.df[c].dtype),
                 "example": self.df[c].iloc[0]} for c in self.df.columns]


# ---------------------------------------------------------------------------
# Searching, filtering and sorting
# ---------------------------------------------------------------------------
@dataclass
class StudentQuery:
    keyword: str = ""
    program: str = ""
    year: int | None = None
    grade: str = ""
    min_score: float | None = None
    max_score: float | None = None
    sort: str = "Student_ID"
    order: str = "asc"

    @property
    def is_filtered(self):
        return any([self.keyword, self.program, self.year, self.grade,
                    self.min_score is not None, self.max_score is not None])

    def apply(self, df):
        """Return the rows that match every chosen condition, sorted."""
        result = df
        if self.keyword:  # search by Student ID (full or partial, not case-sensitive)
            kw = self.keyword.lower()
            result = result[result["Student_ID"].str.lower().str.contains(kw, regex=False)]
        if self.program:
            result = result[result["Program"] == self.program]
        if self.year:
            result = result[result["Academic_Year"] == self.year]
        if self.grade:
            result = result[result["Grade"] == self.grade]
        if self.min_score is not None:
            result = result[result["Overall_Score"] >= self.min_score]
        if self.max_score is not None:
            result = result[result["Overall_Score"] <= self.max_score]
        return result.sort_values(self.sort, ascending=(self.order == "asc"), kind="stable")


class StudentQueryValidator:
    """Checks the filter form. Bad values are ignored and explained to the user."""

    MAX_KEYWORD = 10

    def __init__(self, programs, years):
        self.programs = list(programs)
        self.years = list(years)

    @staticmethod
    def _number(raw, label, errors, key):
        raw = (raw or "").strip()
        if raw == "":
            return None
        try:
            value = float(raw)
        except ValueError:
            errors[key] = f"{label} must be a number between 0 and 100."
            return None
        if not 0 <= value <= 100:
            errors[key] = f"{label} must be between 0 and 100."
            return None
        return value

    def validate(self, args):
        errors = {}
        q = StudentQuery()

        q.keyword = args.get("q", "").strip()
        if len(q.keyword) > self.MAX_KEYWORD:
            errors["q"] = f"Search text must be {self.MAX_KEYWORD} characters or fewer."
            q.keyword = ""
        elif q.keyword and not q.keyword.isalnum():
            errors["q"] = (f'"{q.keyword}" is not a valid Student ID. Use letters and '
                           "numbers only, for example S0012.")
            q.keyword = ""

        program = args.get("program", "").strip()
        if program and program not in self.programs:
            errors["program"] = "Unknown program; showing all programs."
        else:
            q.program = program

        year = args.get("year", "").strip()
        if year:
            if year.isdigit() and int(year) in self.years:
                q.year = int(year)
            else:
                errors["year"] = "Academic year must be 1, 2, 3 or 4."

        grade = args.get("grade", "").strip().upper()
        if grade and grade not in VALID_GRADES:
            errors["grade"] = "Grade must be A, B, C, D or F."
        else:
            q.grade = grade

        q.min_score = self._number(args.get("min_score"), "Minimum score", errors, "min_score")
        q.max_score = self._number(args.get("max_score"), "Maximum score", errors, "max_score")
        if q.min_score is not None and q.max_score is not None and q.min_score > q.max_score:
            errors["range"] = (f"Minimum score ({q.min_score:g}) cannot be higher than "
                               f"maximum score ({q.max_score:g}). The score range was ignored.")
            q.min_score = q.max_score = None

        sort = args.get("sort", "Student_ID")
        q.sort = sort if sort in SORTABLE else "Student_ID"
        q.order = "desc" if args.get("order") == "desc" else "asc"
        return q, errors


def to_csv_bytes(df):
    """Return the given records as CSV text (UTF-8 bytes) for download."""
    return df.to_csv(index=False).encode("utf-8")


# ---------------------------------------------------------------------------
# Statistical summaries
# ---------------------------------------------------------------------------
class StudentStats:
    """Summaries of whichever rows are currently selected."""

    SCORE_COLS = ["Assignment_Score", "Midterm_Score", "Final_Exam_Score", "Overall_Score"]

    def __init__(self, df):
        self.df = df

    @property
    def count(self):
        return len(self.df)

    def overall(self):
        s = self.df["Overall_Score"]
        return {"mean": round(s.mean(), 1), "median": round(s.median(), 1),
                "min": round(s.min(), 1), "max": round(s.max(), 1),
                "pass_rate": round((s >= 60).mean() * 100, 1)}

    def grade_distribution(self):
        counts = self.df["Grade"].value_counts()
        total = len(self.df)
        return [{"grade": g, "count": int(counts.get(g, 0)),
                 "percent": round(counts.get(g, 0) / total * 100, 1)} for g in VALID_GRADES]

    def by_program(self):
        g = self.df.groupby("Program")
        table = g.agg(students=("Student_ID", "count"),
                      overall=("Overall_Score", "mean"),
                      final=("Final_Exam_Score", "mean"),
                      hours=("Study_Hours_Per_Week", "mean"),
                      attendance=("Attendance_Percent", "mean"),
                      pass_rate=("Overall_Score", lambda s: (s >= 60).mean() * 100))
        return table.round(1).sort_values("overall", ascending=False).reset_index().to_dict("records")

    def study_hours_bands(self):
        """Average overall score for each band of weekly study hours (trend)."""
        import pandas as pd

        bands = pd.cut(self.df["Study_Hours_Per_Week"], [0, 7, 14, 21, 30, 80],
                       labels=["0-7", "8-14", "15-21", "22-30", "31+"])
        table = self.df.groupby(bands, observed=True)["Overall_Score"].agg(["count", "mean"])
        return [{"band": str(b), "students": int(r["count"]), "mean": round(r["mean"], 1)}
                for b, r in table.iterrows()]

    def correlation(self, col):
        if self.count < 3 or self.df[col].nunique() < 2:
            return None
        return round(self.df[col].corr(self.df["Overall_Score"]), 2)


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
GRADE_COLOURS = {"A": "#1b5e20", "B": "#43a047", "C": "#c0ca33", "D": "#fb8c00", "F": "#c62828"}
BRAND = "#2e5d3a"


class ChartError(Exception):
    """Raised when a chart cannot be drawn."""


class ChartBuilder:
    """Draws Matplotlib charts and returns them as base64 PNG strings."""

    def __init__(self, df):
        self.df = df

    @staticmethod
    def _to_png(fig):
        import matplotlib.pyplot as plt

        buf = io.BytesIO()
        fig.tight_layout()
        fig.savefig(buf, format="png", dpi=110)
        plt.close(fig)
        return base64.b64encode(buf.getvalue()).decode("ascii")

    @staticmethod
    def _figure():
        import matplotlib
        matplotlib.use("Agg")  # draw without a screen (inside the web server)
        import matplotlib.pyplot as plt

        return plt.subplots(figsize=(6.4, 3.8))

    def program_bar(self):
        """Bar chart: average overall score per program."""
        if self.df.empty:
            raise ChartError("There are no records to chart.")
        means = self.df.groupby("Program")["Overall_Score"].mean().sort_values()
        fig, ax = self._figure()
        bars = ax.barh(means.index, means.values, color=BRAND)
        ax.bar_label(bars, fmt="%.1f", padding=3)
        ax.axvline(60, color="#c62828", linestyle="--", linewidth=1, label="Pass mark (60)")
        ax.set_xlim(0, 100)
        ax.set_title("Average overall score by program")
        ax.set_xlabel("Average overall score (%)")
        ax.set_ylabel("Program")
        ax.legend(loc="upper right", fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        return self._to_png(fig)

    def hours_scatter(self):
        """Scatter plot: weekly study hours vs overall score, coloured by grade."""
        import numpy as np

        if len(self.df) < 2:
            raise ChartError("At least two records are needed for the scatter plot.")
        fig, ax = self._figure()
        for grade in VALID_GRADES:
            part = self.df[self.df["Grade"] == grade]
            if not part.empty:
                ax.scatter(part["Study_Hours_Per_Week"], part["Overall_Score"], s=22,
                           color=GRADE_COLOURS[grade], label=f"Grade {grade}", alpha=0.85)
        x, y = self.df["Study_Hours_Per_Week"], self.df["Overall_Score"]
        if x.nunique() > 1:
            slope, intercept = np.polyfit(x, y, 1)
            xs = np.array([x.min(), x.max()])
            ax.plot(xs, slope * xs + intercept, color="#333", linewidth=1.5,
                    label=f"Trend (+{slope:.2f} per hour)")
        ax.set_title("Study hours per week vs overall score")
        ax.set_xlabel("Study hours per week")
        ax.set_ylabel("Overall score (%)")
        ax.legend(fontsize=7, loc="lower right", ncol=2)
        ax.spines[["top", "right"]].set_visible(False)
        return self._to_png(fig)

    def grade_bar(self):
        """Bar chart: number of students per grade."""
        if self.df.empty:
            raise ChartError("There are no records to chart.")
        counts = self.df["Grade"].value_counts().reindex(VALID_GRADES, fill_value=0)
        fig, ax = self._figure()
        bars = ax.bar(counts.index, counts.values, color=[GRADE_COLOURS[g] for g in counts.index])
        ax.bar_label(bars, padding=2)
        ax.set_title("Number of students per grade")
        ax.set_xlabel("Grade")
        ax.set_ylabel("Students")
        ax.spines[["top", "right"]].set_visible(False)
        return self._to_png(fig)
