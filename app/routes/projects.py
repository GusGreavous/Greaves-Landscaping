from flask import Blueprint, abort, render_template, request

from . import get_repo
from ..validation import SearchValidator

bp = Blueprint("projects", __name__)


@bp.route("/")
def project_list():
    repo = get_repo()
    validator = SearchValidator(repo.project_categories())
    query, errors = validator.validate(request.args)
    results = repo.search_projects(query["q"], query["category"])
    return render_template(
        "projects/list.html",
        projects=results,
        categories=repo.project_categories(),
        query=query,
        errors=errors,
        total=len(repo.all_projects()),
    )


@bp.route("/<slug>")
def project_detail(slug):
    project = get_repo().find_project(slug)
    if project is None:
        abort(404)
    return render_template("projects/detail.html", project=project)
