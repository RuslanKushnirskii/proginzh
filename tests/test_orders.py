"""Автоматизированные тесты для эндпоинтов заказов."""


class TestCreateOrder:
    def _create_product(self, client):
        return client.post("/products", json={
            "name": "Хлеб белый",
            "category": "bakery",
            "price": 45.00,
            "stock": 50,
        }).json()

    def test_create_success(self, client):
        product = self._create_product(client)
        resp = client.post("/orders", json={
            "customer_name": "Иванов И.И.",
            "items": [{"product_id": product["id"], "quantity": 3}],
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["total"] == 135.00
        assert data["status"] == "created"

    def test_create_decreases_stock(self, client):
        product = self._create_product(client)
        client.post("/orders", json={
            "customer_name": "Петров П.П.",
            "items": [{"product_id": product["id"], "quantity": 10}],
        })
        resp = client.get(f"/products/{product['id']}")
        assert resp.json()["stock"] == 40

    def test_create_insufficient_stock(self, client):
        product = self._create_product(client)
        resp = client.post("/orders", json={
            "customer_name": "Сидоров С.С.",
            "items": [{"product_id": product["id"], "quantity": 999}],
        })
        assert resp.status_code == 400

    def test_create_product_not_found(self, client):
        resp = client.post("/orders", json={
            "customer_name": "Тест",
            "items": [{"product_id": 999, "quantity": 1}],
        })
        assert resp.status_code == 404

    def test_create_empty_items(self, client):
        resp = client.post("/orders", json={
            "customer_name": "Тест",
            "items": [],
        })
        assert resp.status_code == 422


class TestListOrders:
    def test_list_empty(self, client):
        resp = client.get("/orders")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_filter_by_status(self, client):
        product = client.post("/products", json={
            "name": "Сок апельсиновый",
            "category": "beverages",
            "price": 120.00,
            "stock": 20,
        }).json()
        client.post("/orders", json={
            "customer_name": "Клиент А",
            "items": [{"product_id": product["id"], "quantity": 1}],
        })
        resp = client.get("/orders", params={"status": "confirmed"})
        assert len(resp.json()) == 0
        resp = client.get("/orders", params={"status": "created"})
        assert len(resp.json()) == 1


class TestUpdateOrderStatus:
    def test_update_status(self, client):
        product = client.post("/products", json={
            "name": "Пельмени",
            "category": "frozen",
            "price": 230.00,
            "stock": 15,
        }).json()
        order = client.post("/orders", json={
            "customer_name": "Клиент Б",
            "items": [{"product_id": product["id"], "quantity": 2}],
        }).json()
        resp = client.patch(
            f"/orders/{order['id']}/status",
            params={"status": "confirmed"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "confirmed"

    def test_update_not_found(self, client):
        resp = client.patch(
            "/orders/999/status",
            params={"status": "confirmed"},
        )
        assert resp.status_code == 404


class TestHealth:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"
