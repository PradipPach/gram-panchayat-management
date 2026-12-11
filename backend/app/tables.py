"""All MySQL tables.  Module numbers match the screen numbers (2..19)."""
from sqlalchemy import Table, Column, Integer, String, Date, DateTime, func
from .database import metadata

users = Table(
    "users", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(50), unique=True, nullable=False),
    Column("password_hash", String(100), nullable=False),
    Column("full_name", String(100), nullable=False),
    Column("role", String(30), nullable=False),
    mysql_charset="utf8mb4",
)

# fields: (column name, "s" = text / "i" = number) in the same order as the form on the screen
# owner : the field that holds the citizen's name (a Citizen sees only own records)
# status: default status of a new record
SPECS = {
    2:  dict(table="citizens", prefix="C", start=100, status="Active",
             fields=[("name", "s"), ("mobile", "s"), ("ward", "s")]),
    3:  dict(table="families", prefix="F", start=0, status="Active",
             fields=[("head", "s"), ("members", "i"), ("address", "s")]),
    4:  dict(table="birth_death", prefix="B", start=100, status="Pending", owner="name",
             fields=[("name", "s"), ("type", "s"), ("date", "s")]),
    5:  dict(table="certificates", prefix="CT", start=40, status="Pending", owner="citizen",
             fields=[("citizen", "s"), ("type", "s"), ("applied_on", "s")]),
    6:  dict(table="properties", prefix="P", start=200, status="Active",
             fields=[("owner", "s"), ("house_no", "s"), ("area_sqft", "i")]),
    7:  dict(table="tax_demands", prefix="T", start=0, status="Unpaid", owner="owner",
             fields=[("owner", "s"), ("amount", "i"), ("pending", "i")],
             hidden=[("fin_year", "s"), ("due_date", "d")]),
    8:  dict(table="water_bills", prefix="W", start=300, status="Unpaid", owner="name",
             fields=[("name", "s"), ("units", "i"), ("amount", "i")]),
    9:  dict(table="employees", prefix="E", start=0, status="Active",
             fields=[("name", "s"), ("post", "s"), ("mobile", "s")]),
    10: dict(table="attendance", prefix="A", start=0, status="Present",
             fields=[("name", "s"), ("date", "s"), ("in_time", "s")]),
    11: dict(table="complaints", prefix="CM", start=0, status="Open", owner="citizen",
             fields=[("citizen", "s"), ("issue", "s"), ("ward", "s")]),
    12: dict(table="scheme_applications", prefix="S", start=0, status="Pending", owner="citizen",
             fields=[("citizen", "s"), ("scheme", "s"), ("applied_on", "s")]),
    13: dict(table="development_projects", prefix="DP", start=0, status="Planned",
             fields=[("project", "s"), ("budget", "i"), ("location", "s")]),
    14: dict(table="income_expense", prefix="T", start=500, status="Recorded",
             fields=[("item", "s"), ("type", "s"), ("amount", "i")]),
    15: dict(table="gram_sabha", prefix="GS", start=0, status="Scheduled",
             fields=[("agenda", "s"), ("date", "s"), ("attendees", "i")]),
    16: dict(table="payments", prefix="TX", start=880, status="Paid", owner="payer",
             fields=[("payer", "s"), ("paid_for", "s"), ("amount", "i")]),
    17: dict(table="notifications", prefix="N", start=30, status="Scheduled",
             fields=[("message", "s"), ("send_to", "s"), ("date", "s")]),
    18: dict(table="documents", prefix="DOC", start=0, status="Pending", owner="owner",
             fields=[("document", "s"), ("type", "s"), ("owner", "s")]),
    19: dict(table="reports", prefix="R", start=0, status="Ready",
             fields=[("report", "s"), ("period", "s"), ("format", "s")]),
}

TABLES = {}
for mid, sp in SPECS.items():
    cols = [Column("id", Integer, primary_key=True, autoincrement=True),
            Column("code", String(20), index=True)]
    for key, kind in sp["fields"]:
        cols.append(Column(key, Integer if kind == "i" else String(255), nullable=False,
                           default=0 if kind == "i" else ""))
    for key, kind in sp.get("hidden", []):
        cols.append(Column(key, Date if kind == "d" else String(20)))
    cols += [Column("status", String(30), nullable=False),
             Column("created_by", Integer),
             Column("created_at", DateTime, server_default=func.now())]
    TABLES[mid] = Table(sp["table"], metadata, *cols, mysql_charset="utf8mb4")
