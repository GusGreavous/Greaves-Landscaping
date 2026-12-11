"""Data Preview page: upload and display a dataset, and list saved enquiries."""
import os

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from . import get_repo
from ..dataset import SUPPORTED_EXTENSIONS, DatasetError, DatasetLoader, DatasetProfile
from ..sample_data import SAMPLE_DATASET_ROWS

bp = Blueprint("data", __name__)


@bp.route("/", methods=["GET", "POST"])
def preview():
    repo = get_repo()

    if request.method == "POST":
        upload = request.files.get("dataset")
        if upload is None or upload.filename == "":
            flash("Please choose a file to upload.", "error")
            return redirect(url_for("data.preview"))

        filename = secure_filename(upload.filename)
        if os.path.splitext(filename)[1].lower() not in SUPPORTED_EXTENSIONS:
            flash("Unsupported file type. Please use CSV, XLSX or JSON.", "error")
            return redirect(url_for("data.preview"))

        path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        upload.save(path)
        try:
            rows = DatasetLoader().load(path)
        except DatasetError as err:
            flash(str(err), "error")
            return redirect(url_for("data.preview"))

        repo.dataset = DatasetProfile(rows, source=filename)
        flash(f"Loaded {filename}: {len(rows)} rows, {len(repo.dataset.columns)} columns.", "success")
        return redirect(url_for("data.preview"))

    profile = repo.dataset or DatasetProfile(SAMPLE_DATASET_ROWS, source="Built-in SAMPLE data")
    enquiry_rows = [e.to_row() for e in repo.recent_enquiries()]
    return render_template(
        "data/preview.html",
        profile=profile,
        uploaded=repo.dataset is not None,
        enquiry_profile=DatasetProfile(enquiry_rows),
        enquiry_total=repo.enquiry_count(),
    )


@bp.route("/reset", methods=["POST"])
def reset():
    get_repo().dataset = None
    flash("Showing the built-in sample data again.", "info")
    return redirect(url_for("data.preview"))
