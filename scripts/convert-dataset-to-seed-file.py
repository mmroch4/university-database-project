import pandas
from pypika import Query, Table

DATASET_PATH = "dataset.xlsx"
SEED_FILE_PATH = "src/database/seed.sql"


def get_sites_insertion_sql(data: pandas.DataFrame):
    
    """
    order = [
        ("unique_number", "unique_number"),
        ("id_no", "id_no"),
        ("rev_bis", "rev_bis"),
        ("name_en", "name_en"),
        ("short_description_en", "short_description_en"),
        ("justification_en", "justification_en"),
        ("date_inscribed", "date_inscribed"),
        ("secondary_dates", "secondary_dates"),
        ("danger", "danger"),
        ("date_end", "date_end"),
        ("danger_list", "danger_list"),
        ("longitude", "longitude"),
        ("latitude", "latitude"),
        ("area_hectares", "area_hectares"),
        ("C1", "C1"),
        ("C2", "C2"),
        ("C3", "C3"),
        ("C4", "C4"),
        ("C5", "C5"),
        ("C6", "C6"),
        ("N7", "N7"),
        ("N8", "N8"),
        ("N9", "N9"),
        ("N10", "N10"),
        ("criteria_txt", "criteria_txt"),
        ("category", "category"),
        ("category_short", "category_short"),
        ("states_name_en", "states_name_en"),
        ("region_en", "region_en"),
        ("iso_code", "iso_code"),
        ("udnp_code", "udnp_code"),
        ("transboundary", "transboundary"),
    ]

    datasetColsOrder = []
    sqlColsOrder = []

    for nameInDB, nameInDataset in order:
        datasetColsOrder.append(nameInDataset)
        sqlColsOrder.append(nameInDB)

    data.info()

    table = Table("sites")
    rows = (
        data[datasetColsOrder]
        .astype(object)
        .where(data.notna(), None)
        .itertuples(index=False, name=None)
    )

    sql = ""

    for row in rows:
        sql += str(Query.into(table).columns(*sqlColsOrder).insert(*row)) + ";\n"

    return sql
    """

    return ""


def convert_dataset_to_seed_file():
    data = pandas.read_excel(DATASET_PATH)

    with open(SEED_FILE_PATH, "w") as f:
        content = "BEGIN TRANSACTION;\n\n"

        content += get_sites_insertion_sql(data)

        content += "\n\nCOMMIT;\n"

        f.write(content)

    print("✅ Converted dataset into seed file.")


convert_dataset_to_seed_file()
