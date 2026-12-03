from . import db

#P1. Quais os nomes e as areas dos sitios inscritos entre 1980 e 1985
#e com area superior a 1 000 000 hectares? Ordenar por area decrescente.
def sitios_grandes_1980_1985():
    return db.get_db().execute("""
        SELECT Name, Area
        FROM SITE
        WHERE DateIn BETWEEN 1980 AND 1985 AND Area > 1000000
        ORDER BY Area DESC
    """).fetchall()


#P2. Quais os nomes e os anos de inscricao dos sitios cujo nome contem
#a palavra 'Cathedral'? Ordenar por ano de inscricao decrescente e,
#para anos iguais, pelo nome.
def nome_com_cathedral():
    return db.get_db().execute("""
        SELECT Name, DateIn
        FROM SITE
        WHERE Name LIKE '%Cathedral%'
        ORDER BY DateIn DESC, Name
    """).fetchall()


#P3. Para os sitios que ainda estao em perigo e que entraram nessa
#situacao em 2015 ou depois, obtenha o nome do sitio e o ano de inicio
#do periodo de perigo. Ordenar pelo ano de inicio e depois pelo nome.
def perigo_desde_2015():
    return db.get_db().execute("""
        SELECT SITE.Name, DANGER.Start
        FROM SITE
        JOIN DANGER ON SITE.UniqNum = DANGER.Site
        WHERE DANGER.End IS NULL AND DANGER.Start >= 2015
        ORDER BY DANGER.Start, SITE.Name
    """).fetchall()