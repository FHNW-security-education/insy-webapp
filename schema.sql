-- schema.sql — Tabelle und Startdaten für insy-board
-- Laden (als postgres-Benutzer, siehe README.md):
--   sudo -u postgres psql -d insyboard < schema.sql

CREATE TABLE eintraege (
    id       SERIAL PRIMARY KEY,
    titel    TEXT NOT NULL,
    text     TEXT NOT NULL,
    autor    TEXT NOT NULL,
    erstellt TIMESTAMP DEFAULT now()
);

-- Der App-Benutzer braucht Rechte auf Tabelle und id-Sequenz,
-- sonst kann die App nichts lesen oder schreiben.
GRANT SELECT, INSERT, DELETE ON eintraege TO insyapp;
GRANT USAGE ON SEQUENCE eintraege_id_seq TO insyapp;

-- Drei Start-Einträge, damit das Brett nicht leer ist:
INSERT INTO eintraege (titel, text, autor) VALUES
    ('Willkommen auf dem insy-board!',
     'Dieses Schwarze Brett läuft auf Ihrer eigenen Server-VM: nginx, Flask und PostgreSQL — alles selbst aufgesetzt. Herzlich willkommen!',
     'Das Dozententeam'),
    ('Tipp der Woche',
     'Wer die Shell beherrscht, beherrscht den Server: mit cd, ls, less und grep kommt man erstaunlich weit.',
     'Modul Informationssysteme'),
    ('Lerngruppe gesucht',
     'Suche Mitstreiter:innen für die Übungen am Freitagnachmittag. Belohnung: gemeinsames Debugging und Kaffee.',
     'Studi aus dem 1. Semester');
