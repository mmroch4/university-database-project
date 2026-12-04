from flask import Flask, render_template, request

from src.database import queries

from . import config as CONFIG
from .database import db
from .routes import country, criterion, region, sites
from .utils import to_roman

app = Flask(__name__)
app.add_template_filter(to_roman, "roman")

app.config["DATABASE"] = CONFIG.DATABASE
db.init_app(app)

app.register_blueprint(sites.routes)
app.register_blueprint(country.routes)
app.register_blueprint(criterion.routes)
app.register_blueprint(region.routes)


# Home page
@app.get("/")
def index():
    regions = queries.find_all_regions()
    return render_template("index.html", regions=regions)


# Search results page
@app.get("/search")
def search():
    search_query = request.args.get("q", "").strip()
    search_results = queries.find_sites_by_name(search_query) if search_query else []
    return render_template(
        "search/index.html",
        search_query=search_query,
        search_results=search_results,
    )
