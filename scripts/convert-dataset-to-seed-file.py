import json

import pandas
from pypika import Query, Table

DATASET_PATH = "dataset.xlsx"
SEED_FILE_PATH = "src/database/seed.sql"


def tuple_flat_model(row, order):
    values = []

    for c in order:
        values.append(row.get(c))

    return tuple(values)


def resolve_matches(direct_matches, to_resolve):
    count = len(to_resolve)
    resolved = [False for _ in range(len(to_resolve))]

    while count != 0:
        i = 0
        progress = False

        while i < len(to_resolve):
            if resolved[i]:
                i += 1
                continue

            a, b = to_resolve[i]

            can_delete = False

            if len(a) == len(b):
                can_delete = True

            a_to_be_removed = []
            b_to_be_removed = []

            for obj in a:
                if obj in direct_matches:
                    a_to_be_removed.append(obj)
                    progress = True

                    if can_delete:
                        b_to_be_removed.append(direct_matches[obj])

            for to_remove in a_to_be_removed:
                a.remove(to_remove)

            for to_remove in b_to_be_removed:
                b.remove(to_remove)

            if len(a) == 0:
                count -= 1
                resolved[i] = True

            if len(a) == 1:
                assert len(b) == 1

                for u in a:
                    for j in b:
                        direct_matches[u] = j

                count -= 1
                resolved[i] = True

            i += 1

        if not progress and count != 0:
            raise RuntimeError(
                "Error: some countries does not have direct correspondence"
            )


def generate_models(data: pandas.DataFrame):
    models = {}

    sites = []
    isos = []

    regions = []
    region_id_counter = 1
    existing_regions = dict()

    dossiers = []
    dangers = []
    sec_dates = []

    countries = []
    country_id_counter = 1
    existing_countries = dict()

    udnps = []
    applies_to = []
    located_in = []

    criterions = {
        "C1": {"id": 1, "type": "C", "descr": "Replace me"},
        "C2": {"id": 2, "type": "C", "descr": "Replace me"},
        "C3": {"id": 3, "type": "C", "descr": "Replace me"},
        "C4": {"id": 4, "type": "C", "descr": "Replace me"},
        "C5": {"id": 5, "type": "C", "descr": "Replace me"},
        "C6": {"id": 6, "type": "C", "descr": "Replace me"},
        "N7": {"id": 7, "type": "N", "descr": "Replace me"},
        "N8": {"id": 8, "type": "N", "descr": "Replace me"},
        "N9": {"id": 9, "type": "N", "descr": "Replace me"},
        "N10": {"id": 10, "type": "N", "descr": "Replace me"},
    }

    seed_criterions = []

    for _, crit in criterions.items():
        seed_criterions.append(
            {"Num": crit["id"], "Type": crit["type"], "Descr": crit["descr"]}
        )

    country_direct_region_match = dict()
    country_direct_udnp_match = dict()
    country_direct_iso_match = dict()

    country_to_resove_region_match = []
    country_to_resove_udnp_match = []
    country_to_resove_iso_match = []

    for _, row in data.iterrows():
        sites.append(
            {
                "UniqNum": row.unique_number,
                "Name": row.name_en,
                "Desc": row.short_description_en,
                "Lat": row.latitude if row.latitude else None,
                "Long": row.longitude if row.longitude else None,
                "Area": row.area_hectares if row.area_hectares else 0,
                "Just": row.justification_en if row.justification_en else None,
                "DateIn": row.date_inscribed,
            }
        )
        dossiers.append(
            {
                "Site": row.unique_number,
                "IdNo": row.id_no,
                "RevBis": row.rev_bis if row.rev_bis else None,
            }
        )

        for region in row.region_en.split(","):
            if region not in existing_regions:
                regions.append({"Id": region_id_counter, "Name": region})
                existing_regions[region] = region_id_counter
                region_id_counter += 1

        if row.danger == 1:
            raw_danger_periods = row.danger_list.split(" ")
            periods_id = 1
            for i in range(0, len(raw_danger_periods), 2):
                match raw_danger_periods[i]:
                    case "Y":
                        dangers.append(
                            {
                                "Site": row.unique_number,
                                "Period": periods_id,
                                "Start": raw_danger_periods[i + 1],
                                "End": None,
                            }
                        )
                    case "P":
                        periods = raw_danger_periods[i + 1].split("-")
                        start = periods[0]
                        end = periods[1]
                        dangers.append(
                            {
                                "Site": row.unique_number,
                                "Period": periods_id,
                                "Start": start,
                                "End": end,
                            }
                        )

                periods_id += 1

        if pandas.notna(row.secondary_dates):
            for sec_date in str(row.secondary_dates).split(","):
                sec_dates.append({"Site": row.unique_number, "Date": sec_date})

        for criterion, criterion_values in criterions.items():
            if row.get(criterion) == 1:
                applies_to.append(
                    {"Crit": criterion_values["id"], "Site": row.unique_number}
                )

        raw_countries = str(row.states_name_en).split(",")
        raw_regions = str(row.region_en).split(",")
        raw_udnp = str(row.udnp_code).split(",")
        raw_iso = str(row.iso_code).split(",")

        # assuming that each country has ONE (exactly) region, UDNP, and ISO

        if len(raw_countries) == 1:
            assert len(raw_regions) == 1 and len(raw_udnp) == 1 and len(raw_iso) == 1

            c = raw_countries[0]

            if c in country_direct_region_match:
                assert country_direct_region_match[c] == raw_regions[0]
            else:
                country_direct_region_match[c] = raw_regions[0]

            if c in country_direct_udnp_match:
                assert country_direct_udnp_match[c] == raw_udnp[0]
            else:
                country_direct_udnp_match[c] = raw_udnp[0]

            if c in country_direct_iso_match:
                assert country_direct_iso_match[c] == raw_iso[0]
            else:
                country_direct_iso_match[c] = raw_iso[0]
        else:
            country_to_resove_region_match.append(
                [set(raw_countries), set(raw_regions)]
            )
            country_to_resove_iso_match.append([set(raw_countries), set(raw_iso)])
            country_to_resove_udnp_match.append([set(raw_countries), set(raw_udnp)])

        for country in raw_countries:
            if country in existing_countries:
                selected_country_id = existing_countries[country]
            else:
                countries.append(
                    {
                        "ID": country_id_counter,
                        "Name": country,
                    }
                )
                existing_countries[country] = country_id_counter
                selected_country_id = country_id_counter
                country_id_counter += 1

            located_in.append(
                {"Site": row.unique_number, "Country": selected_country_id}
            )

    resolve_matches(country_direct_region_match, country_to_resove_region_match)
    resolve_matches(country_direct_iso_match, country_to_resove_iso_match)
    resolve_matches(country_direct_udnp_match, country_to_resove_udnp_match)

    refined_countries = []

    for d in countries:
        a = d.copy()
        a["Reg"] = existing_regions[country_direct_region_match[a["Name"]]]
        refined_countries.append(a)
        isos.append({"ID": d["ID"], "ISO": country_direct_iso_match[d["Name"]]})
        udnps.append({"ID": d["ID"], "UDNP": country_direct_udnp_match[d["Name"]]})

    models["sites"] = sites
    models["criterions"] = seed_criterions
    models["regions"] = regions
    models["dossiers"] = dossiers
    models["sec_dates"] = sec_dates
    models["dangers"] = dangers
    models["countries"] = refined_countries
    models["applies_to"] = applies_to
    models["located_in"] = located_in
    models["udnps"] = udnps
    models["isos"] = isos

    return models


def generate_seed(data: pandas.DataFrame):
    models = generate_models(data)

    sql = ""

    sql += generate_table_seed(
        "SITE",
        models["sites"],
        ("UniqNum", "Name", "Desc", "Just", "Lat", "Long", "Area", "DateIn"),
    )
    sql += generate_table_seed(
        "REGION",
        models["regions"],
        ("ID", "Name"),
    )
    sql += generate_table_seed(
        "CRITERION",
        models["criterions"],
        ("Num", "Type", "Descr"),
    )
    sql += generate_table_seed(
        "DOSSIER",
        models["dossiers"],
        ("Site", "IdNo", "RevBis"),
    )
    sql += generate_table_seed(
        "DANGER",
        models["dangers"],
        ("Site", "Period", "Start", "End"),
    )
    sql += generate_table_seed(
        "SEC_DATE",
        models["sec_dates"],
        ("Site", "Date"),
    )
    sql += generate_table_seed(
        "COUNTRY",
        models["countries"],
        ("ID", "Name", "Reg"),
    )
    sql += generate_table_seed(
        "UDNP",
        models["udnps"],
        ("ID", "UDNP"),
    )
    sql += generate_table_seed(
        "ISO",
        models["isos"],
        ("ID", "ISO"),
    )
    sql += generate_table_seed(
        "LOCATED_IN",
        models["located_in"],
        ("Site", "Country"),
    )
    sql += generate_table_seed(
        "APPLIES_TO",
        models["applies_to"],
        ("Crit", "Site"),
    )

    return sql


def generate_table_seed(table_name, data, order):
    sql = ""

    table = Table(table_name)

    for row in data:
        sql += (
            str(Query.into(table).columns(order).insert(tuple_flat_model(row, order)))
            + ";\n"
        )

    return sql


def convert_dataset_to_seed_file():
    data = pandas.read_excel(DATASET_PATH)
    data = data.fillna(
        {
            "area_hectares": 0,
            "justification_en": "",
            "longitude": "",
            "latitude": "",
            "rev_bis": "",
        }
    )

    with open(SEED_FILE_PATH, "w") as f:
        content = "BEGIN TRANSACTION;\n\n"

        content += generate_seed(data)

        content += "\n\nCOMMIT;\n"

        f.write(content)

    print("✅ Converted dataset into seed file.")


convert_dataset_to_seed_file()
