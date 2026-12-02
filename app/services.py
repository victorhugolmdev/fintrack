import csv
import io
from sqlalchemy import extract
from sqlalchemy.orm import Session
from .models import Transaction
from .schemas import DashboardSummary, TransactionCreate


def _apply_month_filter(query, month: str | None):
    if month:
        year_str, month_str = month.split("-")
        query = query.filter(
            extract("year", Transaction.transaction_date) == int(year_str),
            extract("month", Transaction.transaction_date) == int(month_str),
        )
    return query


def create_transaction(db: Session, payload: TransactionCreate) -> Transaction:
    tx = Transaction(
        type=payload.type,
        amount=round(payload.amount, 2),
        category=payload.category,
        description=payload.description,
        transaction_date=payload.transaction_date,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def list_transactions(db: Session, month: str | None = None) -> list[Transaction]:
    query = db.query(Transaction)
    query = _apply_month_filter(query, month)
    return query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()


def delete_transaction(db: Session, tx_id: int) -> bool:
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True


def get_summary(db: Session, month: str | None = None) -> DashboardSummary:
    items = list_transactions(db, month)
    total_income = sum(t.amount for t in items if t.type == "income")
    total_expense = sum(t.amount for t in items if t.type == "expense")

    expenses_by_category: dict[str, float] = {}
    for t in items:
        if t.type == "expense":
            expenses_by_category[t.category] = round(
                expenses_by_category.get(t.category, 0.0) + t.amount, 2
            )

    return DashboardSummary(
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        balance=round(total_income - total_expense, 2),
        expenses_by_category=expenses_by_category,
        transaction_count=len(items),
    )


def export_transactions_csv(db: Session, month: str | None = None) -> str:
    items = list_transactions(db, month)
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["ID", "Data", "Tipo", "Categoria", "Descricao", "Valor"])

    for t in items:
        tipo_label = "Receita" if t.type == "income" else "Despesa"
        writer.writerow([
            t.id,
            t.transaction_date.isoformat(),
            tipo_label,
            t.category,
            t.description,
            f"{t.amount:.2f}",
        ])

    return output.getvalue()