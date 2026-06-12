# insy-board — ein einfaches Schwarzes Brett (Pinnwand)
# Begleitprojekt zum Modul Informationssysteme (FHNW)
#
# Stack: Flask + psycopg2 (rohe SQL-Strings, kein ORM) + PostgreSQL.
# Die App ist bewusst kurz und einfach gehalten — sie soll gelesen,
# verstanden und an drei markierten Stellen (TODO-1/2/3) erweitert werden.

import os
import platform

import psycopg2
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Hostname dieser Maschine — wird im Footer jeder Seite angezeigt.
# Später (Load Balancer vor zwei Web-VMs) sieht man daran, WELCHE VM
# die Antwort geliefert hat.
HOSTNAME = platform.node()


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

    # TODO-1 (Thema 03): Statistik — Anzahl aller Einträge (COUNT(*))
    # Schreiben Sie eine SQL-Query, die zählt, wie viele Einträge in der
    # Tabelle eintraege stehen. Die Query liefert genau EINE Zeile mit
    # EINER Spalte zurück: die Anzahl. Das Ergebnis wird auf der
    # Startseite als Statistik angezeigt ("Einträge insgesamt: ...").
    # Solange der Query-String leer ist, zeigt die Seite ein "?" an.
    anzahl_query = ""  # <-- hier Ihre SQL-Query eintragen ("SELECT ...")

    if anzahl_query:
        cur.execute(anzahl_query)
        anzahl = cur.fetchone()[0]
    else:
        anzahl = "?"  # Fallback, solange TODO-1 nicht gelöst ist

    cur.close()
    conn.close()
    return render_template(
        "index.html", eintraege=eintraege, anzahl=anzahl, hostname=HOSTNAME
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
    """Suche: GET /suche?q=Suchbegriff — durchsucht die Titel."""
    q = request.args.get("q", "")

    # TODO-2 (Thema 05): Suche — WHERE titel ILIKE ...
    # Schreiben Sie eine SQL-Query, die alle Einträge findet, deren titel
    # den Suchbegriff enthält (Gross-/Kleinschreibung egal -> ILIKE).
    # Spalten wie auf der Startseite: id, titel, text, autor, erstellt.
    # Tipp: WHERE titel ILIKE %s — als Parameter wird unten das Muster
    # "%" + q + "%" übergeben. Das Ergebnis wird in templates/suche.html
    # als Trefferliste (Karten) angezeigt.
    suche_query = ""  # <-- hier Ihre SQL-Query eintragen ("SELECT ...")

    if not suche_query:
        # Fallback, solange TODO-2 nicht gelöst ist
        hinweis = "Die Suche ist noch nicht implementiert (TODO-2 in app.py)."
        return render_template(
            "suche.html", q=q, eintraege=None, hinweis=hinweis, hostname=HOSTNAME
        )

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(suche_query, ("%" + q + "%",))
    eintraege = cur.fetchall()
    cur.close()
    conn.close()
    return render_template(
        "suche.html", q=q, eintraege=eintraege, hinweis=None, hostname=HOSTNAME
    )


@app.route("/loeschen/<int:eintrag_id>", methods=["POST"])
def loeschen(eintrag_id):
    """Löscht einen Eintrag (Knopf auf jeder Karte der Startseite)."""
    # TODO-3 (Thema 09): Löschen — DELETE eines Eintrags per id
    # Schreiben Sie eine SQL-Query, die den Eintrag mit der übergebenen
    # id aus der Tabelle eintraege löscht. Tipp: DELETE ... WHERE id = %s
    # — die id wird unten als Parameter übergeben. Die Query liefert
    # nichts zurück; nach dem Löschen leitet die Route zur Startseite um.
    loeschen_query = ""  # <-- hier Ihre SQL-Query eintragen ("DELETE ...")

    if not loeschen_query:
        # Fallback, solange TODO-3 nicht gelöst ist
        return "Löschen ist noch nicht implementiert (TODO-3 in app.py).", 501

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(loeschen_query, (eintrag_id,))
    conn.commit()  # ohne commit() bleibt das DELETE wirkungslos!
    cur.close()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Nur für lokale Tests gedacht — auf der VM läuft die App über
    # gunicorn (siehe insy-webapp.service bzw. README.md).
    app.run(host="127.0.0.1", port=8000, debug=True)
