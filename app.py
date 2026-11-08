import click
import os
from pathlib import Path
from flask import Flask, render_template, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime, timezone

# Keep this app's SQLite file next to this source file.  Without an explicit
# instance path, running this script from a different working directory can
# make Flask open another project's `instance/database.db`.
PROJECT_DIR = Path(__file__).resolve().parent
app = Flask(__name__, instance_path=str(PROJECT_DIR / "instance"))
app.config["SECRET_KEY"] = "change-this-to-a-random-secret"


class Base(DeclarativeBase):
    pass


app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{(PROJECT_DIR / 'instance' / 'database.db').as_posix()}"
)
db = SQLAlchemy(model_class=Base)
db.init_app(app)
migrate = Migrate(app, db)


class Expanse_tracker(db.Model):
    def __repr__(self):
        return f"<Expanse {self.title}>"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(nullable=False)
    category: Mapped[str] = mapped_column(nullable=False)
    amount: Mapped[int] = mapped_column(nullable=False)
    date: Mapped[datetime] = mapped_column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )
    type: Mapped[str] = mapped_column(db.String(10), nullable=False, default="expanse")


# CLI command to add task from terminal
@app.cli.command("add-expanse")
@click.argument("title")
@click.argument("category")
@click.argument("amount", type=int)
@click.argument("type", default="expanse")
def add_expanse(title, category, amount, type):
    if type not in ("expanse", "income"):
        print("Error: you must enter 'expanse' or 'income' ")
        return

    entry = Expanse_tracker(title=title, category=category, amount=amount, type=type)
    db.session.add(entry)
    db.session.commit()
    print(f"Added: {title}| {category}| {amount}| {type}")


# Routes


@app.route("/")
def home():
    filter_type = request.args.get("type", "all")
    search_query = request.args.get("q", "").strip()

    # Get ALL entries for dashboard calculations
    all_entries = db.session.execute(db.select(Expanse_tracker)).scalars().all()

    total_income = sum(e.amount for e in all_entries if e.type == "income")

    total_expanse = sum(e.amount for e in all_entries if e.type == "expense")
    print("DEBUG - Total Expanse:", total_expanse)

    balance = total_income - total_expanse

    # Separate query for the visible transaction list
    query = db.select(Expanse_tracker)

    if filter_type == "expense":
        query = query.where(Expanse_tracker.type == "expense")

    elif filter_type == "income":
        query = query.where(Expanse_tracker.type == "income")

    if search_query:
        query = query.where(Expanse_tracker.title.ilike(f"%{search_query}%"))

    entries = db.session.execute(query).scalars().all()

    return render_template(
        "index.html",
        entries=entries,
        current_filter=filter_type,
        search_query=search_query,
        total_income=total_income,
        total_expanse=total_expanse,
        balance=balance,
    )


@app.route("/add", methods=["POST"])
def add_entry():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    amount = request.form.get("amount", "").strip()
    entry_type = request.form.get("type", "expense").strip()

    if not title or not category or not amount:
        flash("Please enter Details! Error")
        return redirect("/")

    try:
        amount = int(amount)

    except ValueError:
        flash("Must be a number! Error")
        return redirect("/")

    entry = Expanse_tracker(
        title=title, category=category, amount=amount, type=entry_type
    )

    db.session.add(entry)
    db.session.commit()
    flash("Entry Added! Success")
    return redirect("/")


@app.route("/delete/<int:entry_id>", methods=["POST"])
def delete_entry(entry_id):
    entry = db.get_or_404(Expanse_tracker, entry_id)
    db.session.delete(entry)
    db.session.commit()
    flash("Entry deleted! Successfully..")
    return redirect("/")


@app.route("/edit/<int:entry_id>", methods=["GET", "POST"])
def edit_entry(entry_id):
    entry = db.get_or_404(Expanse_tracker, entry_id)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        amount = request.form.get("amount", "").strip()
        entry_type = request.form.get("type", "expense").strip()

        if title and category and amount:
            entry.title = title
            entry.category = category
            entry.type = entry_type

            try:
                entry.amount = int(amount)

            except ValueError:
                flash("Amount must be in numbers! Error")
                return redirect(f"/edit/{entry_id}")
        db.session.commit()
        flash("Entry Updated! Success")
        return redirect("/")
    return render_template("edit.html", entry=entry)


if __name__ == "__main__":
    app.run(debug=True)
