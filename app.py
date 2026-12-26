import os
from flask import Flask, jsonify
import pymysql
import redis

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("MYSQL_DATABASE") or os.getenv("POSTGRES_DB", "appdb")
DB_USER = os.getenv("MYSQL_USER") or os.getenv("POSTGRES_USER", "appuser")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD") or os.getenv("POSTGRES_PASSWORD", "")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def get_redis():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=5,
    )


@app.route("/")
def index():
    r = get_redis()
    visits = r.incr("visits")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT VERSION();")
            db_version = cur.fetchone()[0]

    return jsonify({
        "message": "Hello World from Flask!",
        "redis_visits": visits,
        "mysql_version": db_version,
    })


@app.route("/health")
def health():
    try:
        r = get_redis()
        r.ping()
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
        return jsonify({"status": "ok"}), 200
    except Exception as exc:
        return jsonify({"status": "error", "detail": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
