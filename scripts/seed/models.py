from seed.utils import html_to_text


class CriterionType:
    def __init__(self, type: str, label: str):
        self.type = type.strip()
        self.label = label.strip()

    def to_row(self):
        return {
            "Type": self.type,
            "Label": self.label,
        }


class Criterion:
    def __init__(self, label: str, id: int, type: str, description: str):
        self.label = label.strip()
        self.id = id
        self.type = type.strip()
        self.description = description.strip()

        if self.type not in ("C", "N"):
            raise ValueError("CRITERION: Invalid criterion type: " + type)

    def to_row(self):
        return {
            "Num": self.id,
            "Type": self.type,
            "Descr": self.description,
        }


class SiteName:
    def __init__(self, site: int, sanitized_name: str):
        self.site = site
        self.sanitized_name = sanitized_name

    def to_row(self):
        return {
            "Site": self.site,
            "SanitizedName": self.sanitized_name,
        }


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
