from flask import Blueprint, abort, render_template

from ..database import queries

routes = Blueprint("country", __name__)


@routes.get("/country")
def get_countries():
    countries = queries.find_all_countries()
    return render_template("country/index.html", countries=countries)


@routes.get("/country/<int:country_id>")
def get_country_detail(country_id):
    country = queries.find_country_by_id(country_id)
    if country is None:
        abort(404)
    sites = queries.find_sites_by_country(country_id)
    return render_template(
        "country/[country_id]/index.html",
        country=country,
        sites=sites,
    )


@routes.get("/queries/countries-without-natural-sites")
def get_countries_without_natural_sites():
    countries = queries.countries_without_criterion_type("N")
    return render_template(
        "queries/countries-without-natural-sites/index.html",
        countries=countries,
        sql=queries.COUNTRIES_WITHOUT_CRITERION_TYPE_SQL
    )


@routes.get("/queries/countries-with-only-natural-sites")
def get_countries_with_only_natural_sites():
    countries = queries.countries_with_only_criterion_type("N")
    return render_template(
        "queries/countries-with-only-natural-sites/index.html",
        countries=countries,
        sql=queries.COUNTRIES_WITH_ONLY_CRITERION_SQL
    )


@routes.get("/queries/top-countries")
def get_top_countries():
    countries = queries.top_countries_by_site_count()
    return render_template(
        "queries/top-countries/index.html",
        countries=countries,
        sql=queries.TOP_COUNTRY_BY_SITE_SQL
    )