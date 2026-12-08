import pandas
from bs4 import BeautifulSoup


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()

    return soup.get_text(separator=" ", strip=True)


def tuple_flat_model(row, order):
    values = []

    for c in order:
        values.append(row.get(c))

    return tuple(values)


def get_valid_value(value, default):
    return default if pandas.isna(value) else value
