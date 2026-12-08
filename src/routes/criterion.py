from flask import Blueprint, abort, render_template, request

from ..database import db, queries
from ..forms import IntField, validate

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


MOST_FREQUENT_CRITERION_BY_REGION_SPEC = [
    IntField("minimum_sites", "Mínimo de sítios", 20, min=0),
]


@routes.get("/queries/most-frequent-criterion-by-region")
def get_most_frequent_criterion_by_region():
    values, errors = validate(MOST_FREQUENT_CRITERION_BY_REGION_SPEC, request.args)

    region_criteria = [] if errors else queries.most_frequent_criterion_by_region(**values)

    return render_template(
        "queries/most-frequent-criterion-by-region/index.html",
        region_criteria=region_criteria,
        values=values,
        errors=errors,
        spec=MOST_FREQUENT_CRITERION_BY_REGION_SPEC,
        sql=queries.MOST_FREQUENT_CRITERION_BY_REGION_SQL if errors else db.last_sql(),
    )
