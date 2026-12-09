from flask import Blueprint, abort, render_template, request

from ..database import db, queries
from ..forms import (
    CRITERION_TYPE_CHOICES,
    IntField,
    MultiSelectField,
    SelectField,
    TextField,
    validate,
)

routes = Blueprint("sites", __name__)


@routes.get("/site")
def get_sites():
    sites = queries.find_all_sites()

    return render_template("site/index.html", title="Sítios", sites=sites)


@routes.get("/site/<int:unique_num>")
def get_site_detail(unique_num):
    site = queries.find_site_by_unique_num(unique_num)

    if site is None:
        abort(404)

    countries = queries.find_countries_by_site(unique_num)
    criterions = queries.find_criteria_by_site(unique_num)
    danger_periods = queries.find_danger_periods_by_site(unique_num)
    dossier = queries.find_dossier_by_site(unique_num)
    secondary_dates = queries.find_secondary_dates_by_site(unique_num)

    return render_template(
        "site/[unique_num]/index.html",
        site=site,
        secondary_dates=secondary_dates,
        countries=countries,
        criterions=criterions,
        danger_periods=danger_periods,
        dossier=dossier,
    )


LARGE_SITES_SPEC = [
    IntField("area", "Área mínima (ha)", 1_000_000, min=0),
    IntField("date_in_from", "Ano de início", 1980, min=1978),
    IntField("date_in_to", "Ano de fim", 1985, min=1978),
]


@routes.get("/queries/large-sites")
def get_large_sites():
    values, errors = validate(LARGE_SITES_SPEC, request.args)

    if not errors and values["date_in_from"] > values["date_in_to"]:
        errors["date_in_to"] = "O ano de fim tem de ser ≥ ao ano de início."

    sites = [] if errors else queries.large_sites(**values)

    return render_template(
        "queries/large-sites/index.html",
        sites=sites,
        values=values,
        errors=errors,
        spec=LARGE_SITES_SPEC,
        sql=queries.LARGE_SITES_SQL if errors else db.last_sql(),
    )


SITES_WITH_NAME_CONTAINING_SPEC = [
    TextField("word", "Palavra no nome", "Cathedral", max_length=100),
]


@routes.get("/queries/sites-with-name-containing")
def get_sites_with_name_containing():
    values, errors = validate(SITES_WITH_NAME_CONTAINING_SPEC, request.args)

    sites = [] if errors else queries.find_sites_with_names_containing(**values)

    return render_template(
        "queries/sites-with-name-containing/index.html",
        sites=sites,
        values=values,
        errors=errors,
        spec=SITES_WITH_NAME_CONTAINING_SPEC,
        sql=queries.SITES_WITH_NAME_CONTAINING_SQL if errors else db.last_sql(),
    )


SITES_IN_DANGER_SINCE_SPEC = [
    IntField("year", "Em perigo desde (ano)", 2015, min=1978),
]


@routes.get("/queries/sites-in-danger-since")
def get_sites_in_danger_since():
    values, errors = validate(SITES_IN_DANGER_SINCE_SPEC, request.args)

    sites = [] if errors else queries.sites_in_danger_since(**values)

    return render_template(
        "queries/sites-in-danger-since/index.html",
        sites=sites,
        values=values,
        errors=errors,
        spec=SITES_IN_DANGER_SINCE_SPEC,
        sql=queries.IN_DANGER_SINCE_SQL if errors else db.last_sql(),
    )


def country_name_choices():
    return [(c["Name"], c["Name"]) for c in queries.find_all_countries()]


SITES_IN_COUNTRIES_WITH_CRITERION_TYPE_SPEC = [
    MultiSelectField("country_names", "Países", ["Portugal", "Spain"], country_name_choices),
    SelectField("criterion_type", "Tipo de critério", "N", CRITERION_TYPE_CHOICES),
]


@routes.get("/queries/sites-in-countries-with-criterion-type")
def get_sites_in_countries_with_criterion_type():
    values, errors = validate(SITES_IN_COUNTRIES_WITH_CRITERION_TYPE_SPEC, request.args)

    sites = [] if errors else queries.sites_in_countries_with_criterion_type(**values)

    return render_template(
        "queries/sites-in-countries-with-criterion-type/index.html",
        sites=sites,
        values=values,
        errors=errors,
        spec=SITES_IN_COUNTRIES_WITH_CRITERION_TYPE_SPEC,
        sql=queries.sites_in_countries_with_criterion_type_sql(
            values.get("country_names", SITES_IN_COUNTRIES_WITH_CRITERION_TYPE_SPEC[0].default)
        )
        if errors
        else db.last_sql(),
        criterion_types=dict(CRITERION_TYPE_CHOICES),
    )


@routes.get("/queries/sites-by-decade")
def get_sites_by_decade():
    decades = queries.sites_by_decade()
    return render_template(
        "queries/sites-by-decade/index.html", decades=decades, sql=queries.SITES_BY_DECADE_SQL
    )
