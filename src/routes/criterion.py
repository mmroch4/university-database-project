from flask import Blueprint, abort, render_template

from ..database import queries

routes = Blueprint("criterion", __name__)


@routes.get("/criterion")
def get_criteria():
    criteria = queries.find_all_criteria()
    return render_template("criterion/index.html", criteria=criteria)


@routes.get("/criterion/<int:criterion_num>")
def get_criterion_detail(criterion_num):
    criterion = queries.find_criterion_by_num(criterion_num)
    if criterion is None:
        abort(404)
    sites = queries.find_sites_by_criterion(criterion_num)
    return render_template(
        "criterion/[criterion_num]/index.html",
        criterion=criterion,
        sites=sites,
    )


@routes.get("/queries/most-frequent-criterion")
def get_most_frequent_criterion():
    region_criteria = queries.most_frequent_criterion_by_region()
    return render_template(
        "queries/most-frequent-criterion/index.html",
        region_criteria=region_criteria,
        sql=queries.MOST_FREQUENT_CRITERION_BY_REGION_SQL
    )
