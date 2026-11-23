CREATE TABLE SITE (
    UniqNum INTEGER PRIMARY KEY,
    Name    TEXT    NOT NULL,
    Desc    TEXT    NOT NULL,
    Just    TEXT,
    Lat     REAL    NOT NULL
                    CHECK ( -180 < Lat AND
                           Lat < 180),
    Long    REAL    NOT NULL
                    CHECK ( -180 < Long AND
                           Long < 180),
    Area    REAL    NOT NULL
                    CHECK (Area > 0),
    DateIn  DATE    NOT NULL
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
    Id   INTEGER PRIMARY KEY,
    Name TEXT    NOT NULL
);

CREATE TABLE COUNTRY (
    UDNP TEXT    PRIMARY KEY
                 NOT NULL,
    Name TEXT    NOT NULL,
    Reg  INTEGER REFERENCES REGION (Id) ON DELETE RESTRICT
                                        ON UPDATE CASCADE
                 NOT NULL
);

CREATE TABLE ISO (
    UDNP TEXT REFERENCES COUNTRY (UDNP) ON DELETE RESTRICT
                                        ON UPDATE CASCADE
              PRIMARY KEY,
    ISO  TEXT
);

CREATE TABLE LOCATED_IN (
    Site    INTEGER REFERENCES SITE (UniqNum) ON DELETE RESTRICT
                                              ON UPDATE CASCADE,
    Country TEXT    REFERENCES COUNTRY (UDNP) ON DELETE RESTRICT
                                              ON UPDATE CASCADE
                    NOT NULL,
    PRIMARY KEY (
        Site,
        Country
    )
);

CREATE TABLE CRITERION (
    Num   INTEGER PRIMARY KEY,
    Type  CHAR    NOT NULL,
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
