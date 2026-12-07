from itertools import batched
from typing import TypedDict

import pandas
from bs4 import BeautifulSoup
from pypika import Query, Table

DATASET_PATH = "dataset.xlsx"
SEED_FILE_PATH = "src/database/seed.sql"


class Criterion:
    def __init__(self, label: str, id: int, type: str, description: str):
        self.label = label.strip()
        self.id = id
        self.type = type.strip()
        self.description = description.strip()

        if type == "C":
            self.type_label = "Cultural"
        elif type == "N":
            self.type_label = "Natural"
        else:
            raise ValueError("CRITERION: Invalid criterion type: " + type)

    def to_row(self):
        return {
            "Num": self.id,
            "Type": self.type,
            "TypeLabel": self.type_label,
            "Descr": self.description,
        }


CRITERIONS = {
    "C1": Criterion(
        "C1", 1, "C", "Representar uma obra-prima do génio criativo humano."
    ),
    "C2": Criterion(
        "C2",
        2,
        "C",
        "Evidenciar um intercâmbio considerável de valores humanos, ao longo de um período de tempo ou numa área cultural do mundo, no desenvolvimento da arquitetura ou tecnologia, artes monumentais, planeamento urbano ou design paisagístico.",
    ),
    "C3": Criterion(
        "C3",
        3,
        "C",
        "Aportar um testemunho único ou pelo menos excecional sobre uma tradição cultural ou sobre uma civilização viva ou que desapareceu.",
    ),
    "C4": Criterion(
        "C4",
        4,
        "C",
        "Ser um exemplo eminente de um tipo de construção, conjunto arquitetónico ou tecnológico ou paisagem que ilustre uma ou mais etapas significativas da história da humanidade.",
    ),
    "C5": Criterion(
        "C5",
        5,
        "C",
        "Ser um exemplo eminente de um estabelecimento humano tradicional, da utilização do solo ou do mar, representativo de uma cultura (ou culturas), ou da interação humana com o ambiente, especialmente quando se torne vulnerável sob o impacto de mudanças irreversíveis.",
    ),
    "C6": Criterion(
        "C6",
        6,
        "C",
        "Estar direta ou tangivelmente associado a acontecimentos ou tradições vivas, ideias, ou crenças, com obras artísticas e literárias de significado universal excecional.",
    ),
    "N7": Criterion(
        "N7",
        7,
        "N",
        "Conter fenómenos naturais superlativos ou áreas de excecional beleza natural e importância estética.",
    ),
    "N8": Criterion(
        "N8",
        8,
        "N",
        "Ser exemplos eminentes representativos de grandes etapas da história da Terra, incluindo o registo da vida, processos geológicos significativos em curso no desenvolvimento das formas de relevo, ou características geomórficas ou fisiográficas significativas.",
    ),
    "N9": Criterion(
        "N9",
        9,
        "N",
        "Ser exemplos eminentes representativos de processos ecológicos e biológicos em curso significativos na evolução e desenvolvimento de ecossistemas terrestres, costeiros e marinhos e comunidades de plantas e animais.",
    ),
    "N10": Criterion(
        "N10",
        10,
        "N",
        "Conter os habitats naturais mais representativos e mais importantes para a conservação in situ da biodiversidade biológica, incluindo aqueles que contêm espécies ameaçadas de valor universal excecional do ponto de vista da ciência ou da conservação.",
    ),
}

def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()

    return soup.get_text(separator=" ", strip=True)


class Site:
    def __init__(
        self,
        unique_number: int,
        name: str,
        description: str,
        latitude: float | None,
        longitude: float | None,
        area: float | None,
        justification: str | None,
        # INFO: date_inscribed como int ou str? pode dar erro pois no sql é uma data
        date_inscribed: int,
    ):
        self.unique_number = unique_number
        self.name = name.strip()
        self.sanitized_name = html_to_text(self.name)
        self.description = description.strip()
        self.latitude = latitude
        self.longitude = longitude
        self.area = area
        self.justification = justification.strip() if justification else None
        self.date_inscribed = date_inscribed

    def to_row(self):
        return {
            "UniqNum": self.unique_number,
            "Name": self.name,
            "SanitizedName": self.sanitized_name,
            "Desc": self.description,
            "Lat": self.latitude,
            "Long": self.longitude,
            "Area": self.area,
            "Just": self.justification,
            "DateIn": self.date_inscribed,
        }


class Region:
    def __init__(self, id: int, name: str):
        self.id = id
        self.name = name.strip()

    def to_row(self):
        return {"ID": self.id, "Name": self.name}


class Dossier:
    def __init__(self, site: int, id_no: int, rev_bis: str | None):
        self.site = site
        self.id_no = id_no
        self.rev_bis = rev_bis.strip() if rev_bis else None

    def to_row(self):
        return {"Site": self.site, "IdNo": self.id_no, "RevBis": self.rev_bis}


class Danger:
    def __init__(self, site: int, period: int, type: str, range: str):
        self.site = site
        self.period = period
        type = type.strip()
        range = range.strip()

        start = None
        end = None

        if type == "Y":
            start = range
        elif type == "P":
            start, end = range.split("-")
            start = start.strip()
            end = end.strip()
        else:
            raise ValueError("DANGER: Invalid danger period type: " + type)

        self.start = start
        self.end = end

    def to_row(self):
        return {
            "Site": self.site,
            "Period": self.period,
            "Start": self.start,
            "End": self.end,
        }


class SecDate:
    def __init__(self, site: int, date: str):
        self.site = site
        self.date = date.strip()

    def to_row(self):
        return {"Site": self.site, "Date": self.date}


class Country:
    def __init__(self, id: int, name: str, region: int | None):
        self.id = id
        self.name = name.strip()
        self.region = region or None

    def to_row(self):
        return {"ID": self.id, "Name": self.name, "Reg": self.region}


class UDNP:
    def __init__(self, country: int, udnp: str):
        self.country = country
        self.udnp = udnp.strip()

    def to_row(self):
        return {"Country": self.country, "UDNP": self.udnp}


class ISO:
    def __init__(self, country: int, iso: str):
        self.country = country
        self.iso = iso.strip()

    def to_row(self):
        return {"Country": self.country, "ISO": self.iso}


class LocatedIn:
    def __init__(self, site: int, country: int):
        self.site = site
        self.country = country

    def to_row(self):
        return {"Site": self.site, "Country": self.country}


class AppliesTo:
    def __init__(self, criterion: int, site: int):
        self.criterion = criterion
        self.site = site

    def to_row(self):
        return {"Crit": self.criterion, "Site": self.site}


class SanitizedRow(TypedDict):
    unique_number: int | None
    id_no: int | None
    rev_bis: str | None
    name_en: str | None
    short_description_en: str | None
    justification_en: str | None
    date_inscribed: int | None
    secondary_dates: str | None
    danger: bool
    date_end: float | None
    danger_list: str | None
    longitude: float | None
    latitude: float | None
    area_hectares: float
    C1: bool
    C2: bool
    C3: bool
    C4: bool
    C5: bool
    C6: bool
    N7: bool
    N8: bool
    N9: bool
    N10: bool
    criteria_txt: str | None
    category: str | None
    category_short: str | None
    states_name_en: str | None
    region_en: str | None
    iso_code: str | None
    udnp_code: str | None
    transboundary: bool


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


def generate_models(df: pandas.DataFrame):
    models = {
        "SITE": [],
        "DOSSIER": [],
        "DANGER": [],
        "SEC_DATE": [],
        "REGION": [],
        "COUNTRY": [],
        "UDNP": [],
        "ISO": [],
        "LOCATED_IN": [],
        "CRITERION": [],
        "APPLIES_TO": [],
    }

    for c in CRITERIONS.values():
        models["CRITERION"].append(c)

    region_id_counter = 1
    existing_regions = dict()

    country_id_counter = 1
    existing_countries = dict()

    # structures to resolve ambiguous country related attributes
    country_direct_region_match = dict()
    country_direct_UDNP_match = dict()
    country_direct_ISO_match = dict()
    country_to_resove_region_match = []
    country_to_resove_UDNP_match = []
    country_to_resove_ISO_match = []

    for _, row in df.iterrows():
        data = sanitize_row(row)

        # ensure rows are valid
        assert data["unique_number"] is not None
        assert data["name_en"] is not None
        assert data["short_description_en"] is not None
        assert data["date_inscribed"] is not None
        assert data["id_no"] is not None
        assert data["region_en"] is not None
        assert data["states_name_en"] is not None

        # create Site entity
        site = Site(
            data["unique_number"],
            # INFO: be careful because `name_en` is read as HTML
            data["name_en"],
            data["short_description_en"],
            data["latitude"],
            data["longitude"],
            data["area_hectares"],
            data["justification_en"],
            data["date_inscribed"],
        )
        models["SITE"].append(site)

        # create Dossier entity
        dossier = Dossier(
            site.unique_number,
            data["id_no"],
            data["rev_bis"],
        )
        models["DOSSIER"].append(dossier)

        # get all assigned regions to site
        raw_regions = [r.strip() for r in data["region_en"].split(",")]

        # the region names must be unique
        for region_name in raw_regions:
            if region_name not in existing_regions:
                region = Region(region_id_counter, region_name)

                existing_regions[region_name] = region_id_counter
                region_id_counter += 1

                models["REGION"].append(region)

        has_danger_periods = data["danger_list"] is not None

        if has_danger_periods:
            assert data["danger_list"] is not None

            # get all assigned site's danger periods
            raw_danger_periods = data["danger_list"].split()
            danger_period_id_counter = 1

            # since different danger periods come in the format: ´TYPE RANGE´
            for danger_period_type, danger_period_range in batched(
                raw_danger_periods, 2
            ):
                danger = Danger(
                    site.unique_number,
                    danger_period_id_counter,
                    danger_period_type,
                    danger_period_range,
                )

                danger_period_id_counter += 1

                models["DANGER"].append(danger)

        # secondary dates can be empty
        has_secondary_date = data["secondary_dates"] is not None

        if has_secondary_date:
            assert data["secondary_dates"] is not None

            raw_secondary_dates = data["secondary_dates"].split(",")

            for date in raw_secondary_dates:
                sec_date = SecDate(site.unique_number, date)

                models["SEC_DATE"].append(sec_date)

        # create the relation Criterion <-- APPLIES_TO --> Site
        for criterion_label, criterion in CRITERIONS.items():
            does_this_criterion_apply = data.get(criterion_label)

            if does_this_criterion_apply:
                applies_to = AppliesTo(criterion.id, site.unique_number)

                models["APPLIES_TO"].append(applies_to)

        raw_countries = [c.strip() for c in data["states_name_en"].split(",")]

        raw_UDNP = []
        if data["udnp_code"] is not None:
            raw_UDNP = [u.strip() for u in data["udnp_code"].split(",")]

        raw_ISO = []
        if data["iso_code"] is not None:
            raw_ISO = [i.strip() for i in data["iso_code"].split(",")]

        # each site must have at least one country
        # country names must be unique
        # each country must have ONE (exactly) region, UDNP, and ISO assigned

        is_direct_match = len(raw_countries) == 1

        if is_direct_match:
            # does not need to resolve matches

            country = raw_countries[0]
            region = raw_regions[0]

            if country in country_direct_region_match:
                # makes sure a country belongs to one region exactly
                assert country_direct_region_match[country] == region
            else:
                country_direct_region_match[country] = region

            if len(raw_UDNP):
                udnp = raw_UDNP[0]
                if country in country_direct_UDNP_match:
                    # makes sure a country has exactly one UDNP code
                    assert country_direct_UDNP_match[country] == udnp
                else:
                    country_direct_UDNP_match[country] = udnp

            if len(raw_ISO):
                iso = raw_ISO[0]
                if country in country_direct_ISO_match:
                    # makes sure a country has exactly one ISO code
                    assert country_direct_ISO_match[country] == iso
                else:
                    country_direct_ISO_match[country] = iso
        else:
            country_to_resove_region_match.append(
                [set(raw_countries), set(raw_regions)]
            )

            if len(raw_ISO):
                country_to_resove_ISO_match.append([set(raw_countries), set(raw_ISO)])

            if len(raw_UDNP):
                country_to_resove_UDNP_match.append([set(raw_countries), set(raw_UDNP)])

        for country_name in raw_countries:
            if country_name in existing_countries:
                selected_country_id = existing_countries[country_name]
            else:
                country = Country(country_id_counter, country_name, None)

                existing_countries[country_name] = country_id_counter
                selected_country_id = country_id_counter

                models["COUNTRY"].append(country)
                country_id_counter += 1

            located_in = LocatedIn(site.unique_number, selected_country_id)

            models["LOCATED_IN"].append(located_in)

    resolve_matches(country_direct_region_match, country_to_resove_region_match)
    resolve_matches(country_direct_ISO_match, country_to_resove_ISO_match)
    resolve_matches(country_direct_UDNP_match, country_to_resove_UDNP_match)

    # fix resolved country data
    for country in models["COUNTRY"]:
        country.region = existing_regions[country_direct_region_match[country.name]]

        if country.name in country_direct_ISO_match:
            iso = ISO(country.id, country_direct_ISO_match[country.name])
            models["ISO"].append(iso)

        if country.name in country_direct_UDNP_match:
            udnp = UDNP(country.id, country_direct_UDNP_match[country.name])

            models["UDNP"].append(udnp)

    return models


def generate_seed(data: pandas.DataFrame):
    models = generate_models(data)

    sql = ""

    sql += generate_table_seed(
        "SITE",
        models["SITE"],
        ("UniqNum", "Name", "SanitizedName", "Desc", "Just", "Lat", "Long", "Area", "DateIn"),
    )
    sql += generate_table_seed(
        "REGION",
        models["REGION"],
        ("ID", "Name"),
    )
    sql += generate_table_seed(
        "CRITERION",
        models["CRITERION"],
        ("Num", "Type", "TypeLabel", "Descr"),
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


def get_valid_value(value, default):
    return default if pandas.isna(value) else value


def sanitize_row(row) -> SanitizedRow:
    sanitized_row: SanitizedRow = {
        "unique_number": get_valid_value(row["unique_number"], None),
        "id_no": get_valid_value(row["id_no"], None),
        "rev_bis": get_valid_value(row["rev_bis"], None),
        "name_en": get_valid_value(row["name_en"], None),
        "short_description_en": get_valid_value(row["short_description_en"], None),
        "justification_en": get_valid_value(row["justification_en"], None),
        "date_inscribed": get_valid_value(row["date_inscribed"], None),
        "secondary_dates": get_valid_value(row["secondary_dates"], None),
        "danger": bool(get_valid_value(row["danger"], 0)),
        "date_end": get_valid_value(row["date_end"], None),
        "danger_list": get_valid_value(row["danger_list"], None),
        "longitude": get_valid_value(row["longitude"], None),
        "latitude": get_valid_value(row["latitude"], None),
        "area_hectares": get_valid_value(row["area_hectares"], 0),
        "C1": bool(get_valid_value(row["C1"], 0)),
        "C2": bool(get_valid_value(row["C2"], 0)),
        "C3": bool(get_valid_value(row["C3"], 0)),
        "C4": bool(get_valid_value(row["C4"], 0)),
        "C5": bool(get_valid_value(row["C5"], 0)),
        "C6": bool(get_valid_value(row["C6"], 0)),
        "N7": bool(get_valid_value(row["N7"], 0)),
        "N8": bool(get_valid_value(row["N8"], 0)),
        "N9": bool(get_valid_value(row["N9"], 0)),
        "N10": bool(get_valid_value(row["N10"], 0)),
        "criteria_txt": get_valid_value(row["criteria_txt"], None),
        "category": get_valid_value(row["category"], None),
        "category_short": get_valid_value(row["category_short"], None),
        "states_name_en": get_valid_value(row["states_name_en"], None),
        "region_en": get_valid_value(row["region_en"], None),
        "iso_code": get_valid_value(row["iso_code"], None),
        "udnp_code": get_valid_value(row["udnp_code"], None),
        "transboundary": bool(get_valid_value(row["transboundary"], 0)),
    }

    return sanitized_row


def convert_dataset_to_seed_file():
    data = pandas.read_excel(DATASET_PATH)

    with open(SEED_FILE_PATH, "w") as f:
        content = "BEGIN TRANSACTION;\n\n"

        content += generate_seed(data)

        content += "\n\nCOMMIT;\n"

        f.write(content)

    print("✅ Converted dataset into seed file.")


convert_dataset_to_seed_file()
