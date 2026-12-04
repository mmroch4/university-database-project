from . import db


# P1. Quais os nomes e as areas dos sitios inscritos entre 1980 e 1985
# e com area superior a 1 000 000 hectares? Ordenar por area decrescente.
def sitios_grandes_1980_1985():
    return (
        db.get_db()
        .execute("""
        SELECT Name, Area
        FROM SITE
        WHERE DateIn BETWEEN 1980 AND 1985 AND Area > 1000000
        ORDER BY Area DESC
    """)
        .fetchall()
    )


# P2. Quais os nomes e os anos de inscricao dos sitios cujo nome contem
# a palavra 'Cathedral'? Ordenar por ano de inscricao decrescente e,
# para anos iguais, pelo nome.
def nome_com_cathedral():
    return (
        db.get_db()
        .execute("""
        SELECT Name, DateIn
        FROM SITE
        WHERE Name LIKE '%Cathedral%'
        ORDER BY DateIn DESC, Name
    """)
        .fetchall()
    )


# P3. Para os sitios que ainda estao em perigo e que entraram nessa
# situacao em 2015 ou depois, obtenha o nome do sitio e o ano de inicio
# do periodo de perigo. Ordenar pelo ano de inicio e depois pelo nome.
def perigo_desde_2015():
    return (
        db.get_db()
        .execute("""
        SELECT SITE.Name, DANGER.Start
        FROM SITE
        JOIN DANGER ON SITE.UniqNum = DANGER.Site
        WHERE DANGER.End IS NULL AND DANGER.Start >= 2015
        ORDER BY DANGER.Start, SITE.Name
    """)
        .fetchall()
    )

    # -------------------------------------------

    # P4. Sítios localizados num país específico (parametrizado)


def sitios_por_pais(country_id):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn, SITE.Area
        FROM SITE
        JOIN LOCATED_IN ON SITE.UniqNum = LOCATED_IN.Site
        WHERE LOCATED_IN.Country = ?
        ORDER BY SITE.Name
    """,
            (country_id,),
        )
        .fetchall()
    )


# P5. Países de uma região específica (parametrizado)
def paises_por_regiao(region_id):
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


# P6. Sítios que aplicam um critério específico (parametrizado)
def sitios_por_criterio(crit_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT SITE.UniqNum, SITE.Name, SITE.DateIn
        FROM SITE
        JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
        WHERE APPLIES_TO.Crit = ?
        ORDER BY SITE.Name
    """,
            (crit_num,),
        )
        .fetchall()
    )


# P7. Top 10 países com mais sítios inscritos
def top_paises_mais_sitios(limit=10):
    return (
        db.get_db()
        .execute(
            """
        SELECT COUNTRY.ID, COUNTRY.Name, REGION.ID AS RegionID, REGION.Name AS RegionName,
               COUNT(LOCATED_IN.Site) AS TotalSites
        FROM COUNTRY
        JOIN REGION ON COUNTRY.Reg = REGION.ID
        LEFT JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
        GROUP BY COUNTRY.ID, COUNTRY.Name, REGION.ID, REGION.Name
        ORDER BY TotalSites DESC, COUNTRY.Name
        LIMIT ?
    """,
            (limit,),
        )
        .fetchall()
    )


# P8. Número de sítios inscritos por década
def sitios_por_decada():
    return (
        db.get_db()
        .execute("""
        SELECT (CAST(DateIn AS INTEGER) / 10) * 10 AS Decada,
               COUNT(*) AS TotalSites
        FROM SITE
        WHERE DateIn IS NOT NULL
        GROUP BY Decada
        ORDER BY Decada DESC
    """)
        .fetchall()
    )


# P9. Sítios com mais de um período de perigo registado
def sitios_varios_periodos_perigo():
    return (
        db.get_db()
        .execute("""
        SELECT SITE.UniqNum, SITE.Name, COUNT(DANGER.Period) AS NumPeriodos
        FROM SITE
        JOIN DANGER ON SITE.UniqNum = DANGER.Site
        GROUP BY SITE.UniqNum, SITE.Name
        HAVING COUNT(DANGER.Period) > 1
        ORDER BY NumPeriodos DESC, SITE.Name
    """)
        .fetchall()
    )


# P10. Pesquisa de sítios por termo no nome (parametrizado)
def pesquisar_sitios(termo):
    return (
        db.get_db()
        .execute(
            """
        SELECT UniqNum, Name, DateIn, Area
        FROM SITE
        WHERE Name LIKE ?
        ORDER BY Name
    """,
            (f"%{termo}%",),
        )
        .fetchall()
    )


# --- Listagens e detalhes de entidades (/T e /T/k) + ligações FK ---


def listar_sites():
    return (
        db.get_db()
        .execute("""
        SELECT UniqNum, Name, DateIn, Area
        FROM SITE
        ORDER BY Name
    """)
        .fetchall()
    )


def detalhe_site(uniq_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT *
        FROM SITE
        WHERE UniqNum = ?
    """,
            (uniq_num,),
        )
        .fetchone()
    )


def paises_do_site(uniq_num):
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
            (uniq_num,),
        )
        .fetchall()
    )


def criterios_do_site(uniq_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT CRITERION.Num, CRITERION.Type, CRITERION.Descr
        FROM APPLIES_TO
        JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
        WHERE APPLIES_TO.Site = ?
        ORDER BY CRITERION.Num
    """,
            (uniq_num,),
        )
        .fetchall()
    )


def perigos_do_site(uniq_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT Period, Start, End
        FROM DANGER
        WHERE Site = ?
        ORDER BY Period
    """,
            (uniq_num,),
        )
        .fetchall()
    )


def dossier_do_site(uniq_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT Site, IdNo, RevBis
        FROM DOSSIER
        WHERE Site = ?
    """,
            (uniq_num,),
        )
        .fetchone()
    )


def listar_countries():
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


def detalhe_country(country_id):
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


def listar_regions():
    return (
        db.get_db()
        .execute("""
        SELECT ID, Name
        FROM REGION
        ORDER BY Name
    """)
        .fetchall()
    )


def detalhe_region(region_id):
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


def listar_criteria():
    return (
        db.get_db()
        .execute("""
        SELECT Num, Type, Descr
        FROM CRITERION
        ORDER BY Num
    """)
        .fetchall()
    )


def detalhe_criterion(crit_num):
    return (
        db.get_db()
        .execute(
            """
        SELECT Num, Type, Descr
        FROM CRITERION
        WHERE Num = ?
    """,
            (crit_num,),
        )
        .fetchone()
    )
