from flask import Blueprint, render_template

from . import get_repo

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    repo = get_repo()
    return render_template(
        "home.html",
        projects=repo.all_projects(),
        services=repo.all_services(),
    )
