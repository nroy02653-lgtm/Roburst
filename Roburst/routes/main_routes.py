"""
Main page rendering routes.
"""
from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/selection")
def selection():
    return render_template("selection.html")


@main_bp.route("/filtering")
def filtering():
    return render_template("filtering.html")


@main_bp.route("/experiments")
def experiments():
    return render_template("experiments.html")


@main_bp.route("/methodology")
def methodology():
    return render_template("methodology.html")
