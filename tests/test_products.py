"""Автоматизированные тесты для эндпоинтов товаров."""


class TestCreateProduct:
    def test_create_success(self, client, sample_product):
        resp = client.post("/products", json=sample_product)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == sample_product["name"]
        assert data["price"] == sample_product["price"]
        assert data["id"] == 1

    def test_create_invalid_price(self, client, sample_product):
        sample_product["price"] = -10
        resp = client.post("/products", json=sample_product)
        assert resp.status_code == 422

    def test_create_empty_name(self, client, sample_product):
        sample_product["name"] = ""
        resp = client.post("/products", json=sample_product)
        assert resp.status_code == 422

    def test_create_invalid_category(self, client, sample_product):
        sample_product["category"] = "unknown"
        resp = client.post("/products", json=sample_product)
        assert resp.status_code == 422


class TestListProducts:
    def test_list_empty(self, client):
        resp = client.get("/products")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_all(self, client, sample_product, sample_product_meat):
        client.post("/products", json=sample_product)
        client.post("/products", json=sample_product_meat)
        resp = client.get("/products")
        assert len(resp.json()) == 2

    def test_filter_by_category(self, client, sample_product, sample_product_meat):
        client.post("/products", json=sample_product)
        client.post("/products", json=sample_product_meat)
        resp = client.get("/products", params={"category": "dairy"})
        data = resp.json()
        assert len(data) == 1
        assert data[0]["category"] == "dairy"

    def test_filter_in_stock(self, client, sample_product):
        sample_product["stock"] = 0
        client.post("/products", json=sample_product)
        resp = client.get("/products", params={"in_stock": True})
        assert len(resp.json()) == 0


class TestGetProduct:
    def test_get_existing(self, client, sample_product):
        client.post("/products", json=sample_product)
        resp = client.get("/products/1")
        assert resp.status_code == 200
        assert resp.json()["name"] == sample_product["name"]

    def test_get_not_found(self, client):
        resp = client.get("/products/999")
        assert resp.status_code == 404


class TestUpdateProduct:
    def test_update_success(self, client, sample_product):
        client.post("/products", json=sample_product)
        sample_product["price"] = 99.90
        resp = client.patch("/products/1", json=sample_product)
        assert resp.status_code == 200
        assert resp.json()["price"] == 99.90

    def test_update_not_found(self, client, sample_product):
        resp = client.patch("/products/999", json=sample_product)
        assert resp.status_code == 404


class TestDeleteProduct:
    def test_delete_success(self, client, sample_product):
        client.post("/products", json=sample_product)
        resp = client.delete("/products/1")
        assert resp.status_code == 204
        resp = client.get("/products/1")
        assert resp.status_code == 404

    def test_delete_not_found(self, client):
        resp = client.delete("/products/999")
        assert resp.status_code == 404
