import pandas
from pypika import Query, Table

from seed.builder import generate_models
from seed.utils import tuple_flat_model


def generate_seed(data: pandas.DataFrame):
    models = generate_models(data)

    sql = ""

    sql += generate_table_seed(
        "SITE",
        models["SITE"],
        ("UniqNum", "Name", "Desc", "Just", "Lat", "Long", "Area", "DateIn"),
    )
    sql += generate_table_seed(
        "SITE_NAME",
        models["SITE_NAME"],
        ("Site", "SanitizedName"),
    )
    sql += generate_table_seed(
        "REGION",
        models["REGION"],
        ("ID", "Name"),
    )
    sql += generate_table_seed(
        "CRITERION_TYPE",
        models["CRITERION_TYPE"],
        ("Type", "Label"),
    )
    sql += generate_table_seed(
        "CRITERION",
        models["CRITERION"],
        ("Num", "Type", "Descr"),
    )
    sql += generate_table_seed(
        "DOSSIER",
        models["DOSSIER"],
        ("Site", "IdNo", "RevBis"),
    )
    sql += generate_table_seed(
        "DANGER",
        models["DANGER"],
        ("Site", "Period", "Start", "End"),
    )
    sql += generate_table_seed(
        "SEC_DATE",
        models["SEC_DATE"],
        ("Site", "Date"),
    )
    sql += generate_table_seed(
        "COUNTRY",
        models["COUNTRY"],
        ("ID", "Name", "Reg"),
    )
    sql += generate_table_seed(
        "UDNP",
        models["UDNP"],
        ("Country", "UDNP"),
    )
    sql += generate_table_seed(
        "ISO",
        models["ISO"],
        ("Country", "ISO"),
    )
    sql += generate_table_seed(
        "LOCATED_IN",
        models["LOCATED_IN"],
        ("Site", "Country"),
    )
    sql += generate_table_seed(
        "APPLIES_TO",
        models["APPLIES_TO"],
        ("Crit", "Site"),
    )

    return sql


def generate_table_seed(table_name, data, order):
    sql = ""

    table = Table(table_name)

    for row in data:
        sql += (
            str(
                Query.into(table)
                .columns(order)
                .insert(tuple_flat_model(row.to_row(), order))
            )
            + ";\n"
        )

    return sql
