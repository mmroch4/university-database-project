from . import db


# =====================================================================
# CONSULTAS DO PROJETO (P1 a P10)
# As 10 interrogacoes pedidas no enunciado. Nao sao usadas pelas paginas
# das entidades: cada uma tem a sua propria rota em routes/sites.py.
# As que recebem argumentos tem valores por defeito.
# =====================================================================

# P1. Quais os nomes e as areas dos sitios inscritos entre 1980 e 1985
# e com area superior a 1 000 000 hectares? Ordenar por area decrescente.
def sitios_grandes_1980_1985():
    return (
        db.get_db()
        .execute("""
        SELECT UniqNum, Name, Area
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
        SELECT UniqNum, Name, DateIn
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
        SELECT SITE.UniqNum, SITE.Name, DANGER.Start
        FROM SITE
        JOIN DANGER ON SITE.UniqNum = DANGER.Site
        WHERE DANGER.End IS NULL AND DANGER.Start >= 2015
        ORDER BY DANGER.Start, SITE.Name
    """)
        .fetchall()
    )


# P4. Quais os paises com mais sitios? Mostra o nome do pais e o numero de
# sitios (coluna num), do maior para o menor; em caso de empate, por nome.
# So aparecem os primeiros `limite` paises (por defeito, 10).
# Como funciona: junta cada pais aos seus sitios (LOCATED_IN), agrupa por pais
# e conta as linhas de cada grupo com COUNT(*).
def top_paises(limite=10):
    return (
        db.get_db()
        .execute(
            """
        SELECT COUNTRY.ID, COUNTRY.Name, COUNT(*) AS num
        FROM COUNTRY
        JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
        GROUP BY COUNTRY.ID
        ORDER BY num DESC, COUNTRY.Name
        LIMIT ?
    """,
            (limite,),
        )
        .fetchall()
    )


# P5. Quais os sitios situados em Portugal ou em Espanha que cumprem pelo
# menos um criterio natural? Mostra o sitio e o pais, ordenados por pais e
# depois por sitio.
# Como funciona: passa por duas tabelas de ligacao (LOCATED_IN para chegar
# ao pais, APPLIES_TO para chegar ao criterio). O DISTINCT evita que um sitio
# com dois criterios naturais apareca duas vezes.
def sitios_naturais_iberia():
    return (
        db.get_db()
        .execute("""
        SELECT DISTINCT SITE.UniqNum, SITE.Name,
               COUNTRY.ID AS CountryID, COUNTRY.Name AS CountryName
        FROM SITE
        JOIN LOCATED_IN ON SITE.UniqNum = LOCATED_IN.Site
        JOIN COUNTRY ON LOCATED_IN.Country = COUNTRY.ID
        JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
        JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
        WHERE COUNTRY.Name IN ('Portugal', 'Spain') AND CRITERION.Type = 'N'
        ORDER BY COUNTRY.Name, SITE.Name
    """)
        .fetchall()
    )


# P6. Quantos sitios foram inscritos em cada decada e qual a area media
# desses sitios? Mostra a decada, o numero de sitios (num) e a area media
# (media), por ordem cronologica.
# Como funciona: (DateIn / 10) * 10 transforma o ano na decada
# (ex.: 1987 -> 1980); depois agrupa por decada e calcula COUNT e AVG.
def sitios_por_decada():
    return (
        db.get_db()
        .execute("""
        SELECT (DateIn / 10) * 10 AS decada,
               COUNT(*) AS num,
               ROUND(AVG(Area)) AS media
        FROM SITE
        GROUP BY decada
        ORDER BY decada
    """)
        .fetchall()
    )


# P7. Para cada regiao, quantos sitios foram inscritos a partir de `ano`
# (num), em quantos paises diferentes ficam (paises) e qual a maior area
# (max)? So aparecem regioes com pelo menos `minimo` desses sitios.
# Como funciona: o WHERE filtra os sitios ANTES de agrupar; o HAVING filtra
# as regioes DEPOIS de contar. Usa COUNT(DISTINCT) porque um sitio que fica
# em varios paises aparece uma vez por pais e seria contado repetido.
def regioes_recentes(ano=2000, minimo=50):
    return (
        db.get_db()
        .execute(
            """
        SELECT REGION.ID, REGION.Name,
               COUNT(DISTINCT SITE.UniqNum) AS num,
               COUNT(DISTINCT COUNTRY.ID) AS paises,
               MAX(SITE.Area) AS max
        FROM REGION
        JOIN COUNTRY ON REGION.ID = COUNTRY.Reg
        JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
        JOIN SITE ON LOCATED_IN.Site = SITE.UniqNum
        WHERE SITE.DateIn >= ?
        GROUP BY REGION.ID
        HAVING COUNT(DISTINCT SITE.UniqNum) >= ?
        ORDER BY REGION.Name
    """,
            (ano, minimo),
        )
        .fetchall()
    )


# P8. Quais os paises que NAO tem nenhum sitio com um criterio do tipo
# `tipo` ('N' = natural, 'C' = cultural)? Mostra o pais e a regiao,
# ordenados por regiao e depois por pais.
# Como funciona: a subconsulta encontra os paises que TEM esse tipo de
# criterio; o NOT IN fica com todos os outros.
# Cuidado: um simples WHERE Type <> 'N' estaria errado, porque filtraria
# criterios e nao paises.
def paises_sem_tipo(tipo="N"):
    return (
        db.get_db()
        .execute(
            """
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
    """,
            (tipo,),
        )
        .fetchall()
    )


# P9. Quais os paises em que TODOS os sitios cumprem pelo menos um criterio
# do tipo `tipo`? (o pais tem de ter pelo menos um sitio). Ordenado por nome.
# Como funciona: "todos cumprem" e o mesmo que "nenhum nao cumpre".
# Le-se de dentro para fora:
#   1) sitios que cumprem o tipo;
#   2) paises com algum sitio FORA de (1);
#   3) resultado: paises FORA de (2) e que tem sitios.
def paises_so_com_tipo(tipo="N"):
    return (
        db.get_db()
        .execute(
            """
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
    """,
            (tipo,),
        )
        .fetchall()
    )


# P10. Qual e o criterio mais frequente em cada regiao? Mostra a regiao, o
# criterio e o numero de sitios (sitios), so quando esse numero e pelo menos
# `minimo`. Em caso de empate, mostra todos os criterios empatados.
# Como funciona: o WITH cria duas tabelas temporarias:
#   Contagens: quantos sitios tem cada par regiao-criterio;
#   Maximos:   a maior contagem de cada regiao.
# No fim, fica com os pares cuja contagem e igual ao maximo da regiao.
# Nota: a coluna chama-se "sitios" e nao "num" porque o SQLite nao distingue
# maiusculas de minusculas e confundiria com CRITERION.Num.
def criterio_mais_frequente(minimo=20):
    return (
        db.get_db()
        .execute(
            """
        WITH Contagens AS (
            SELECT REGION.ID AS RegionID, REGION.Name AS RegionName,
                   CRITERION.Num, CRITERION.Type,
                   COUNT(DISTINCT SITE.UniqNum) AS sitios
            FROM REGION
            JOIN COUNTRY ON REGION.ID = COUNTRY.Reg
            JOIN LOCATED_IN ON COUNTRY.ID = LOCATED_IN.Country
            JOIN SITE ON LOCATED_IN.Site = SITE.UniqNum
            JOIN APPLIES_TO ON SITE.UniqNum = APPLIES_TO.Site
            JOIN CRITERION ON APPLIES_TO.Crit = CRITERION.Num
            GROUP BY REGION.ID, CRITERION.Num
        ), Maximos AS (
            SELECT RegionID, MAX(sitios) AS maximo
            FROM Contagens
            GROUP BY RegionID
        )
        SELECT Contagens.RegionID, Contagens.RegionName,
               Contagens.Num, Contagens.Type, sitios
        FROM Contagens
        JOIN Maximos ON Contagens.RegionID = Maximos.RegionID
        WHERE maximo >= ? AND sitios = maximo
        ORDER BY Contagens.RegionName
    """,
            (minimo,),
        )
        .fetchall()
    )


# =====================================================================
# PAGINAS DAS ENTIDADES (/T e /T/k)
# Funcoes usadas pelas listas e pelas paginas de detalhe de cada tabela.
# Todas as que recebem um valor do endereco ou da pesquisa usam "?"
# (SQL parametrizado), para impedir injecao de SQL.
# =====================================================================


# --- Sitios ---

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


# --- Paises ---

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


# --- Regioes ---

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


# --- Criterios ---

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
