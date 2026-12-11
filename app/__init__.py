"""Application factory for the Greaves Landscaping website."""
import os

from flask import Flask, flash, redirect, render_template, url_for

from .repository import ContentRepository


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    if app.config.get("TESTING") and os.path.exists(app.config["DATABASE"]):
        os.remove(app.config["DATABASE"])  # start each test run with an empty database

    # One shared repository: sample projects/services + SQLite enquiries
    app.extensions["repo"] = ContentRepository(app.config["DATABASE"])

    from .routes.main import bp as main_bp
    from .routes.projects import bp as projects_bp
    from .routes.services import bp as services_bp
    from .routes.contact import bp as contact_bp
    from .routes.data import bp as data_bp
    from .routes.analysis import bp as analysis_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(services_bp, url_prefix="/services")
    app.register_blueprint(contact_bp, url_prefix="/contact")
    app.register_blueprint(data_bp, url_prefix="/data")
    app.register_blueprint(analysis_bp, url_prefix="/students")

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(413)
    def too_large(_error):
        flash("That file is larger than the 5 MB limit.", "error")
        return redirect(url_for("data.preview"))

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("500.html"), 500

    return app
