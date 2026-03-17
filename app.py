from flask import Flask, request, render_template_string, redirect
import sqlite3, json, os

app = Flask(__name__)

# -------- DATABASE --------
conn = sqlite3.connect("school.db")
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS results (
    student_id TEXT PRIMARY KEY,
    name TEXT,
    subjects TEXT,
    total INTEGER,
    average REAL
)''')

conn.commit()
conn.close()

# -------- HOME HTML --------
home_html = """
<h2>📊 Result Checker</h2>
<form method="post">
    <input name="student_id" placeholder="Enter Student ID" required>
    <button type="submit">Check</button>
</form>

<br>
<a href="/admin">👉 Admin Panel</a>

{% if result %}
<hr>
<h3>👤 {{result[1]}}</h3>

{% for sub, mark in subjects.items() %}
<p>📘 {{sub}}: {{mark}}</p>
{% endfor %}

<p>📊 Total: {{result[3]}}</p>
<p>📈 Average: {{result[4]}}</p>

{% elif checked %}
<p style="color:red;">❌ No result found</p>
{% endif %}
"""

# -------- ADMIN HTML --------
admin_html = """
<h2>⚙️ Admin Panel</h2>

<form method="post">
    <input name="student_id" placeholder="Student ID" required><br>
    <input name="name" placeholder="Name" required><br><br>

    <textarea name="subjects" placeholder="Math:80, English:70, Physics:90"></textarea><br><br>

    <button type="submit">Save</button>
</form>

<br>
<a href="/">⬅ Back</a>
"""

# -------- ROUTES --------
@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    subjects = {}
    checked = False

    if request.method == "POST":
        checked = True
        sid = request.form["student_id"]

        conn = sqlite3.connect("school.db")
        c = conn.cursor()
        c.execute("SELECT * FROM results WHERE student_id=?", (sid,))
        result = c.fetchone()
        conn.close()

        if result:
            subjects = json.loads(result[2])

    return render_template_string(home_html, result=result, subjects=subjects, checked=checked)


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        sid = request.form["student_id"]
        name = request.form["name"]
        subjects_input = request.form["subjects"]

        subjects = {}
        total = 0

        for item in subjects_input.split(","):
            sub, mark = item.split(":")
            subjects[sub.strip()] = int(mark.strip())
            total += int(mark.strip())

        avg = total / len(subjects)

        conn = sqlite3.connect("school.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO results VALUES (?,?,?,?,?)",
                      (sid, name, json.dumps(subjects), total, avg))
        except:
            c.execute("UPDATE results SET name=?, subjects=?, total=?, average=? WHERE student_id=?",
                      (name, json.dumps(subjects), total, avg, sid))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template_string(admin_html)

# -------- RUN --------
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
