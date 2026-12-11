from flask import Blueprint, flash, redirect, render_template, request, url_for

from . import get_repo
from ..models import Enquiry
from ..validation import EnquiryValidator

bp = Blueprint("contact", __name__)


@bp.route("/")
def contact_page():
    return render_template("contact/contact.html")


@bp.route("/form", methods=["GET", "POST"])
def contact_form():
    repo = get_repo()
    service_names = [s.title for s in repo.all_services()] + ["Not sure yet"]
    data, errors = {}, {}

    if request.method == "POST":
        validator = EnquiryValidator(service_names)
        data, errors = validator.validate(request.form)
        if not errors:
            repo.add_enquiry(Enquiry(**data))
            flash(f"Thanks {data['name']}! Your enquiry has been received. "
                  "We'll be in touch within 2 business days.", "success")
            return redirect(url_for("contact.thanks"))
        flash("Please fix the highlighted fields and try again.", "error")

    status = 400 if errors else 200
    return render_template("contact/form.html", data=data, errors=errors,
                           services=service_names), status


@bp.route("/thanks")
def thanks():
    latest = get_repo().recent_enquiries(limit=1)
    return render_template("contact/thanks.html", enquiry=latest[0] if latest else None)
