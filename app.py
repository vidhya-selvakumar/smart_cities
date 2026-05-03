from flask import Flask, render_template, request, redirect, url_for, session
import db
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

db.init_db()

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        result = cur.fetchone()
        conn.close()

        if result:
            session["user"] = user
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Login")

    return render_template("login.html")
@app.route("/dashboard")
def dashboard():
    conn = db.connect()
    cur = conn.cursor()

    tables = ["households","visitors","parking","staff","gym","pool","hall","garden"]
    stats = {}

    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        stats[t.capitalize()] = cur.fetchone()[0]

    conn.close()

    return render_template("dashboard.html", stats=stats)

@app.route("/map")
def map_view():
    return render_template("map.html")

# ---------------- GENERIC MODULE ----------------
@app.route("/module/<table>", methods=["GET", "POST"])
def module(table):

    table_fields = {
        "households": ["name", "members"],
        "visitors": ["name", "purpose"],
        "staff": ["name", "role"],
        "parking": ["slot", "status"],
        "gym": ["name", "usage"],
        "pool": ["name", "shift"],
        "hall": ["name", "booking"],
        "garden": ["name", "maintenance"]
    }

    if table not in table_fields:
        return "Invalid Table"

    fields = table_fields[table]

    conn = db.connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # ADD
    if request.method == "POST":
        values = [request.form.get(f) for f in fields]

        query = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(['?']*len(fields))})"
        cur.execute(query, values)
        conn.commit()

    # SEARCH
    search = request.args.get("search")
    if search:
        cur.execute(f"SELECT * FROM {table} WHERE id=?", (search,))
    else:
        cur.execute(f"SELECT * FROM {table}")

    data = cur.fetchall()
    conn.close()

    return render_template("module.html", table=table, fields=fields, data=data)

@app.route("/delete/<table>/<int:id>")
def delete(table, id):
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {table} WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(f"/module/{table}")

@app.route("/edit/<table>/<int:id>", methods=["GET", "POST"])
def edit(table, id):

    table_fields = {
        "households": ["name", "members"],
        "visitors": ["name", "purpose"],
        "staff": ["name", "role"],
        "parking": ["slot", "status"],
        "gym": ["name", "usage"],
        "pool": ["name", "shift"],
        "hall": ["name", "booking"],
        "garden": ["name", "maintenance"]
    }

    fields = table_fields[table]

    conn = db.connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == "POST":
        values = [request.form.get(f) for f in fields]
        if all(values):   # IMPORTANT FIX
            query = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(['?']*len(fields))})"
            cur.execute(query, values)
            conn.commit()

        update_query = ", ".join([f"{f}=?" for f in fields])
        cur.execute(f"UPDATE {table} SET {update_query} WHERE id=?", (*values, id))
        conn.commit()
        conn.close()

        return redirect(f"/module/{table}")

    cur.execute(f"SELECT * FROM {table} WHERE id=?", (id,))
    data = cur.fetchone()
    conn.close()

    return render_template("edit.html", table=table, fields=fields, data=data, id=id)

if __name__ == "__main__":
    app.run(debug=True)