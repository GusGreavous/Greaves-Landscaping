"""Student Data page: view, search, filter, sort, summarise and chart the dataset."""
import math

from datetime import datetime

from flask import Blueprint, Response, current_app, render_template, request

from ..analysis import (LABELS, SORTABLE, VALID_GRADES, ChartBuilder, ChartError,
                        StudentDataset, StudentQueryValidator, StudentStats, to_csv_bytes)
from ..dataset import DatasetError

bp = Blueprint("analysis", __name__)
ROWS_PER_PAGE = 25


def get_dataset():
    """Load the dataset once and keep it on the app. Returns (dataset, error message)."""
    cache = current_app.extensions.setdefault("student_data", {})
    if "dataset" not in cache:
        try:
            cache["dataset"], cache["error"] = StudentDataset(current_app.config["STUDENT_DATASET"]), None
        except DatasetError as err:
            cache["dataset"], cache["error"] = None, str(err)
    return cache["dataset"], cache["error"]


def build_charts(df):
    """Draw each chart separately so one failure does not hide the others."""
    charts, errors = {}, []
    builder = ChartBuilder(df)
    for key, method in [("program", builder.program_bar), ("scatter", builder.hours_scatter),
                        ("grades", builder.grade_bar)]:
        try:
            charts[key] = method()
        except ChartError as err:
            errors.append(str(err))
        except Exception:  # unexpected Matplotlib problem
            current_app.logger.exception("Chart %s failed", key)
            errors.append("A chart could not be drawn. The table and summaries are still correct.")
    return charts, sorted(set(errors))


@bp.route("/")
def dashboard():
    dataset, load_error = get_dataset()
    if dataset is None:
        return render_template("analysis/dashboard.html", load_error=load_error), 503

    query, errors = StudentQueryValidator(dataset.programs(), dataset.years()).validate(request.args)
    results = query.apply(dataset.df)

    # Pagination of the table
    pages = max(1, math.ceil(len(results) / ROWS_PER_PAGE))
    page = request.args.get("page", "1")
    page = int(page) if page.isdigit() and 1 <= int(page) <= pages else 1
    page_rows = results.iloc[(page - 1) * ROWS_PER_PAGE: page * ROWS_PER_PAGE].to_dict("records")

    stats = StudentStats(results) if len(results) else None
    charts, chart_errors = build_charts(results) if len(results) else ({}, [])

    args = {k: v for k, v in request.args.items() if k != "page"}
    return render_template(
        "analysis/dashboard.html",
        dataset=dataset, query=query, errors=errors, results=results,
        rows=page_rows, page=page, pages=pages, args=args,
        stats=stats, charts=charts, chart_errors=chart_errors,
        labels=LABELS, sortable=SORTABLE, grades=VALID_GRADES,
    )


@bp.route("/export.csv")
def export_csv():
    """Download the records that match the current search, filters and sort as a CSV file."""
    dataset, load_error = get_dataset()
    if dataset is None:
        return render_template("analysis/dashboard.html", load_error=load_error), 503
    query, _ = StudentQueryValidator(dataset.programs(), dataset.years()).validate(request.args)
    results = query.apply(dataset.df)
    name = "student_records_{}{}.csv".format(
        "filtered_" if query.is_filtered else "all_", datetime.now().strftime("%Y%m%d_%H%M"))
    return Response(to_csv_bytes(results), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={name}"})
