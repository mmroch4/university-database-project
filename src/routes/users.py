from flask import Blueprint, redirect, render_template, request, url_for

from ..database import db

routes = Blueprint("users", __name__)


@routes.route("/", methods=["GET", "POST"])
def index():
    conn = db.get_db()
    erro = None
    if request.method == "POST":
        try:
            conn.execute(
                "INSERT INTO users (username) VALUES (?)",
                (request.form["username"].strip(),),
            )
            conn.commit()
            return redirect(url_for("users.index"))  # ← era url_for("index")
        except conn.IntegrityError:
            erro = "Esse username já existe."
    users = conn.execute("SELECT id, username FROM users ORDER BY username").fetchall()
    return render_template("index.html", users=users, erro=erro)


@routes.get("/users/<int:uid>")
def detail(uid):
    return "hi, test"


@routes.post("/users")
def create_user():
    conn = db.get_db()
    try:
        cur = conn.execute(
            "INSERT INTO users (username) VALUES (?)",
            (request.json["username"],),
        )
        conn.commit()
    except conn.IntegrityError:
        return {"error": "username taken"}, 409
    return {"id": cur.lastrowid}, 201


@routes.get("/users/<int:uid>/posts")
def user_posts(uid):
    rows = (
        db.get_db()
        .execute(
            """SELECT p.id, p.title, p.created, u.username
           FROM posts p JOIN users u ON u.id = p.author_id
           WHERE u.id = ?
           ORDER BY p.created DESC""",
            (uid,),
        )
        .fetchall()
    )
    return [dict(r) for r in rows]
