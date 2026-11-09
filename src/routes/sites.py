from flask import Blueprint, redirect, render_template, request, url_for

from ..database import db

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


@routes.get("/sites")
def list_sites():
    rows = db.get_db().execute("""SELECT * FROM sites""").fetchall()
    return [dict(r) for r in rows]
