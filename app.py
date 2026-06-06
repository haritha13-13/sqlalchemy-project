from flask import Flask, render_template, redirect, url_for, request, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "expense_secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Haritha%40123@localhost/users"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)



class User(db.Model):
    __tablename__ = "user"

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)

    expenses = db.relationship("Expense", backref="user", lazy=True)



class Expense(db.Model):
    __tablename__ = "expenses"

    expense_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    income = db.Column(db.Float, nullable=False)
    expense = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), nullable=False)


@app.route("/")
def home():
    return redirect(url_for("register"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Password and confirm password are mismatch"

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered"

        new_user = User(
            name=name,
            email=email,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration Successful!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.user_id
            session["user_name"] = user.name
            return redirect(url_for("dashboard"))
        else:
            return "Invalid email or password"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()

    return render_template(
        "dashboard.html",
        username=session["user_name"],
        expenses=expenses
    )


@app.route("/add_expense", methods=["POST"])
def add_expense():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    description = request.form["description"]
    amount = float(request.form["amount"])
    date = request.form["date"]
    income = float(request.form["income"])
    expense = float(request.form["expense"])

    if income > expense:
        status = "profit"
    elif income < expense:
        status = "loss"
    else:
        status = "Neutral"

    new_expense = Expense(
        user_id=user_id,
        description=description,
        amount=amount,
        date=date,
        income=income,
        expense=expense,
        status=status
    )

    db.session.add(new_expense)
    db.session.commit()

    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()