from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .schemas import DashboardSummary, TransactionCreate, TransactionOut
from .services import (
    create_transaction,
    delete_transaction,
    export_transactions_csv,
    get_summary,
    list_transactions,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FinTrack API", version="1.0.0")
templates = Jinja2Templates(directory="app/templates")

MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


@app.get("/health")
def health_check():
    return {"status": "ok"}
@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/api/transactions", response_model=TransactionOut, status_code=201)
def add_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    return create_transaction(db, payload)


@app.get("/api/transactions", response_model=list[TransactionOut])
def get_all_transactions(
    month: str | None = Query(default=None, pattern=MONTH_PATTERN),
    db: Session = Depends(get_db),
):
    return list_transactions(db, month)


@app.delete("/api/transactions/{tx_id}", status_code=204)
def remove_transaction(tx_id: int, db: Session = Depends(get_db)):
    deleted = delete_transaction(db, tx_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Transação não encontrada.")


@app.get("/api/summary", response_model=DashboardSummary)
def dashboard_summary(
    month: str | None = Query(default=None, pattern=MONTH_PATTERN),
    db: Session = Depends(get_db),
):
    return get_summary(db, month)


@app.get("/api/export/csv")
def download_csv(
    month: str | None = Query(default=None, pattern=MONTH_PATTERN),
    db: Session = Depends(get_db),
):
    csv_content = export_transactions_csv(db, month)
    filename = f"fintrack_{month or 'completo'}.csv"
    return StreamingResponse(
        iter(["\ufeff" + csv_content]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
from fastapi.responses import HTMLResponse, Response, StreamingResponse