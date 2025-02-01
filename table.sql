CREATE TABLE media_feedback (
    date DATE,
    territoire TEXT,
    sujet TEXT,
    nb_articles INT,
    media TEXT,
    article TEXT,
    theme TEXT,
    nuance BOOLEAN,
    sentiment TEXT,
    factuel BOOLEAN,
);

COPY media_feedback (date, territoire, sujet, theme, qualite_du_retour, media, articles) 
FROM '/Users/gklajer/Downloads/Data.csv' 
DELIMITER E'\t'
CSV HEADER;

COPY media_feedback (date, territoire, sujet, theme, qualite_du_retour, media, articles)
FROM '/Users/gklajer/Downloads/Data.tsv'
DELIMITER E'\t'
CSV HEADER;