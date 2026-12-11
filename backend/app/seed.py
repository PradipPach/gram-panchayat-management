"""Sample data inserted the first time the server starts on an empty database."""
from datetime import date
from sqlalchemy import select, insert, func
from .tables import users, SPECS, TABLES
from .security import hash_password

USERS = {  # username: (password, role, full name)
    "sarpanch": ("sarpanch@123", "Sarpanch", "Sarpanch"),
    "upsarpanch": ("upsarpanch@123", "Upsarpanch", "Upsarpanch"),
    "gramsevak": ("gramsevak@123", "Gram Sevak", "Gram Sevak"),
    "member": ("member@123", "Member", "Ward Member"),
    "operator": ("operator@123", "Computer Operator", "Anil Kolhe"),
    "water": ("water@123", "Water Staff", "Raju Sonar"),
    "sanitation": ("sanitation@123", "Sanitation Staff", "Sanitation Staff"),
    "citizen": ("citizen@123", "Citizen", "Ramesh Patil"),
}

DATA = {  # (code, ...fields in table order..., status)
    2: [("C101", "Ramesh Patil", "98XXXXXX01", "1", "Active"), ("C102", "Sunita Patil", "98XXXXXX02", "1", "Active"),
        ("C103", "Ganesh Dhangar", "97XXXXXX03", "2", "Active")],
    3: [("F01", "Ramesh Patil", 4, "Ward 1, House 12", "Active"), ("F02", "Ganesh Dhangar", 3, "Ward 2, House 27", "Active")],
    4: [("B-101", "Baby of Sunita", "Birth", "03-12-2026", "Registered"), ("D-014", "Shankar Patil", "Death", "28-11-2026", "Pending")],
    5: [("CT-045", "Sunita Patil", "Residence", "05-12-2026", "Pending"), ("CT-044", "Ramesh Patil", "Birth", "01-12-2026", "Issued")],
    6: [("P201", "Ramesh Patil", "12", 850, "Active"), ("P202", "Ganesh Dhangar", "27", 600, "Active"),
        ("P203", "Shivaji Stores", "5", 400, "Active")],
    7: [("P201", "Ramesh Patil", 1785, 0, "Paid"), ("P202", "Ganesh Dhangar", 1260, 798, "Partial"),
        ("P203", "Shivaji Stores", 1880, 1880, "Unpaid")],
    8: [("W301", "Ramesh Patil", 18, 360, "Paid"), ("W302", "Ganesh Dhangar", 22, 440, "Unpaid")],
    9: [("E01", "Anil Kolhe", "Computer Operator", "97XXXXXX10", "Active"), ("E02", "Raju Sonar", "Water Staff", "97XXXXXX11", "Active")],
    10: [("E01", "Anil Kolhe", "09-12-2026", "10:05", "Present"), ("E02", "Raju Sonar", "09-12-2026", "-", "Absent")],
    11: [("CM-12", "Ganesh Dhangar", "No water supply", "2", "In progress"), ("CM-11", "Sunita Patil", "Street light off", "1", "Resolved"),
         ("CM-10", "Shivaji Stores", "Garbage not collected", "1", "Open")],
    12: [("S-21", "Sunita Patil", "PM Awas Yojana", "02-12-2026", "Pending"), ("S-20", "Ramesh Patil", "Pension scheme", "20-11-2026", "Approved")],
    13: [("DP-1", "Road repair", 450000, "Ward 2", "In progress"), ("DP-2", "Drain construction", 200000, "Ward 1", "Planned")],
    14: [("T-501", "House tax collection", "Income", 486500, "Recorded"), ("T-502", "Street light repair", "Expense", 12000, "Recorded")],
    15: [("GS-3", "Annual budget approval", "15-12-2026", 120, "Scheduled"), ("GS-2", "Water scheme", "26-01-2026", 210, "Done")],
    16: [("TX-881", "Ganesh Dhangar", "House tax", 798, "Paid"), ("TX-880", "Ramesh Patil", "Water bill", 360, "Paid")],
    17: [("N-31", "Tax due by 31 Dec", "All owners", "09-12-2026", "Sent"), ("N-32", "Water supply off 10 AM-2 PM", "Ward 2", "10-12-2026", "Scheduled")],
    18: [("DOC-1", "Ration card.pdf", "Citizen ID", "Ramesh Patil", "Verified"), ("DOC-2", "7-12 extract.pdf", "Property", "Ganesh Dhangar", "Pending")],
    19: [("R-1", "Tax defaulters list", "FY 2026-27", "Excel / PDF", "Ready"), ("R-2", "Ward-wise collection", "Nov 2026", "PDF", "Ready"),
         ("R-3", "Income vs expense", "FY 2026-27", "Excel", "Ready")],
}


def seed(db):
    if db.execute(select(func.count()).select_from(users)).scalar():
        return
    for username, (pw, role, name) in USERS.items():
        db.execute(insert(users).values(username=username, password_hash=hash_password(pw), full_name=name, role=role))
    for mid, rows in DATA.items():
        keys = [k for k, _ in SPECS[mid]["fields"]]
        for code, *vals, status in reversed(rows):  # newest first on screen
            extra = {"fin_year": "2026-27", "due_date": date(2026, 12, 31)} if mid == 7 else {}
            db.execute(insert(TABLES[mid]).values(code=code, status=status, **dict(zip(keys, vals)), **extra))
