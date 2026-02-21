from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# ---------- Database Setup ----------
def init_db():
    conn = sqlite3.connect("loan.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        income REAL,
        credit_score INTEGER,
        existing_loan REAL,
        requested_loan REAL,
        status TEXT,
        risk_level TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------- Home Route ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- Loan Application Route ----------
@app.route("/apply", methods=["GET", "POST"])
def apply():
    if request.method == "POST":
        name = request.form["name"]
        income = float(request.form["income"])
        credit_score = int(request.form["credit_score"])
        existing_loan = float(request.form["existing_loan"])
        requested_loan = float(request.form["requested_loan"])

        # -------- Eligibility Conditions --------
        income_condition = income >= 25000
        credit_condition = credit_score >= 650
        debt_condition = existing_loan <= (income * 0.5)
        loan_limit_condition = requested_loan <= (income * 10)

        if income_condition and credit_condition and debt_condition and loan_limit_condition:
            status = "Eligible"
        else:
            status = "Not Eligible"

        # -------- Risk Level Logic --------
        if credit_score >= 750 and income >= 50000:
            risk_level = "Low"
        elif credit_score >= 650:
            risk_level = "Medium"
        else:
            risk_level = "High"

        # -------- Save to Database --------
        conn = sqlite3.connect("loan.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO applications 
            (name, income, credit_score, existing_loan, requested_loan, status, risk_level)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, income, credit_score, existing_loan, requested_loan, status, risk_level))

        conn.commit()
        conn.close()

        return render_template(
            "result.html",
            name=name,
            status=status,
            risk_level=risk_level
        )

    return render_template("apply_loan.html")


# ---------- View All Applications ----------
@app.route("/applications")
def applications():
    conn = sqlite3.connect("loan.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM applications")
    data = cursor.fetchall()

    conn.close()

    return render_template("view_applications.html", applications=data)


# ---------- Run App ----------
if __name__ == "__main__":
    app.run(debug=True)