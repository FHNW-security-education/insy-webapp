# insy-board — ein einfaches Schwarzes Brett (Pinnwand)
# Begleitprojekt zum Modul Informationssysteme (FHNW)
#
# Stack: Flask + psycopg2 (rohe SQL-Strings, kein ORM) + PostgreSQL.
# Die App ist bewusst kurz und einfach gehalten — sie soll gelesen,
# verstanden und an drei markierten Stellen (TODO-1/2/3) erweitert werden.

import os
import platform
import sys

import psycopg2
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Hostname dieser Maschine — wird im Footer jeder Seite angezeigt.
# Später (Load Balancer vor zwei Web-VMs) sieht man daran, WELCHE VM
# die Antwort geliefert hat.
HOSTNAME = platform.node()

# ---------------------------------------------------------------------------
# Die drei Erweiterungspunkte: Tragen Sie hier im Verlauf des Semesters
# Ihre SQL-Queries ein. Solange eine Query leer ist, ist das zugehörige
# Feature auf der Webseite UNSICHTBAR — die App läuft trotzdem vollständig
# (Einträge anzeigen und anpinnen). Sobald Sie die Query eintragen und die
# App neu starten, erscheint das Feature.
# ---------------------------------------------------------------------------

# TODO-1 (Thema 03): Statistik — Anzahl aller Einträge (COUNT(*))
# Schreiben Sie eine SQL-Query, die zählt, wie viele Einträge in der
# Tabelle eintraege stehen. Die Query liefert genau EINE Zeile mit
# EINER Spalte zurück: die Anzahl. Sobald die Query eingetragen ist,
# erscheint auf der Startseite die Statistikzeile
# ("Einträge insgesamt: ...") — vorher ist sie unsichtbar.
STATISTIK_QUERY = ""  # <-- hier Ihre SQL-Query eintragen ("SELECT ...")

# TODO-2 (Thema 05): Suche — WHERE titel ILIKE ...
# Schreiben Sie eine SQL-Query, die alle Einträge findet, deren titel
# den Suchbegriff enthält (Gross-/Kleinschreibung egal -> ILIKE).
# Spalten wie auf der Startseite: id, titel, text, autor, erstellt.
# Tipp: WHERE titel ILIKE %s — als Parameter wird in der Route /suche
# das Muster "%" + q + "%" übergeben. Sobald die Query eingetragen ist,
# erscheint das Suchfeld auf der Startseite — vorher ist es unsichtbar.
SUCHE_QUERY = ""  # <-- hier Ihre SQL-Query eintragen ("SELECT ...")

# TODO-3 (Thema 09): Löschen — DELETE eines Eintrags per id
# Schreiben Sie eine SQL-Query, die den Eintrag mit der übergebenen id
# aus der Tabelle eintraege löscht. Tipp: DELETE ... WHERE id = %s —
# die id wird in der Route /loeschen als Parameter übergeben. Sobald die
# Query eingetragen ist, bekommt jede Karte auf der Startseite einen
# Löschen-Knopf — vorher ist er unsichtbar.
LOESCHEN_QUERY = ""  # <-- hier Ihre SQL-Query eintragen ("DELETE ...")

# Feature-Flags: ein Feature ist aktiv, sobald seine Query eingetragen ist.
statistik_aktiv = bool(STATISTIK_QUERY.strip())
suche_aktiv = bool(SUCHE_QUERY.strip())
loeschen_aktiv = bool(LOESCHEN_QUERY.strip())


def get_db_connection():
    """Öffnet eine Verbindung zur PostgreSQL-Datenbank.

    Die Verbindungsdaten kommen aus Umgebungsvariablen. So kann die App
    ohne Code-Änderung auf eine andere Datenbank zeigen — z. B. auf die
    gemeinsame Team-DB oder die DB im Docker-Container: einfach DB_HOST
    umstellen (siehe README.md und insy-webapp.service).
    """
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        dbname=os.environ.get("DB_NAME", "insyboard"),
        user=os.environ.get("DB_USER", "insyapp"),
        password=os.environ.get("DB_PASS", "insyapp"),
    )


@app.route("/")
def index():
    """Startseite: zeigt alle Einträge, neueste zuerst."""
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, titel, text, autor, erstellt"
        " FROM eintraege ORDER BY erstellt DESC"
    )
    eintraege = cur.fetchall()

    # Statistik (TODO-1) — läuft nur, wenn die Query eingetragen ist.
    anzahl = None
    if statistik_aktiv:
        try:
            cur.execute(STATISTIK_QUERY)
            anzahl = cur.fetchone()[0]
        except psycopg2.Error as fehler:
            # Fehlerhafte Query: Die App stürzt nicht ab. Der Fehler landet
            # auf stderr und damit im Journal (journalctl -u insy-webapp);
            # die Statistik bleibt für diese Anfrage unsichtbar.
            print("TODO-1 (Statistik) — SQL-Fehler:", fehler, file=sys.stderr)
            conn.rollback()  # fehlgeschlagene Transaktion zurücksetzen

    cur.close()
    conn.close()
    return render_template(
        "index.html",
        eintraege=eintraege,
        anzahl=anzahl,
        statistik_aktiv=anzahl is not None,  # aus, wenn Query leer/fehlerhaft
        suche_aktiv=suche_aktiv,
        loeschen_aktiv=loeschen_aktiv,
        hostname=HOSTNAME,
    )


@app.route("/neu", methods=["POST"])
def neu():
    """Legt einen neuen Eintrag an (Formular auf der Startseite)."""
    titel = request.form["titel"]
    text = request.form["text"]
    autor = request.form["autor"]

    conn = get_db_connection()
    cur = conn.cursor()
    # %s-Platzhalter: psycopg2 setzt die Werte sicher ein (Schutz vor
    # SQL-Injection — NIE Werte direkt in den SQL-String kleben!).
    cur.execute(
        "INSERT INTO eintraege (titel, text, autor) VALUES (%s, %s, %s)",
        (titel, text, autor),
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))


@app.route("/suche")
def suche():
    """Suche: GET /suche?q=Suchbegriff — durchsucht die Titel (TODO-2)."""
    if not suche_aktiv:
        # Suche noch nicht eingebaut -> kommentarlos zur Startseite
        return redirect(url_for("index"))

    q = request.args.get("q", "")
    conn = get_db_connection()
    cur = conn.cursor()
    eintraege = None
    try:
        cur.execute(SUCHE_QUERY, ("%" + q + "%",))
        eintraege = cur.fetchall()
    except psycopg2.Error as fehler:
        # Fehlerhafte Query: Die App stürzt nicht ab. Der Fehler landet
        # auf stderr und damit im Journal (journalctl -u insy-webapp).
        print("TODO-2 (Suche) — SQL-Fehler:", fehler, file=sys.stderr)
        conn.rollback()  # fehlgeschlagene Transaktion zurücksetzen
    cur.close()
    conn.close()

    if eintraege is None:
        # Query fehlgeschlagen -> Feature für diese Anfrage aus
        return redirect(url_for("index"))
    return render_template(
        "suche.html", q=q, eintraege=eintraege, hostname=HOSTNAME
    )


@app.route("/loeschen/<int:eintrag_id>", methods=["POST"])
def loeschen(eintrag_id):
    """Löscht einen Eintrag (Knopf auf jeder Karte der Startseite, TODO-3)."""
    if not loeschen_aktiv:
        # Löschen noch nicht eingebaut -> kommentarlos zur Startseite
        return redirect(url_for("index"))

    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(LOESCHEN_QUERY, (eintrag_id,))
        conn.commit()  # ohne commit() bleibt das DELETE wirkungslos!
    except psycopg2.Error as fehler:
        # Fehlerhafte Query: Die App stürzt nicht ab. Der Fehler landet
        # auf stderr und damit im Journal (journalctl -u insy-webapp).
        print("TODO-3 (Löschen) — SQL-Fehler:", fehler, file=sys.stderr)
        conn.rollback()  # fehlgeschlagene Transaktion zurücksetzen
    cur.close()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Nur für lokale Tests gedacht — auf der VM läuft die App über
    # gunicorn (siehe insy-webapp.service bzw. README.md).
    app.run(host="127.0.0.1", port=8000, debug=True)
