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
    return [dict(r) for r in rows]


@routes.get("/nome-cathedral")
def nome_cathedral():
    rows = queries.nome_com_cathedral()
    return [dict(r) for r in rows]


@routes.get("/perigo-2015")
def perigo_2015():
    rows = queries.perigo_desde_2015()
    return [dict(r) for r in rows]