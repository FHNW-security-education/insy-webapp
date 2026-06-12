# insy-board — Schwarzes Brett

Begleitprojekt zum Modul **Informationssysteme (FHNW)**.

insy-board ist ein einfaches Schwarzes Brett (Pinnwand): Einträge mit Titel,
Text und Autor:in werden in einer PostgreSQL-Datenbank gespeichert und auf
einer Webseite angezeigt. Die App ist absichtlich kurz und gut lesbar — Sie
deployen sie im Verlauf des Semesters auf Ihrer eigenen Debian-VM und bauen
sie an drei markierten Stellen (`TODO-1/2/3`) selbst aus.

Stack: **nginx (Reverse Proxy) → gunicorn/Flask → PostgreSQL**.
Alles kommt aus Debian-Paketen — **kein pip, kein venv**.

## Dateien

| Datei | Zweck |
|---|---|
| `app.py` | Die Flask-App (rohe SQL-Strings, kein ORM) — enthält TODO-1/2/3 |
| `templates/index.html` | Startseite: Einträge, Formular, Suchfeld |
| `templates/suche.html` | Trefferliste der Suche |
| `static/style.css` | Stylesheet (FHNW-Gelb) |
| `schema.sql` | Tabelle `eintraege` + drei Start-Einträge |
| `insy-webapp.service` | systemd-Unit für gunicorn (Thema 06) |
| `nginx-site.conf` | Beispiel-Reverse-Proxy für nginx (Thema 08) |

## Schnellstart (auf der Debian-12-VM)

### 1. Pakete installieren

```bash
sudo apt install python3-flask python3-psycopg2 gunicorn postgresql nginx git
```

### 2. Datenbank und Benutzer anlegen, Schema laden

```bash
sudo -u postgres createuser --pwprompt insyapp   # Passwort: insyapp
sudo -u postgres createdb -O insyapp insyboard
sudo -u postgres psql -d insyboard < schema.sql
```

### 3. App im Dev-Modus starten und testen

```bash
gunicorn -b 127.0.0.1:8000 app:app
# in einem zweiten Terminal:
curl http://localhost:8000
```

Später läuft die App als Dienst (`insy-webapp.service`, Thema 06) und wird
über nginx von aussen erreichbar (`nginx-site.conf`, Thema 08).

## Die drei Erweiterungspunkte (in `app.py`)

Die SQL-Kenntnisse dazu haben Sie aus dem Datenbank-Modul — hier wenden Sie
sie an einem laufenden System an. Die App läuft ohne diese Queries; das
jeweilige Feature wird erst sichtbar, wenn die Query eingetragen ist.
Fehlerhafte Query: Feature bleibt aus, Fehler steht im Log
(`journalctl -u insy-webapp`).

| Marker | Thema | Aufgabe |
|---|---|---|
| `TODO-1` | 03 | `COUNT(*)`-Statistik: Anzahl der Einträge auf der Startseite |
| `TODO-2` | 05 | Suche über `GET /suche?q=...` mit `WHERE titel ILIKE ...` |
| `TODO-3` | 09 | Löschen eines Eintrags per id über `POST /loeschen/<id>` |

## Konfiguration über Umgebungsvariablen

| Variable | Default | Bedeutung |
|---|---|---|
| `DB_HOST` | `localhost` | DB-Server — **der Hebel** für die gemeinsame Team-DB bzw. die Docker-DB: einfach auf die andere Maschine zeigen lassen |
| `DB_NAME` | `insyboard` | Name der Datenbank |
| `DB_USER` | `insyapp` | DB-Benutzer |
| `DB_PASS` | `insyapp` | Passwort des DB-Benutzers |

Beispiel (App gegen die gemeinsame DB auf VM A fahren):

```bash
DB_HOST=10.0.0.5 gunicorn -b 127.0.0.1:8000 app:app
```

Im Dienst-Betrieb werden die Variablen über die `Environment=`-Zeilen in
`insy-webapp.service` gesetzt.

---

*Begleitprojekt zum Modul Informationssysteme (FHNW).*
