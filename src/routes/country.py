from flask import Blueprint, abort, render_template, request

from ..database import db, queries
from ..forms import CRITERION_TYPE_CHOICES, IntField, SelectField, validate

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


CRITERION_TYPE_SPEC = [
    SelectField("criterion_type", "Tipo de critério", "N", CRITERION_TYPE_CHOICES),
]


@routes.get("/queries/countries-without-criterion-type")
def get_countries_without_criterion_type():
    values, errors = validate(CRITERION_TYPE_SPEC, request.args)

    countries = [] if errors else queries.countries_without_criterion_type(**values)

    return render_template(
        "queries/countries-without-criterion-type/index.html",
        countries=countries,
        values=values,
        errors=errors,
        spec=CRITERION_TYPE_SPEC,
        sql=queries.COUNTRIES_WITHOUT_CRITERION_TYPE_SQL if errors else db.last_sql(),
        criterion_types=dict(CRITERION_TYPE_CHOICES),
    )


@routes.get("/queries/countries-with-only-criterion-type")
def get_countries_with_only_criterion_type():
    values, errors = validate(CRITERION_TYPE_SPEC, request.args)

    countries = [] if errors else queries.countries_with_only_criterion_type(**values)

    return render_template(
        "queries/countries-with-only-criterion-type/index.html",
        countries=countries,
        values=values,
        errors=errors,
        spec=CRITERION_TYPE_SPEC,
        sql=queries.COUNTRIES_WITH_ONLY_CRITERION_SQL if errors else db.last_sql(),
        criterion_types=dict(CRITERION_TYPE_CHOICES),
    )


TOP_COUNTRIES_BY_SITE_COUNT_SPEC = [
    IntField("limit", "Número de países", 10, min=1),
]


@routes.get("/queries/top-countries-by-site-count")
def get_top_countries_by_site_count():
    values, errors = validate(TOP_COUNTRIES_BY_SITE_COUNT_SPEC, request.args)

    countries = [] if errors else queries.top_countries_by_site_count(**values)

    return render_template(
        "queries/top-countries-by-site-count/index.html",
        countries=countries,
        values=values,
        errors=errors,
        spec=TOP_COUNTRIES_BY_SITE_COUNT_SPEC,
        sql=queries.TOP_COUNTRY_BY_SITE_SQL if errors else db.last_sql(),
    )
