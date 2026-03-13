# Система управления продажами пищевых продуктов

> Практическая часть задания по дисциплине «Программная инженерия».  
> Тема: интеграция автоматизированного и ручного тестирования.

## Стек

- **Python 3.11+**, **FastAPI** — REST API
- **pytest** + **pytest-cov** — автотесты и покрытие
- **Allure** — отчёты по тестам
- **ruff** — линтер
- **GitHub Actions** — CI-пайплайн

## Быстрый старт

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервера
uvicorn app.main:app --reload

# Swagger UI
open http://localhost:8000/docs
```

## Запуск тестов

```bash
# Все тесты с покрытием
pytest tests/ --cov=app --cov-report=term-missing

# Генерация Allure-отчёта
pytest tests/ --alluredir=allure-results
allure serve allure-results
```

## Структура проекта

```
├── app/
│   └── main.py                 # FastAPI приложение (товары, заказы)
├── tests/
│   ├── conftest.py             # Фикстуры pytest
│   ├── test_products.py        # Тесты: CRUD товаров
│   └── test_orders.py          # Тесты: заказы, остатки, статусы
├── docs/
│   ├── manual-test-cases.md    # Тест-кейсы для ручного тестирования
│   └── bug-report-template.md  # Шаблон баг-репорта
├── .github/workflows/
│   └── ci.yml                  # GitHub Actions CI
├── requirements.txt
├── pyproject.toml              # Конфиг pytest + ruff
└── .gitignore
```

## CI/CD

При каждом `push` или `pull request` в ветки `main`/`develop` GitHub Actions автоматически:

1. Устанавливает зависимости
2. Запускает линтер (`ruff`)
3. Запускает тесты (`pytest`) на Python 3.11 и 3.12
4. Генерирует отчёт о покрытии
5. Сохраняет Allure-результаты как артефакт

## API Endpoints

| Метод   | URL                          | Описание                    |
|---------|------------------------------|-----------------------------|
| POST    | `/products`                  | Создать товар               |
| GET     | `/products`                  | Список товаров (фильтры)    |
| GET     | `/products/{id}`             | Получить товар              |
| PATCH   | `/products/{id}`             | Обновить товар              |
| DELETE  | `/products/{id}`             | Удалить товар               |
| POST    | `/orders`                    | Создать заказ               |
| GET     | `/orders`                    | Список заказов (фильтр)     |
| GET     | `/orders/{id}`               | Получить заказ              |
| PATCH   | `/orders/{id}/status`        | Сменить статус заказа       |
| GET     | `/health`                    | Health check                |

## Ручное тестирование

Тест-кейсы находятся в `docs/manual-test-cases.md`.  
Шаблон баг-репорта — `docs/bug-report-template.md`.
