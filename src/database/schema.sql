DROP TRIGGER IF EXISTS "CheckDanger";

DROP TABLE IF EXISTS APPLIES_TO;
DROP TABLE IF EXISTS LOCATED_IN;
DROP TABLE IF EXISTS ISO;
DROP TABLE IF EXISTS UDNP;
DROP TABLE IF EXISTS DANGER;
DROP TABLE IF EXISTS SEC_DATE;
DROP TABLE IF EXISTS DOSSIER;
DROP TABLE IF EXISTS SITE_NAME;
DROP TABLE IF EXISTS CRITERION;
DROP TABLE IF EXISTS CRITERION_TYPE;
DROP TABLE IF EXISTS COUNTRY;
DROP TABLE IF EXISTS REGION;
DROP TABLE IF EXISTS SITE;

CREATE TABLE SITE (
    UniqNum INTEGER PRIMARY KEY,
    Name    TEXT    NOT NULL,
    Desc    TEXT    NOT NULL,
    Just    TEXT,
    Lat     REAL    CHECK ( -180 < Lat AND
                           Lat < 180),
    Long    REAL    CHECK ( -180 < Long AND
                           Long < 180),
    Area    REAL    NOT NULL
                    CHECK (Area >= 0),
    DateIn  DATE    NOT NULL
);

CREATE TABLE SITE_NAME (
    Site          INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                                    ON UPDATE CASCADE
                          PRIMARY KEY,
    SanitizedName TEXT    NOT NULL
);

CREATE TABLE DOSSIER (
    Site   INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                             ON UPDATE CASCADE
                   PRIMARY KEY,
    IdNo   INTEGER NOT NULL,
    RevBis TEXT
);

CREATE TABLE DANGER (
    Site   INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                             ON UPDATE CASCADE,
    Period INTEGER,
    Start  DATE    NOT NULL,
    End    DATE    CHECK (END > START),
    PRIMARY KEY (
        Site,
        Period
    ),
    CHECK (Start <= End)
);

CREATE TABLE SEC_DATE (
    Site INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                           ON UPDATE CASCADE
                 NOT NULL,
    Date DATE    NOT NULL,
    PRIMARY KEY (
        Site,
        Date
    )
);

CREATE TABLE REGION (
    ID   INTEGER PRIMARY KEY,
    Name TEXT    NOT NULL
);

CREATE TABLE COUNTRY (
    ID   INTEGER PRIMARY KEY,
    Name TEXT    NOT NULL,
    Reg  INTEGER REFERENCES REGION (ID)
                 NOT NULL
);

CREATE TABLE UDNP (
    Country   INTEGER PRIMARY KEY
                 REFERENCES COUNTRY (ID) ON DELETE RESTRICT
                                         ON UPDATE CASCADE,
    UDNP TEXT
);


CREATE TABLE ISO (
    Country  INTEGER REFERENCES COUNTRY (ID) ON DELETE RESTRICT
                                        ON UPDATE CASCADE
                PRIMARY KEY,
    ISO TEXT
);

CREATE TABLE LOCATED_IN (
    Site    INTEGER     REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                              ON UPDATE CASCADE,
    Country INTEGER    REFERENCES COUNTRY (ID) ON DELETE RESTRICT
                                              ON UPDATE CASCADE
                                              NOT NULL,
    PRIMARY KEY (
        Site,
        Country
    )
);

CREATE TABLE CRITERION_TYPE (
    Type  CHAR PRIMARY KEY,
    Label TEXT NOT NULL
);

CREATE TABLE CRITERION (
    Num   INTEGER PRIMARY KEY,
    Type  CHAR    NOT NULL
                  REFERENCES CRITERION_TYPE (Type) ON DELETE RESTRICT
                                                   ON UPDATE CASCADE,
    Descr TEXT    NOT NULL
);

CREATE TABLE APPLIES_TO (
    Crit INTEGER REFERENCES CRITERION (Num) ON DELETE RESTRICT
                                            ON UPDATE CASCADE,
    Site INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                           ON UPDATE CASCADE,
    PRIMARY KEY (
        Crit,
        Site
    )
);

CREATE TRIGGER "CheckDanger"
        BEFORE INSERT
            ON DANGER
      FOR EACH ROW
BEGIN
    SELECT CASE
               WHEN iif(EXISTS (
                            SELECT 1
                              FROM DANGER d
                             WHERE d.site = new.site AND
                                   ( (d.end IS NULL AND
                                      new.end IS NULL) OR
                                     (new.start < d.start AND
                                      (d.start < new.end OR
                                       new.end IS NULL) ) OR
                                     (new.start < d.end AND
                                      (d.end < new.end OR
                                       new.end IS NULL) ) OR
                                     (d.start < new.start AND
                                      (new.start < d.end OR
                                       d.end IS NULL) ) OR
                                     (d.start < new.end AND
                                      (new.end < d.end OR
                                       d.end IS NULL) ) )
                        ), 1, 0) THEN RAISE(ABORT, 'Overlapping time periods')
           END;
END;
