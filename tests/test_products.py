def assert_rfc7807(response, expected_status):
    assert response.status_code == expected_status
    assert response.headers["content-type"] == "application/problem+json"

    error_data = response.json()
    assert "type" in error_data
    assert error_data["type"] == "about:blank"
    assert "title" in error_data
    assert "status" in error_data
    assert "detail" in error_data
    assert "instance" in error_data
    assert error_data["status"] == expected_status


def test_create_product_success(client):
    payload = {
        "sellerId": 1,
        "title": "Teclado Mecánico",
        "description": "Switches red",
        "price": 45.99,
    }
    response = client.post("/products", json=payload)

    assert response.status_code == 201
    data = response.json()["data"]
    assert "id" in data
    assert data["sellerId"] == payload["sellerId"]
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["price"] == payload["price"]
    assert "createdAt" in data
    assert "updatedAt" in data


def test_create_product_bad_request_rfc7807(client):
    payload = {"sellerId": 1, "description": "Switches red", "price": -5.00}
    response = client.post("/products", json=payload)

    assert_rfc7807(response, 400)


def test_create_product_validation_error_returns_400_not_422(client):
    invalid_payload = {
        "sellerId": 1,
        "description": "Descripción sin título",
        "price": 0.001,
    }

    response = client.post("/products", json=invalid_payload)

    assert (
        response.status_code != 422
    ), "El servidor devolvió 422. El exception_handler no está funcionando."

    assert response.status_code == 400

    assert response.headers["content-type"] == "application/problem+json"

    error_data = response.json()
    assert error_data["type"] == "about:blank"
    assert error_data["title"] == "Bad Request"
    assert error_data["status"] == 400
    assert "detail" in error_data
    assert error_data["instance"] == "/products"


def test_get_all_products_empty(client):
    response = client.get("/products")

    assert response.status_code == 200
    assert response.json()["data"] == []


def test_get_all_products_populated(client):
    client.post(
        "/products",
        json={"sellerId": 1, "title": "Prod 1", "description": "Desc", "price": 10},
    )
    client.post(
        "/products",
        json={"sellerId": 1, "title": "Prod 2", "description": "Desc", "price": 20},
    )

    response = client.get("/products")

    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 2


def test_get_product_by_id_success(client):
    create_resp = client.post(
        "/products",
        json={
            "sellerId": 1,
            "title": "Mouse",
            "description": "Wireless",
            "price": 25.50,
        },
    )
    product_id = create_resp.json()["data"]["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["id"] == product_id
    assert data["title"] == "Mouse"


def test_get_product_by_id_not_found_rfc7807(client):
    response = client.get("/products/9999")
    assert_rfc7807(response, 404)


def test_update_product_success(client):
    create_resp = client.post(
        "/products",
        json={
            "sellerId": 1,
            "title": "Monitor",
            "description": "1080p",
            "price": 100.00,
        },
    )
    product_id = create_resp.json()["data"]["id"]

    update_payload = {"title": "Monitor 4K", "description": "2160p", "price": 300.00}
    response = client.put(f"/products/{product_id}", json=update_payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["title"] == update_payload["title"]
    assert data["price"] == update_payload["price"]
    assert data["id"] == product_id


def test_update_product_not_found_rfc7807(client):
    update_payload = {"title": "A", "description": "B", "price": 10}
    response = client.put("/products/9999", json=update_payload)
    assert_rfc7807(response, 404)


def test_update_product_bad_request_rfc7807(client):
    create_resp = client.post(
        "/products",
        json={"sellerId": 1, "title": "Cable", "description": "USB", "price": 5.00},
    )
    product_id = create_resp.json()["data"]["id"]

    response = client.put(
        f"/products/{product_id}", json={"title": "Cable USB-C", "price": 6.00}
    )
    assert_rfc7807(response, 400)


def test_delete_product_success(client):
    create_resp = client.post(
        "/products",
        json={"sellerId": 1, "title": "Webcam", "description": "720p", "price": 30.00},
    )
    product_id = create_resp.json()["data"]["id"]

    delete_resp = client.delete(f"/products/{product_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/products/{product_id}")
    assert_rfc7807(get_resp, 404)


def test_delete_product_not_found_rfc7807(client):
    response = client.delete("/products/9999")
    assert_rfc7807(response, 404)


def test_delete_product_cascades_to_cart_items(client):
    # Crear producto original
    create_resp = client.post(
        "/products",
        json={
            "sellerId": 1,
            "title": "Cascading Product",
            "description": "Desc",
            "price": 10.00,
        },
    )
    product_id = create_resp.json()["data"]["id"]

    # Agregarlo al carrito
    client.post("/cart/1/items", json={"productId": product_id})
    client.post("/cart/2/items", json={"productId": product_id})

    # Verificar que los carritos tienen el ítem
    assert len(client.get("/cart/1").json()["data"]["items"]) == 1
    assert len(client.get("/cart/2").json()["data"]["items"]) == 1

    # Eliminar el producto
    del_resp = client.delete(f"/products/{product_id}")
    assert del_resp.status_code == 204

    # Verificar que se eliminaron en cascada de los carritos
    assert len(client.get("/cart/1").json()["data"]["items"]) == 0
    assert len(client.get("/cart/2").json()["data"]["items"]) == 0
