from typing import TypedDict

from seed.utils import get_valid_value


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
