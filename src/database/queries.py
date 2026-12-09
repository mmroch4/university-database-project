from . import db

# =====================================================================
# CONSULTAS DO PROJETO (P1 a P10)
# As 10 interrogacoes pedidas no enunciado. Nao sao usadas pelas paginas
# das entidades: cada uma tem a sua propria rota em routes/sites.py.
# As que recebem argumentos tem valores por defeito.
# =====================================================================


# P1. Quais os nomes e as areas dos sitios inscritos entre `date_in_from` e `date_in_to`
# e com area superior ou igual a `area` hectares? Ordenar por area decrescente.
LARGE_SITES_SQL = """
    SELECT UniqNum, Name, Area
    FROM SITE
    WHERE DateIn BETWEEN ? AND ? AND Area >= ?
    ORDER BY Area DESC
"""
def large_sites(date_in_from: int, date_in_to: int, area: int):
    return (
        db.get_db()
        .execute(LARGE_SITES_SQL, (date_in_from, date_in_to, area))
        .fetchall()
    )


# P2. Quais os nomes e os anos de inscricao dos sitios cujo nome contem
# a palavra `word`? Ordenar por ano de inscricao decrescente e,
# para anos iguais, pelo nome.
SITES_WITH_NAME_CONTAINING_SQL = """
    SELECT SITE.UniqNum, SITE.Name, SITE.DateIn
    FROM SITE
    JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
    WHERE SITE_NAME.SanitizedName LIKE ?
    ORDER BY SITE.DateIn DESC, SITE.Name
"""
def find_sites_with_names_containing(word: str):
    scapped_word = f"%{word}%"
    return (
        db.get_db()
        .execute(SITES_WITH_NAME_CONTAINING_SQL, (scapped_word,))
        .fetchall()
    )


# P3. Para os sitios que ainda estao em perigo e que entraram nessa
# situacao em `year` ou depois, obtenha o nome do sitio e o ano de inicio
# do periodo de perigo. Ordenar pelo ano de inicio e depois pelo nome.
IN_DANGER_SINCE_SQL = """
    SELECT SITE.UniqNum, SITE.Name, DANGER.Start
    FROM SITE
    JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
    JOIN DANGER ON SITE.UniqNum = DANGER.Site
    WHERE DANGER.End IS NULL AND DANGER.Start >= ?
    ORDER BY DANGER.Start, SITE_NAME.SanitizedName
"""
def sites_in_danger_since(year: int):
    return (
        db.get_db()
        .execute(IN_DANGER_SINCE_SQL, (year,))
        .fetchall()
    )


# P4. Quais os paises com mais sitios? Mostra o nome do pais e o numero de
# sitios (coluna num), do maior para o menor; em caso de empate, por nome.
# So aparecem os primeiros `limit` paises (por defeito, 10).
# Como funciona: junta cada pais aos seus sitios (LOCATED_IN), agrupa por pais
# e conta as linhas de cada grupo com COUNT(*).
TOP_COUNTRY_BY_SITE_SQL = """
    SELECT COUNTRY.ID, COUNTRY.Name, COUNT(*) AS num
    FROM COUNTRY
    JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
    GROUP BY COUNTRY.ID
    ORDER BY num DESC, COUNTRY.Name
    LIMIT ?
"""
def top_countries_by_site_count(limit: int):
    return (
        db.get_db()
        .execute(TOP_COUNTRY_BY_SITE_SQL, (limit,))
        .fetchall()
    )


# P5. Quais os sitios situados nos paises `country_names` que cumprem pelo
# menos um criterio do tipo `criterion_type`? Mostra o sitio e o pais,
# ordenados por pais e depois por sitio.
# Como funciona: passa por duas tabelas de ligacao (LOCATED_IN para chegar
# ao pais, APPLIES_TO para chegar ao criterio). O DISTINCT evita que um sitio
# com dois criterios do mesmo tipo apareca duas vezes.
SITES_IN_COUNTRIES_WITH_CRITERION_SQL = """
    SELECT DISTINCT SITE.UniqNum, SITE.Name,
        COUNTRY.ID AS CountryID, COUNTRY.Name AS CountryName
    FROM SITE
    JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
    JOIN LOCATED_IN ON SITE.UniqNum = LOCATED_IN.Site
    JOIN COUNTRY ON LOCATED_IN.Country = COUNTRY.ID
    JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
    JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
    WHERE COUNTRY.Name IN ({placeholders}) AND CRITERION.Type = ?
    ORDER BY COUNTRY.Name, SITE_NAME.SanitizedName
"""
def sites_in_countries_with_criterion_type_sql(country_names: list[str]):
    placeholders = ", ".join("?" for _ in country_names)
    return SITES_IN_COUNTRIES_WITH_CRITERION_SQL.format(placeholders=placeholders)
def sites_in_countries_with_criterion_type(
    country_names: list[str],
    criterion_type: str,
):
    sql = sites_in_countries_with_criterion_type_sql(country_names)
    return (
        db.get_db()
        .execute(sql, (*country_names, criterion_type))
        .fetchall()
    )


# P6. Quantos sitios foram inscritos em cada decada e qual a area media
# desses sitios? Mostra a decada, o numero de sitios (num) e a area media
# (avg_area), por ordem cronologica.
# Como funciona: (DateIn / 10) * 10 transforma o ano na decada
# (ex.: 1987 -> 1980); depois agrupa por decada e calcula COUNT e AVG.
SITES_BY_DECADE_SQL = """
    SELECT (DateIn / 10) * 10 AS decade,
            COUNT(*) AS num,
            ROUND(AVG(Area)) AS avg_area
    FROM SITE
    GROUP BY decade
    ORDER BY decade
"""
def sites_by_decade():
    return (
        db.get_db()
        .execute(SITES_BY_DECADE_SQL)
        .fetchall()
    )


# P7. Para cada regiao, quantos sitios foram inscritos a partir de `year`
# (num), em quantos paises diferentes ficam (countries) e qual a maior area
# (max)? So aparecem regioes com pelo menos `minimum_sites` desses sitios.
# Como funciona: o WHERE filtra os sitios ANTES de agrupar; o HAVING filtra
# as regioes DEPOIS de contar. Usa COUNT(DISTINCT) porque um sitio que fica
# em varios paises aparece uma vez por pais e seria contado repetido.
REGIONS_WITH_SITES_SINCE_SQL = """
    SELECT REGION.ID, REGION.Name,
            COUNT(DISTINCT SITE.UniqNum) AS num,
            COUNT(DISTINCT COUNTRY.ID) AS countries,
            MAX(SITE.Area) AS max
    FROM REGION
    JOIN COUNTRY ON REGION.ID = COUNTRY.Reg
    JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
    JOIN SITE ON LOCATED_IN.Site = SITE.UniqNum
    WHERE SITE.DateIn >= ?
    GROUP BY REGION.ID
    HAVING COUNT(DISTINCT SITE.UniqNum) >= ?
    ORDER BY REGION.Name
"""
def regions_with_sites_since(year: int, minimum_sites: int):
    return (
        db.get_db()
        .execute(REGIONS_WITH_SITES_SINCE_SQL, (year, minimum_sites,))
        .fetchall()
    )


# P8. Quais os paises que NAO tem nenhum sitio com um criterio do tipo
# `criterion_type` ('N' = natural, 'C' = cultural)? Mostra o pais e a regiao,
# ordenados por regiao e depois por pais.
# Como funciona: a subconsulta encontra os paises que TEM esse tipo de
# criterio; o NOT IN fica com todos os outros.
# Cuidado: um simples WHERE Type <> 'N' estaria errado, porque filtraria
# criterios e nao paises.
COUNTRIES_WITHOUT_CRITERION_TYPE_SQL = """
    SELECT COUNTRY.ID, COUNTRY.Name,
            REGION.ID AS RegionID, REGION.Name AS RegionName
    FROM COUNTRY
    JOIN REGION ON COUNTRY.Reg = REGION.ID
    WHERE COUNTRY.ID NOT IN (
        SELECT LOCATED_IN.Country
        FROM LOCATED_IN
        JOIN APPLIES_TO ON LOCATED_IN.Site = APPLIES_TO.Site
        JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
        WHERE CRITERION.Type = ?
    )
    ORDER BY REGION.Name, COUNTRY.Name
"""
def countries_without_criterion_type(criterion_type: str):
    return (
        db.get_db()
        .execute(COUNTRIES_WITHOUT_CRITERION_TYPE_SQL, (criterion_type,))
        .fetchall()
    )


# P9. Quais os paises em que TODOS os sitios cumprem pelo menos um criterio
# do tipo `criterion_type`? (o pais tem de ter pelo menos um sitio). Ordenado por nome.
# Como funciona: "todos cumprem" e o mesmo que "nenhum nao cumpre".
# Le-se de dentro para fora:
#   1) sitios que cumprem o tipo;
#   2) paises com algum sitio FORA de (1);
#   3) resultado: paises FORA de (2) e que tem sitios.
COUNTRIES_WITH_ONLY_CRITERION_SQL = """
    SELECT ID, Name
    FROM COUNTRY
    WHERE ID NOT IN (
        SELECT LOCATED_IN.Country
        FROM LOCATED_IN
        WHERE LOCATED_IN.Site NOT IN (
            SELECT APPLIES_TO.Site
            FROM APPLIES_TO
            JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
            WHERE CRITERION.Type = ?
        )
    )
    AND ID IN (SELECT Country FROM LOCATED_IN)
    ORDER BY Name
"""
def countries_with_only_criterion_type(criterion_type: str):
    return (
        db.get_db()
        .execute(COUNTRIES_WITH_ONLY_CRITERION_SQL, (criterion_type,))
        .fetchall()
    )


# P10. Qual e o criterio mais frequente em cada regiao? Mostra a regiao, o
# criterio e o numero de sitios (sites), so quando esse numero e pelo menos
# `minimum_sites`. Em caso de empate, mostra todos os criterios empatados.
# Como funciona: o WITH cria duas tabelas temporarias:
#   Counts: quantos sitios tem cada par regiao-criterio;
#   Maxima:   a maior contagem de cada regiao.
# No fim, fica com os pares cuja contagem e igual ao maximo da regiao.
# Nota: a coluna chama-se "sites" e nao "num" porque o SQLite nao distingue
# maiusculas de minusculas e confundiria com CRITERION.Num.
MOST_FREQUENT_CRITERION_BY_REGION_SQL = """
    WITH Counts AS (
        SELECT REGION.ID AS RegionID, REGION.Name AS RegionName,
                CRITERION.Num, CRITERION.Type, CRITERION_TYPE.Label AS TypeLabel,
                COUNT(DISTINCT SITE.UniqNum) AS sites
        FROM REGION
        JOIN COUNTRY ON REGION.ID = COUNTRY.Reg
        JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
        JOIN SITE ON LOCATED_IN.Site = SITE.UniqNum
        JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
        JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
        JOIN CRITERION_TYPE ON CRITERION.Type = CRITERION_TYPE.Type
        GROUP BY REGION.ID, CRITERION.Num
    ), Maxima AS (
        SELECT RegionID, MAX(sites) AS max_sites
        FROM Counts
        GROUP BY RegionID
    )
    SELECT Counts.RegionID, Counts.RegionName,
            Counts.Num, Counts.Type, Counts.TypeLabel, sites
    FROM Counts
    JOIN Maxima ON Counts.RegionID = Maxima.RegionID
    WHERE max_sites >= ? AND sites = max_sites
    ORDER BY Counts.RegionName
"""
def most_frequent_criterion_by_region(minimum_sites: int):
    return (
        db.get_db()
        .execute(MOST_FREQUENT_CRITERION_BY_REGION_SQL, (minimum_sites,))
        .fetchall()
    )


# =====================================================================
# PAGINAS DAS ENTIDADES (/T e /T/k)
# Funcoes usadas pelas listas e pelas paginas de detalhe de cada tabela.
# Todas as que recebem um valor do endereco ou da pesquisa usam "?"
# (SQL parametrizado), para impedir injecao de SQL.
# =====================================================================


# --- Sitios ---


def find_all_sites():
    return (
        db.get_db()
        .execute("""
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn, SITE.Area
        FROM SITE
        JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
        ORDER BY SITE_NAME.SanitizedName
    """)
        .fetchall()
    )


def find_site_by_unique_num(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.*, SITE_NAME.SanitizedName
        FROM SITE
        JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
        WHERE SITE.UniqNum = ?
    """,
            (unique_num,),
        )
        .fetchone()
    )


def find_countries_by_site(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT COUNTRY.ID, COUNTRY.Name, REGION.ID AS RegionID, REGION.Name AS RegionName
        FROM LOCATED_IN
        JOIN COUNTRY ON LOCATED_IN.Country = COUNTRY.ID
        JOIN REGION ON COUNTRY.Reg = REGION.ID
        WHERE LOCATED_IN.Site = ?
        ORDER BY COUNTRY.Name
    """,
            (unique_num,),
        )
        .fetchall()
    )


def find_criteria_by_site(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT CRITERION.Num, CRITERION.Type, CRITERION_TYPE.Label AS TypeLabel,
                CRITERION.Descr
        FROM APPLIES_TO
        JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
        JOIN CRITERION_TYPE ON CRITERION.Type = CRITERION_TYPE.Type
        WHERE APPLIES_TO.Site = ?
        ORDER BY CRITERION.Num
    """,
            (unique_num,),
        )
        .fetchall()
    )


def find_danger_periods_by_site(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT Period, Start, End
        FROM DANGER
        WHERE Site = ?
        ORDER BY Period
    """,
            (unique_num,),
        )
        .fetchall()
    )


def find_secondary_dates_by_site(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT Date
        FROM SEC_DATE
        WHERE Site = ?
        ORDER BY Date
    """,
            (unique_num,),
        )
        .fetchall()
    )


def find_dossier_by_site(unique_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT Site, IdNo, RevBis
        FROM DOSSIER
        WHERE Site = ?
    """,
            (unique_num,),
        )
        .fetchone()
    )


def find_sites_by_name(term: str):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn, SITE.Area
        FROM SITE
        JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
        WHERE SITE_NAME.SanitizedName LIKE ?
        ORDER BY SITE_NAME.SanitizedName
    """,
            (f"%{term}%",),
        )
        .fetchall()
    )


# --- Paises ---


def find_all_countries():
    return (
        db.get_db()
        .execute("""
        SELECT COUNTRY.ID, COUNTRY.Name, REGION.ID AS RegionID, REGION.Name AS RegionName
        FROM COUNTRY
        JOIN REGION ON COUNTRY.Reg = REGION.ID
        ORDER BY COUNTRY.Name
    """)
        .fetchall()
    )


def find_country_by_id(country_id: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT COUNTRY.ID, COUNTRY.Name, COUNTRY.Reg, REGION.Name AS RegionName,
               ISO.ISO, UDNP.UDNP
        FROM COUNTRY
        JOIN REGION ON COUNTRY.Reg = REGION.ID
        LEFT JOIN ISO ON COUNTRY.ID = ISO.Country
        LEFT JOIN UDNP ON COUNTRY.ID = UDNP.Country
        WHERE COUNTRY.ID = ?
    """,
            (country_id,),
        )
        .fetchone()
    )


def find_sites_by_country(country_id: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn, SITE.Area
        FROM SITE
        JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
        JOIN LOCATED_IN ON SITE.UniqNum = LOCATED_IN.Site
        WHERE LOCATED_IN.Country = ?
        ORDER BY SITE_NAME.SanitizedName
    """,
            (country_id,),
        )
        .fetchall()
    )


# --- Regioes ---


def find_all_regions():
    return (
        db.get_db()
        .execute("""
        SELECT ID, Name
        FROM REGION
        ORDER BY Name
    """)
        .fetchall()
    )


def find_region_by_id(region_id: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT ID, Name
        FROM REGION
        WHERE ID = ?
    """,
            (region_id,),
        )
        .fetchone()
    )


def find_countries_by_region(region_id: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT COUNTRY.ID, COUNTRY.Name, COUNT(LOCATED_IN.Site) AS TotalSites
        FROM COUNTRY
        LEFT JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
        WHERE COUNTRY.Reg = ?
        GROUP BY COUNTRY.ID, COUNTRY.Name
        ORDER BY COUNTRY.Name
    """,
            (region_id,),
        )
        .fetchall()
    )


# --- Criterios ---


def find_all_criteria():
    return (
        db.get_db()
        .execute("""
        SELECT CRITERION.Num, CRITERION.Type, CRITERION_TYPE.Label AS TypeLabel,
                CRITERION.Descr
        FROM CRITERION
        JOIN CRITERION_TYPE ON CRITERION.Type = CRITERION_TYPE.Type
        ORDER BY CRITERION.Num
    """)
        .fetchall()
    )


def find_criterion_by_num(criterion_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT CRITERION.Num, CRITERION.Type, CRITERION_TYPE.Label AS TypeLabel,
                CRITERION.Descr
        FROM CRITERION
        JOIN CRITERION_TYPE ON CRITERION.Type = CRITERION_TYPE.Type
        WHERE CRITERION.Num = ?
    """,
            (criterion_num,),
        )
        .fetchone()
    )


def find_sites_by_criterion(criterion_num: int):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn
        FROM SITE
        JOIN SITE_NAME ON SITE.UniqNum = SITE_NAME.Site
        JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
        WHERE APPLIES_TO.Crit = ?
        ORDER BY SITE_NAME.SanitizedName
    """,
            (criterion_num,),
        )
        .fetchall()
    )
