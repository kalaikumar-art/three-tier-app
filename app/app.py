import json
import os
import psycopg2
from flask import Flask, request, redirect
from markupsafe import escape

app = Flask(__name__)
_cfg = None

def load_config():
    if os.environ.get("DB_HOST"):
        return {"host": os.environ["DB_HOST"], "port": 5432,
                "dbname": "notes", "username": "notes",
                "password": os.environ["DB_PASSWORD"]}
    import boto3
    sm = boto3.client("secretsmanager", region_name="ap-south-1")
    return json.loads(sm.get_secret_value(SecretId="notes/db")["SecretString"])

def conn():
    global _cfg
    if _cfg is None:
        _cfg = load_config()
    c = psycopg2.connect(host=_cfg["host"], port=_cfg["port"],
                         dbname=_cfg["dbname"], user=_cfg["username"],
                         password=_cfg["password"], connect_timeout=5)
    cur = c.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, body TEXT, created TIMESTAMP DEFAULT now())")
    c.commit()
    return c

@app.route("/health")
def health():
    return "ok"

@app.route("/")
def home():
    try:
        c = conn()
        cur = c.cursor()
        cur.execute("SELECT id, body FROM notes ORDER BY id DESC LIMIT 50")
        rows = cur.fetchall()
        c.close()
    except Exception as e:
        return "Database not ready: " + str(escape(e)), 503
    items = "".join("<li>%s</li>" % escape(r[1]) for r in rows)
    return ("<h1>Notes app v2</h1>"
            "<form method='post' action='/add'>"
            "<input name='note'><button>Add</button></form>"
            "<ul>" + items + "</ul>")

@app.route("/add", methods=["POST"])
def add():
    c = conn()
    cur = c.cursor()
    cur.execute("INSERT INTO notes (body) VALUES (%s)", (request.form["note"],))
    c.commit()
    c.close()
    return redirect("/")
