from flask import Blueprint, redirect, render_template, request, url_for

from ..database import db, queries

routes = Blueprint("sites", __name__)

# @routes.route("/", methods=["GET", "POST"])
# def index():
#     conn = db.get_db()
#     erro = None
#     if request.method == "POST":
#         try:
#             conn.execute(
#                 "INSERT INTO users (username) VALUES (?)",
#                 (request.form["username"].strip(),),
#             )
#             conn.commit()
#             return redirect(url_for("users.index"))  # ← era url_for("index")
#         except conn.IntegrityError:
#             erro = "Esse username já existe."
#     users = conn.execute("SELECT id, username FROM users ORDER BY username").fetchall()
#     return render_template("index.html", users=users, erro=erro)


#@routes.get("/sites")
#def list_sites():
#    rows = db.get_db().execute("""SELECT * FROM sites""").fetchall()
#    return [dict(r) for r in rows]

@routes.get("/sitios-grandes")
def sitios_grandes():
    rows = queries.sitios_grandes_1980_1985()
    return render_template("sitios_grandes.html", rows=rows)


@routes.get("/nome-cathedral")
def nome_cathedral():
    rows = queries.nome_com_cathedral()
    return render_template("nome_cathedral.html", rows=rows)


@routes.get("/perigo-2015")
def perigo_2015():
    rows = queries.perigo_desde_2015()
    return render_template("perigo_2015.html", rows=rows)
from flask import Blueprint, abort, render_template, request

from ..database import queries

routes = Blueprint("sites", __name__)


@routes.get("/")
def index():
    termo = request.args.get("q", "").strip()
    resultados_pesquisa = queries.pesquisar_sitios(termo) if termo else None
    return render_template(
        "index.html",
        termo=termo,
        resultados_pesquisa=resultados_pesquisa,
    )


# --- Entidades: /<entidade> e /<entidade>/<id> ---

@routes.get("/site")
def list_sites():
    sites = queries.listar_sites()
    return render_template("entity_list.html", titulo="Sítios", entidade="site", items=sites)


@routes.get("/site/<int:uniq_num>")
def detail_site(uniq_num):
    site = queries.detalhe_site(uniq_num)
    if site is None:
        abort(404)
    return render_template(
        "site_detail.html",
        site=site,
        paises=queries.paises_do_site(uniq_num),
        criterios=queries.criterios_do_site(uniq_num),
        perigos=queries.perigos_do_site(uniq_num),
        dossier=queries.dossier_do_site(uniq_num),
    )


@routes.get("/country")
def list_countries():
    countries = queries.listar_countries()
    return render_template("countries.html", countries=countries)


@routes.get("/country/<int:country_id>")
def detail_country(country_id):
    country = queries.detalhe_country(country_id)
    if country is None:
        abort(404)
    return render_template(
        "country_detail.html",
        country=country,
        sitios=queries.sitios_por_pais(country_id),
    )


@routes.get("/region")
def list_regions():
    regions = queries.listar_regions()
    return render_template("regions.html", regions=regions)


@routes.get("/region/<int:region_id>")
def detail_region(region_id):
    region = queries.detalhe_region(region_id)
    if region is None:
        abort(404)
    return render_template(
        "region_detail.html",
        region=region,
        paises=queries.paises_por_regiao(region_id),
    )


@routes.get("/criterion")
def list_criteria():
    criteria = queries.listar_criteria()
    return render_template("criteria.html", criteria=criteria)


@routes.get("/criterion/<int:crit_num>")
def detail_criterion(crit_num):
    criterion = queries.detalhe_criterion(crit_num)
    if criterion is None:
        abort(404)
    return render_template(
        "criterion_detail.html",
        criterion=criterion,
        sitios=queries.sitios_por_criterio(crit_num),
    )


# --- Consultas P1..P10 ---

@routes.get("/sitios-grandes")
def sitios_grandes():
    rows = queries.sitios_grandes_1980_1985()
    return render_template("sitios_grandes.html", rows=rows)


@routes.get("/nome-cathedral")
def nome_cathedral():
    rows = queries.nome_com_cathedral()
    return render_template("nome_cathedral.html", rows=rows)


@routes.get("/perigo-2015")
def perigo_2015():
    rows = queries.perigo_desde_2015()
    return render_template("perigo_2015.html", rows=rows)


@routes.get("/consultas/top-paises")
def top_paises():
    rows = queries.top_paises_mais_sitios()
    return render_template("query_top_paises.html", rows=rows)


@routes.get("/consultas/por-decada")
def por_decada():
    rows = queries.sitios_por_decada()
    return render_template("query_decadas.html", rows=rows)


@routes.get("/consultas/varios-perigos")
def varios_perigos():
    rows = queries.sitios_varios_periodos_perigo()
    return render_template("query_varios_perigos.html", rows=rows)