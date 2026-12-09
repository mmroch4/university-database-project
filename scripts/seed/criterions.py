from seed.models import Criterion, CriterionType

CRITERION_TYPES = [
    CriterionType("C", "Cultural"),
    CriterionType("N", "Natural"),
]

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
