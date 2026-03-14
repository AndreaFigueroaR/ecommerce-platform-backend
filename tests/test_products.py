# TODO: crear tests que cubran todos los casos de uso pero que además verifiquen el cumplimiento del RFC 7807
def test_create_product_success(client):
    payload = {
        "sellerId": 1,
        "title": "Teclado Mecánico",
        "description": "Switches red",
        "price": 45.99
    }

    response = client.post("/products", json=payload)
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["title"] == "Teclado Mecánico"
    assert data["sellerId"] == 1
    assert "id" in data

def test_get_all_products_empty(client):
    response = client.get("/products")
    assert response.status_code == 200
    data = response.json()["data"]
    assert data == []
