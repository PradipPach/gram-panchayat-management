"""One generic CRUD router for modules 2..19."""
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import select, insert, update, delete, or_
from datetime import date
from ..database import get_db
from ..tables import SPECS, TABLES
from ..deps import current_user, allow
from ..config import FIN_YEAR, DUE_MONTH_DAY

router = APIRouter(prefix="/api/modules", tags=["modules"])


def spec_of(mid: int):
    if mid not in SPECS:
        raise HTTPException(404, "Unknown module")
    return SPECS[mid], TABLES[mid]


def own_filter(user, spec, t):
    """A citizen sees only own records (own name or created by self)."""
    cond = [t.c.created_by == user.id]
    if spec.get("owner"):
        cond.append(t.c[spec["owner"]] == user.full_name)
    return or_(*cond)


@router.get("/{mid}")
def list_rows(mid: int, user=Depends(current_user), db=Depends(get_db)):
    allow(user, mid)
    spec, t = spec_of(mid)
    q = select(t).order_by(t.c.id.desc())
    if user.role == "Citizen":
        q = q.where(own_filter(user, spec, t))
    keys = [k for k, _ in spec["fields"]]
    rows = [{"id": r["id"], "code": r["code"], "status": r["status"], **{k: r[k] for k in keys}}
            for r in db.execute(q).mappings().all()]
    return {"fields": keys, "rows": rows}


@router.post("/{mid}")
def create_row(mid: int, body: dict = Body(...), user=Depends(current_user), db=Depends(get_db)):
    allow(user, mid, write=True)
    spec, t = spec_of(mid)
    vals = {}
    for key, kind in spec["fields"]:
        v = body.get(key, "")
        if kind == "i":
            v = str(v).strip()
            try:
                v = int(float(v)) if v else 0
            except ValueError:
                raise HTTPException(422, f"'{key}' must be a number")
        else:
            v = str(v).strip()[:255]
        vals[key] = v
    if user.role == "Citizen" and spec.get("owner"):
        vals[spec["owner"]] = user.full_name
    extra = {}
    if mid == 7:  # tax demand: pending = amount when not given
        if not vals["pending"]:
            vals["pending"] = vals["amount"]
        extra = {"fin_year": FIN_YEAR, "due_date": date(int(FIN_YEAR[:4]), *DUE_MONTH_DAY)}
    rid = db.execute(insert(t).values(**vals, **extra, code="", status=spec["status"],
                                      created_by=user.id)).inserted_primary_key[0]
    code = f"{spec['prefix']}-{spec['start'] + rid}"
    db.execute(update(t).where(t.c.id == rid).values(code=code))
    if mid == 16:  # a payment reduces the pending tax of that property (type the property code in "Paid for")
        tax = TABLES[7]
        row = db.execute(select(tax).where(tax.c.code == vals["paid_for"].upper())).mappings().first()
        if row:
            left = max(0, row["pending"] - vals["amount"])
            db.execute(update(tax).where(tax.c.id == row["id"])
                       .values(pending=left, status="Paid" if left == 0 else "Partial"))
    db.commit()
    return {"id": rid, "code": code}


@router.put("/{mid}/{rid}/status")
def change_status(mid: int, rid: int, body: dict = Body(...), user=Depends(current_user), db=Depends(get_db)):
    allow(user, mid, write=True)
    spec, t = spec_of(mid)
    status = str(body.get("status", "")).strip()[:30]
    if not status:
        raise HTTPException(422, "status is required")
    done = db.execute(update(t).where(t.c.id == rid).values(status=status)).rowcount
    if not done:
        raise HTTPException(404, "Record not found")
    db.commit()
    return {"id": rid, "status": status}


@router.delete("/{mid}/{rid}")
def delete_row(mid: int, rid: int, user=Depends(current_user), db=Depends(get_db)):
    allow(user, mid, write=True)
    spec, t = spec_of(mid)
    if not db.execute(delete(t).where(t.c.id == rid)).rowcount:
        raise HTTPException(404, "Record not found")
    db.commit()
    return {"deleted": rid}
