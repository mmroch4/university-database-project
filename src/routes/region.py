from flask import Blueprint, abort, render_template

from ..database import queries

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


@routes.get("/queries/recent-regions")
def get_recent_regions():
    regions = queries.regions_with_sites_since()
    return render_template("queries/recent-regions/index.html", regions=regions, sql=queries.REGIONS_WITH_SITES_SINCE_SQL)

