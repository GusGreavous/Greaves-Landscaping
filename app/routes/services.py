from flask import Blueprint, abort, render_template

from . import get_repo

bp = Blueprint("services", __name__)


@bp.route("/")
def service_list():
    return render_template("services/list.html", services=get_repo().all_services())


@bp.route("/<slug>")
def service_detail(slug):
    service = get_repo().find_service(slug)
    if service is None:
        abort(404)
    return render_template("services/detail.html", service=service)
