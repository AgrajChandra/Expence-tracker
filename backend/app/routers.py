from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from .database import get_db
from . import models, schemas
from sqlalchemy import select, func
from datetime import datetime

router = APIRouter(prefix="/api")


# Categories
@router.get("/categories", response_model=list[schemas.CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    items = db.execute(select(models.Category).order_by(models.Category.name.asc())).scalars().all()
    return items


@router.post("/categories", response_model=schemas.CategoryRead, status_code=201)
def create_category(payload: schemas.CategoryCreate, db: Session = Depends(get_db)):
    exists = db.execute(select(models.Category).where(models.Category.name == payload.name)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=409, detail="Category already exists")
    item = models.Category(name=payload.name)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/categories/{category_id}", response_model=schemas.CategoryRead)
def update_category(category_id: int, payload: schemas.CategoryUpdate, db: Session = Depends(get_db)):
    item = db.get(models.Category, category_id)
    if not item:
        raise HTTPException(status_code=404, detail="Category not found")
    if payload.name is not None:
        # Ensure uniqueness
        dup = db.execute(
            select(models.Category).where(models.Category.name == payload.name, models.Category.id != category_id)
        ).scalar_one_or_none()
        if dup:
            raise HTTPException(status_code=409, detail="Category already exists")
        item.name = payload.name
    db.commit()
    db.refresh(item)
    return item


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Category, category_id)
    if not item:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(item)
    db.commit()
    return None


# Expenses
@router.get("/expenses", response_model=list[schemas.ExpenseRead])
def list_expenses(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = Query(None),
    category_id: Optional[int] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
):
    stmt = select(models.Expense)
    if type:
        stmt = stmt.where(models.Expense.type == type)
    if category_id is not None:
        stmt = stmt.where(models.Expense.category_id == category_id)
    if from_date:
        try:
            frm = datetime.fromisoformat(from_date)
            stmt = stmt.where(models.Expense.occurred_at >= frm)
        except Exception:
            pass
    if to_date:
        try:
            to = datetime.fromisoformat(to_date)
            stmt = stmt.where(models.Expense.occurred_at <= to)
        except Exception:
            pass
    stmt = stmt.order_by(models.Expense.occurred_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = db.execute(stmt).scalars().all()
    return items


@router.post("/expenses", response_model=schemas.ExpenseRead, status_code=201)
def create_expense(payload: schemas.ExpenseCreate, db: Session = Depends(get_db)):
    if payload.category_id is not None:
        cat = db.get(models.Category, payload.category_id)
        if not cat:
            raise HTTPException(status_code=400, detail="Invalid category_id")
    item = models.Expense(
        amount=payload.amount,
        type=payload.type,
        occurred_at=payload.occurred_at,
        note=payload.note,
        category_id=payload.category_id,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/expenses/{expense_id}", response_model=schemas.ExpenseRead)
def update_expense(expense_id: int, payload: schemas.ExpenseUpdate, db: Session = Depends(get_db)):
    item = db.get(models.Expense, expense_id)
    if not item:
        raise HTTPException(status_code=404, detail="Expense not found")
    if payload.amount is not None:
        item.amount = payload.amount
    if payload.type is not None:
        item.type = payload.type
    if payload.occurred_at is not None:
        item.occurred_at = payload.occurred_at
    if payload.note is not None:
        item.note = payload.note
    if payload.category_id is not None:
        if payload.category_id:
            cat = db.get(models.Category, payload.category_id)
            if not cat:
                raise HTTPException(status_code=400, detail="Invalid category_id")
        item.category_id = payload.category_id
    db.commit()
    db.refresh(item)
    return item


@router.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Expense, expense_id)
    if not item:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(item)
    db.commit()
    return None


@router.get("/expenses/summary")
def expenses_summary(db: Session = Depends(get_db)):
    total_income = db.execute(
        select(func.coalesce(func.sum(models.Expense.amount), 0.0)).where(models.Expense.type == "INCOME")
    ).scalar_one()
    total_expense = db.execute(
        select(func.coalesce(func.sum(models.Expense.amount), 0.0)).where(models.Expense.type == "EXPENSE")
    ).scalar_one()
    return {"income": total_income, "expense": total_expense}


