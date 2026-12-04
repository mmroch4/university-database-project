ROMAN_NUMERALS = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]


def to_roman(number: int) -> str:
    """Converte um inteiro positivo para numeração romana (ex.: 4 -> "IV")."""
    result = ""
    for value, symbol in ROMAN_NUMERALS:
        while number >= value:
            result += symbol
            number -= value
    return result
