import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite:///./test_fintrack.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_and_summary_flow():
    r1 = client.post(
        "/api/transactions",
        json={
            "type": "income",
            "amount": 5000.00,
            "category": "Salário",
            "description": "Pagamento mensal",
            "transaction_date": "2026-12-01",
        },
    )
    assert r1.status_code == 201

    r2 = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "amount": 350.50,
            "category": "Alimentação",
            "description": "Supermercado",
            "transaction_date": "2026-12-02",
        },
    )
    assert r2.status_code == 201

    summary = client.get("/api/summary?month=2026-12")
    assert summary.status_code == 200
    data = summary.json()
    assert data["total_income"] == 5000.00
    assert data["total_expense"] == 350.50
    assert data["balance"] == 4649.50
    assert data["expenses_by_category"] == {"Alimentação": 350.50}


def test_reject_invalid_amount():
    res = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "amount": -50,
            "category": "Lazer",
            "description": "Cinema",
            "transaction_date": "2026-12-02",
        },
    )
    assert res.status_code == 422


def test_export_csv_and_delete():
    created = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "amount": 120.0,
            "category": "Transporte",
            "description": "Combustível",
            "transaction_date": "2026-12-02",
        },
    ).json()

    csv_res = client.get("/api/export/csv?month=2026-12")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Combustível" in csv_res.text

    del_res = client.delete(f"/api/transactions/{created['id']}")
    assert del_res.status_code == 204