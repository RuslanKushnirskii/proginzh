import pytest
from fastapi.testclient import TestClient

from app.main import app, _reset_db


@pytest.fixture(autouse=True)
def clean_db():
    """Сброс in-memory БД перед каждым тестом."""
    _reset_db()
    yield
    _reset_db()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_product():
    """Данные для создания тестового товара."""
    return {
        "name": "Молоко 3.2%",
        "category": "dairy",
        "price": 89.90,
        "stock": 100,
        "expiry_date": "2026-04-01",
    }


@pytest.fixture
def sample_product_meat():
    return {
        "name": "Говядина охлаждённая",
        "category": "meat",
        "price": 650.00,
        "stock": 30,
    }
