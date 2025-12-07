import os
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

def read_secret(path_env, fallback_env):
    path = os.getenv(path_env)
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return os.getenv(fallback_env, "")

def get_db_conn():
    password = read_secret("APP_DB_PASSWORD_FILE", "APP_DB_PASSWORD")
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "appuser"),
        password=password,
        dbname=os.getenv("DB_NAME", "appdb"),
    )
    return conn

@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "field 'name' is required"}), 400

    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO items(name) VALUES (%s) RETURNING id;", (name,))
    item_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": item_id, "name": name}), 200

@app.route("/health", methods=["GET"])
def health():
    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
