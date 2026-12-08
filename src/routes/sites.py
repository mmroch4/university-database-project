from flask import Blueprint, abort, render_template

from ..database import queries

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

    return render_template(
        "site/[unique_num]/index.html",
        site=site,
        countries=countries,
        criterions=criterions,
        danger_periods=danger_periods,
        dossier=dossier,
    )


@routes.get("/queries/large-sites")
def get_large_sites():
    sites = queries.large_sites()
    return render_template("queries/large-sites/index.html", sites=sites, sql=queries.LARGE_SITES_SQL)


@routes.get("/queries/cathedral-sites")
def get_cathedral_sites():
    sites = queries.find_sites_with_names_containing(word="Cathedral")
    return render_template("queries/cathedral-sites/index.html", sites=sites, sql=queries.SITES_WITH_NAME_CONTAINING_SQL)


@routes.get("/queries/in-danger-since-2015")
def get_sites_in_danger_since_2015():
    sites = queries.sites_in_danger_since()
    return render_template("queries/in-danger-since-2015/index.html", sites=sites, sql=queries.IN_DANGER_SINCE_SQL)


@routes.get("/queries/iberian-natural-sites")
def get_iberian_natural_sites():
    sites = queries.sites_in_countries_with_criterion_type()
    return render_template("queries/iberian-natural-sites/index.html", sites=sites, sql=queries.sites_in_countries_with_criterion_type_sql())


@routes.get("/queries/sites-by-decade")
def get_sites_by_decade():
    decades = queries.sites_by_decade()
    return render_template("queries/sites-by-decade/index.html", decades=decades, sql=queries.SITES_BY_DECADE_SQL)
