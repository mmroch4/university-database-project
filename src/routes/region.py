from flask import Blueprint, abort, render_template, request

from ..database import db, queries
from ..forms import IntField, validate

routes = Blueprint("region", __name__)


@routes.get("/region")
def get_regions():
    regions = queries.find_all_regions()
    return render_template("region/index.html", regions=regions)


@routes.get("/region/<int:region_id>")
def get_region_detail(region_id):
    region = queries.find_region_by_id(region_id)
    if region is None:
        abort(404)
    countries = queries.find_countries_by_region(region_id)
    return render_template(
        "region/[region_id]/index.html",
        region=region,
        countries=countries,
    )


REGIONS_WITH_SITES_SINCE_SPEC = [
    IntField("year", "Inscritos desde (ano)", 2000, min=1978),
    IntField("minimum_sites", "Mínimo de sítios", 50, min=0),
]


@routes.get("/queries/regions-with-sites-since")
def get_regions_with_sites_since():
    values, errors = validate(REGIONS_WITH_SITES_SINCE_SPEC, request.args)

    regions = [] if errors else queries.regions_with_sites_since(**values)

    return render_template(
        "queries/regions-with-sites-since/index.html",
        regions=regions,
        values=values,
        errors=errors,
        spec=REGIONS_WITH_SITES_SINCE_SPEC,
        sql=queries.REGIONS_WITH_SITES_SINCE_SQL if errors else db.last_sql(),
    )
