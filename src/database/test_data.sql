BEGIN TRANSACTION;

INSERT INTO REGION (Id, Name) VALUES (1, 'Europe and North America'), (2, 'Arab States');

INSERT INTO COUNTRY (ID, UDNP, Name, Reg) VALUES
    (1, 'Portugal', 'Portugal', 1),
    (2, 'Spain', 'Spain', 1),
    (3, 'Egypt', 'Egypt', 2);
INSERT INTO UDNP (ID, UDNP) VALUES (1, 'Portugal'), (2, 'Spain'), (3, 'Egypt');
INSERT INTO ISO (ID, ISO) VALUES (1, 'PT'), (2, 'ES'), (3, 'EG');

INSERT INTO CRITERION (Num, Type, Descr) VALUES
    (1,  'C', 'Represents a masterpiece of human creative genius'),
    (2,  'C', 'Exhibits an important interchange of human values over a span of time or within a cultural area'),
    (3,  'C', 'Bears a unique or exceptional testimony to a cultural tradition or civilization'),
    (4,  'C', 'Is an outstanding example of a type of building, architectural ensemble or landscape'),
    (5,  'C', 'Is an outstanding example of a traditional human settlement or land-use'),
    (6,  'C', 'Is directly or tangibly associated with events, traditions, ideas or beliefs of outstanding significance'),
    (7,  'N', 'Contains superlative natural phenomena or areas of exceptional natural beauty'),
    (8,  'N', 'Is an outstanding example representing major stages of the earth''s history'),
    (9,  'N', 'Is an outstanding example of significant ongoing ecological and biological processes'),
    (10, 'N', 'Contains the most important natural habitats for in-situ conservation of biological diversity');

INSERT INTO SITE (UniqNum, Name, Desc, Just, Lat, Long, Area, DateIn) VALUES
    (1, 'Cultural Landscape of Sintra',
        'A hilltop landscape of palaces, gardens and a Moorish castle west of Lisbon.',
        'An early example of European Romantic architecture and landscape design.',
        38.79, -9.39, 946, 1995),
    (2, 'Abu Mena',
        'Ruins of an early Christian pilgrimage town in the desert west of Alexandria.',
        NULL, 30.84, 29.66, 182, 1979),
    (3, 'Garajonay National Park',
        'A laurel forest covering the highest part of the island of La Gomera.',
        'Preserves one of the best remaining examples of laurisilva forest.',
        28.12, -17.24, 3984, 1986);

INSERT INTO DOSSIER (Site, IdNo, RevBis) VALUES (1, 723, NULL), (3, 380, 'rev');
INSERT INTO LOCATED_IN (Site, Country) VALUES (1, 1), (2, 3), (3, 2);
INSERT INTO APPLIES_TO (Crit, Site) VALUES (2, 1), (4, 1), (5, 1), (4, 2), (7, 3), (9, 3);
INSERT INTO DANGER (Site, Period, Start, End) VALUES (2, 1, 2001, NULL);
INSERT INTO SEC_DATE (Site, Date) VALUES (3, 2012);

COMMIT;
