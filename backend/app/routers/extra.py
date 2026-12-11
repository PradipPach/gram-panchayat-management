"""Dashboard, tax demand generation, penalty, receipt PDF and reports."""
from datetime import date
from io import BytesIO
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select, insert, func
from ..database import get_db
from ..tables import TABLES
from ..deps import current_user, allow
from ..access import ROLE_MODULES
from ..config import FIN_YEAR, RATE_PER_SQFT, PENALTY_PER_MONTH

router = APIRouter(prefix="/api", tags=["tax, receipts, reports"])
TAX, PAY, PROP, INEX = TABLES[7], TABLES[16], TABLES[6], TABLES[14]


@router.get("/dashboard")
def dashboard(user=Depends(current_user), db=Depends(get_db)):
    allow(user, 1)
    count = lambda t: db.execute(select(func.count()).select_from(t)).scalar() or 0
    return {
        "citizens": count(TABLES[2]),
        "properties": count(PROP),
        "collected": int(db.execute(select(func.coalesce(func.sum(PAY.c.amount), 0))).scalar()),
        "pending": int(db.execute(select(func.coalesce(func.sum(TAX.c.pending), 0))).scalar()),
    }


@router.post("/tax/generate-demands")
def generate_demands(year: str = FIN_YEAR, user=Depends(current_user), db=Depends(get_db)):
    """amount = area_sqft x rate. Creates a demand for every property that has none for the year."""
    allow(user, 7, write=True)
    made = 0
    for p in db.execute(select(PROP)).mappings().all():
        if db.execute(select(TAX.c.id).where(TAX.c.code == p["code"], TAX.c.fin_year == year)).first():
            continue
        amount = round(p["area_sqft"] * RATE_PER_SQFT)
        db.execute(insert(TAX).values(code=p["code"], owner=p["owner"], amount=amount, pending=amount,
                                      status="Unpaid", fin_year=year, due_date=date(int(year[:4]), 12, 31),
                                      created_by=user.id))
        made += 1
    db.commit()
    return {"created": made, "year": year}


@router.get("/tax/{code}/due")
def tax_due(code: str, user=Depends(current_user), db=Depends(get_db)):
    """pending + penalty (2% of pending for every month after the due date)."""
    allow(user, 7)
    row = db.execute(select(TAX).where(TAX.c.code == code.upper())).mappings().first()
    if not row:
        raise HTTPException(404, "Tax record not found")
    if user.role == "Citizen" and row["owner"] != user.full_name:
        raise HTTPException(403, "Not your record")
    late = max(0, (date.today() - row["due_date"]).days // 30 + 1) if row["due_date"] and date.today() > row["due_date"] else 0
    penalty = round(row["pending"] * PENALTY_PER_MONTH * late)
    return {"code": row["code"], "owner": row["owner"], "amount": row["amount"], "pending": row["pending"],
            "months_late": late, "penalty": penalty, "total_due": row["pending"] + penalty}


@router.get("/payments/{code}/receipt")
def receipt_pdf(code: str, user=Depends(current_user), db=Depends(get_db)):
    allow(user, 16)
    from reportlab.lib.pagesizes import A5
    from reportlab.pdfgen import canvas
    row = db.execute(select(PAY).where(PAY.c.code == code)).mappings().first()
    if not row:
        raise HTTPException(404, "Payment not found")
    if user.role == "Citizen" and row["payer"] != user.full_name and row["created_by"] != user.id:
        raise HTTPException(403, "Not your payment")
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A5)
    w, h = A5
    c.setFont("Helvetica-Bold", 15); c.drawCentredString(w / 2, h - 50, "Gram Panchayat Sunoda")
    c.setFont("Helvetica", 10); c.drawCentredString(w / 2, h - 66, "Tal. Raver, Dist. Jalgaon  |  PAYMENT RECEIPT")
    c.line(30, h - 76, w - 30, h - 76)
    lines = [("Receipt No", f"GP/{FIN_YEAR}/{row['id']:04d}"), ("Transaction", row["code"]),
             ("Date", str(row["created_at"])[:10]), ("Received from", row["payer"]),
             ("Paid for", row["paid_for"]), ("Amount (Rs)", str(row["amount"])), ("Status", row["status"])]
    y = h - 110
    for k, v in lines:
        c.setFont("Helvetica-Bold", 11); c.drawString(40, y, k + ":")
        c.setFont("Helvetica", 11); c.drawString(150, y, v); y -= 24
    c.setFont("Helvetica-Oblique", 9); c.drawCentredString(w / 2, 40, "This is a computer generated receipt.")
    c.save()
    return Response(buf.getvalue(), media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="{code}.pdf"'})


@router.get("/reports/defaulters")
def defaulters(user=Depends(current_user), db=Depends(get_db)):
    allow(user, 19)
    rows = db.execute(select(TAX).where(TAX.c.pending > 0).order_by(TAX.c.pending.desc())).mappings().all()
    return [{"property": r["code"], "owner": r["owner"], "pending": r["pending"], "status": r["status"]} for r in rows]


@router.get("/reports/income-expense")
def income_expense(user=Depends(current_user), db=Depends(get_db)):
    allow(user, 19)
    tot = lambda kind: int(db.execute(select(func.coalesce(func.sum(INEX.c.amount), 0)).where(INEX.c.type == kind)).scalar())
    inc, exp = tot("Income"), tot("Expense")
    return {"income": inc, "expense": exp, "balance": inc - exp}


@router.get("/roles/matrix")
def role_matrix(user=Depends(current_user)):
    allow(user, 20)
    return ROLE_MODULES
