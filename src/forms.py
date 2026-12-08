from dataclasses import dataclass
from typing import Callable, ClassVar


class Field:
    name: str

    def read(self, args):
        return (args.get(self.name) or "").strip()


@dataclass
class IntField(Field):
    name: str
    label: str
    default: int
    min: int | None = None
    max: int | None = None

    input_type: ClassVar[str] = "number"

    def parse(self, raw: str):
        try:
            value = int(raw)
        except ValueError:
            return None, "Tem de ser um número inteiro."

        if self.min is not None and value < self.min:
            return value, f"Tem de ser ≥ {self.min}."
        if self.max is not None and value > self.max:
            return value, f"Tem de ser ≤ {self.max}."

        return value, None


@dataclass
class TextField(Field):
    name: str
    label: str
    default: str
    max_length: int | None = None

    input_type: ClassVar[str] = "text"

    def parse(self, raw: str):
        if self.max_length is not None and len(raw) > self.max_length:
            return raw, f"Máximo de {self.max_length} caracteres."

        return raw, None


CRITERION_TYPE_CHOICES = [("N", "Natural"), ("C", "Cultural")]


def _resolve(choices):
    return choices() if callable(choices) else choices


@dataclass
class SelectField(Field):
    name: str
    label: str
    default: str
    choices: list[tuple[str, str]] | Callable[[], list[tuple[str, str]]]

    input_type: ClassVar[str] = "select"

    def options(self):
        return _resolve(self.choices)

    def parse(self, raw: str):
        if raw not in {value for value, _ in self.options()}:
            return None, "Opção inválida."

        return raw, None


@dataclass
class MultiSelectField(Field):
    name: str
    label: str
    default: list[str]
    choices: list[tuple[str, str]] | Callable[[], list[tuple[str, str]]]
    size: int = 8

    input_type: ClassVar[str] = "select-multiple"

    def options(self):
        return _resolve(self.choices)

    def read(self, args):
        return [v.strip() for v in args.getlist(self.name) if v.strip()]

    def parse(self, raw: list[str]):
        valid = {value for value, _ in self.options()}
        invalid = [v for v in raw if v not in valid]

        if invalid:
            return None, f"Opções inválidas: {', '.join(invalid)}."

        return raw, None


def validate(spec, args):
    values, errors = {}, {}

    for field in spec:
        raw = field.read(args)

        if not raw:
            values[field.name] = field.default
            continue

        value, error = field.parse(raw)

        if error:
            errors[field.name] = error
        if value is not None:
            values[field.name] = value

    return values, errors
