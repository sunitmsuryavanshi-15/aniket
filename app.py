from flask import Flask, render_template, request, redirect, session, url_for, flash
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "blood_secret"
app.permanent_session_lifetime = timedelta(days=7)

# ---------------- ADMIN CREDENTIALS ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "1234"

# ---------------- DATA STORAGE ----------------
users = []     
donors = []    
orders = []    # [order_id, patient, mobile, blood, units, city, hospital, status]

register_numbers = []

# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("home.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u[0] == username:
                flash("❌ Username already exists")
                return redirect(url_for("register"))

        users.append((username, password))
        flash("✅ Registration successful. Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- ORDER ----------------
@app.route("/order", methods=["GET", "POST"])
def order():
    if request.method == "POST":
        order_id = len(orders) + 1
        patient = request.form["patient"]
        mobile = request.form["mobile"]          # ✅ ADDED
        blood = request.form["blood"]
        units = request.form["units"]
        city = request.form["city"]
        hospital = request.form["hospital"]

        orders.append([
            order_id,
            patient,
            mobile,                               # ✅ ADDED
            blood,
            units,
            city,
            hospital,
            "Pending"
        ])

        flash("Your request is sent successfully")
        return redirect(url_for("order"))

    return render_template("order.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USER and password == ADMIN_PASS:
            session.clear()
            session.permanent = True
            session["admin"] = True
            return redirect(url_for("admin"))

        for u in users:
            if u[0] == username and u[1] == password:
                session.clear()
                session.permanent = True
                session["user"] = username
                return redirect(url_for("dashboard"))

        flash("❌ Invalid username or password")

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")

# ---------------- DONOR ----------------
@app.route("/donor", methods=["GET","POST"])
def donor():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        reg_no = request.form["reg_no"]

        if reg_no not in register_numbers:
            flash("❌ Invalid Register Number")
            return redirect(url_for("donor"))

        for d in donors:
            if d[1] == reg_no:
                flash("⚠ Register Number already used")
                return redirect(url_for("donor"))

        donor_id = len(donors) + 1

        donors.append((
            donor_id,
            reg_no,
            request.form["name"],
            request.form["blood"],
            request.form["city"],
            request.form["location"]
        ))

        session["donor_reg_no"] = reg_no
        flash("✅ Donor registered successfully")
        return redirect(url_for("donor"))

    return render_template("donor.html")

# ---------------- CERTIFICATE ----------------
@app.route("/certificate/<reg_no>")
def certificate(reg_no):
    for d in donors:
        if d[1] == reg_no:
            today = datetime.now().strftime("%d-%m-%Y")
            return render_template("certificate.html", name=d[2], today=today)

    return "Certificate Not Found"

# ---------------- ADMIN PANEL ----------------
@app.route("/admin", methods=["GET","POST"])
def admin():
    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        reg_no = request.form["reg_no"]
        if reg_no in register_numbers:
            flash("⚠ Register number already exists")
        else:
            register_numbers.append(reg_no)
            flash("✅ Register number added")

    return render_template(
        "admin.html",
        donors=donors,
        orders=orders,
        register_numbers=register_numbers
    )

# ---------------- UPDATE ORDER STATUS ----------------
@app.route("/update_order_status", methods=["POST"])
def update_order_status():
    order_id = int(request.form["order_id"])
    status = request.form["status"]

    for i, o in enumerate(orders):
        if o[0] == order_id:

            if status == "Approved":
                msg = "✅ Blood is AVAILABLE. Hospital will contact you."
            else:
                msg = "❌ Blood is NOT available right now."

            # old order (no message yet)
            if len(o) == 8:
                orders[i] = [
                    o[0], o[1], o[2], o[3],
                    o[4], o[5], o[6],
                    status, msg
                ]
            else:
                orders[i][7] = status
                orders[i][8] = msg

            break

    return redirect(url_for("admin"))

# ---------------- DELETE ORDER (ADD HERE) ----------------
@app.route("/delete_order/<int:order_id>")
def delete_order(order_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    global orders
    orders = [o for o in orders if o[0] != order_id]

    return redirect(url_for("admin"))

# ---------------- DELETE REGISTER NUMBER ----------------
@app.route("/delete_reg/<reg_no>")
def delete_reg(reg_no):
    if "admin" not in session:
        return redirect(url_for("login"))

    if reg_no in register_numbers:
        register_numbers.remove(reg_no)

    return redirect(url_for("admin"))

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
