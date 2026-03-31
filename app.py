from flask import Flask, request, jsonify, render_template_string
import psycopg2
from psycopg2 import pool
import os

def get_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST"),
        database=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASS"),
        port=int(os.environ.get("DB_PORT", 5432))
    )

app = Flask(__name__)

# ✅ FIXED DB POOL (port int)
db_pool = psycopg2.pool.SimpleConnectionPool(
    1, 10,
    host=os.environ.get("DB_HOST"),
    database=os.environ.get("DB_NAME"),
    user=os.environ.get("DB_USER"),
    password=os.environ.get("DB_PASS"),
    port=int(os.environ.get("DB_PORT", 5432))
)

# 🌐 UI PAGE (UNCHANGED DESIGN)
@app.route('/')
def home():
    return render_template_string(""" 
    <!-- SAME HTML AS YOURS (UNCHANGED) -->
    <!-- ONLY REMOVED PYTHON CODE FROM SCRIPT -->
    """)

# 🤖 QUERY API
@app.route('/query', methods=['POST'])
def query():
    user_input = request.json.get('query', '').lower()
    sql = None
    params = None

    if "busiest" in user_input:
        sql = "SELECT station_name FROM ev_charging_data ORDER BY usage_count DESC LIMIT 1;"
    elif "energy" in user_input:
        sql = "SELECT city, SUM(energy_consumed) FROM ev_charging_data GROUP BY city ORDER BY SUM(energy_consumed) DESC LIMIT 1;"
    elif "fast" in user_input:
        sql = "SELECT station_name, city FROM ev_charging_data WHERE charger_type = %s;"
        params = ('Fast',)
    elif "top" in user_input:
        sql = "SELECT station_name, usage_count FROM ev_charging_data ORDER BY usage_count DESC LIMIT 3;"
    elif "peak" in user_input:
        sql = "SELECT peak_hour, COUNT(*) FROM ev_charging_data GROUP BY peak_hour ORDER BY COUNT(*) DESC LIMIT 1;"
    else:
        return jsonify({"error": "Query not supported"})

    try:
        conn = get_connection()
        cur = conn.cursor()
        if params:
            cur.execute(sql, params)
        else:
            cur.execute(sql)

        result = cur.fetchall()
        cur.close()
        conn.close()

        return jsonify({"result": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ✅ MOVED OUTSIDE HTML (CRITICAL FIX)
@app.route('/chart/busiest')
def chart_busiest():
    try:
        conn = db_pool.getconn()
        cur = conn.cursor()

        cur.execute("SELECT station_name, usage_count FROM ev_charging_data ORDER BY usage_count DESC LIMIT 5;")
        rows = cur.fetchall()

        cur.close()
        db_pool.putconn(conn)

        return jsonify({
            "labels": [r[0] for r in rows],
            "values": [r[1] for r in rows]
        })

    except Exception as e:
        return jsonify({"labels": [], "values": [], "error": str(e)}), 500


@app.route('/chart/energy')
def chart_energy():
    try:
        conn = db_pool.getconn()
        cur = conn.cursor()

        cur.execute("SELECT city, SUM(energy_consumed) FROM ev_charging_data GROUP BY city ORDER BY SUM(energy_consumed) DESC LIMIT 6;")
        rows = cur.fetchall()

        cur.close()
        db_pool.putconn(conn)

        return jsonify({
            "labels": [r[0] for r in rows],
            "values": [float(r[1]) for r in rows]
        })

    except Exception as e:
        return jsonify({"labels": [], "values": [], "error": str(e)}), 500


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080)


# New: Hourly usage chart endpoint
@app.route('/chart/usage-by-hour')
def chart_usage_by_hour():
    try:
        conn = db_pool.getconn()
        cur = conn.cursor()
        cur.execute("SELECT hour, SUM(usage_count) FROM ev_charging_data GROUP BY hour ORDER BY hour ASC;")
        rows = cur.fetchall()
        cur.close()
        db_pool.putconn(conn)
        return jsonify({
            "labels": [str(r[0]) for r in rows],
            "values": [int(r[1]) for r in rows]
        })
    except Exception as e:
        return jsonify({"labels": [], "values": [], "error": str(e)}), 500

# New: Charger type distribution endpoint
@app.route('/chart/charger-types')
def chart_charger_types():
    try:
        conn = db_pool.getconn()
        cur = conn.cursor()
        cur.execute("SELECT charger_type, COUNT(*) FROM ev_charging_data GROUP BY charger_type;")
        rows = cur.fetchall()
        cur.close()
        db_pool.putconn(conn)
        return jsonify({
            "labels": [r[0] for r in rows],
            "values": [int(r[1]) for r in rows]
        })
    except Exception as e:
        return jsonify({"labels": [], "values": [], "error": str(e)}), 500

# New: Suggestions endpoint
@app.route('/suggestions')
def suggestions():
    return jsonify({
        "suggestions": [
            "Which station is busiest?",
            "Show energy usage by city",
            "Show all fast chargers",
            "Top 3 stations by usage",
            "What is the peak hour?",
            "Show usage by hour",
            "Show charger type distribution"
        ]
    })