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


# Helper para crear un producto de prueba rápidamente
def create_test_product(client, title="Test Product", price=100.00):
    payload = {
        "sellerId": 1,
        "title": title,
        "description": "Test Desc",
        "price": price,
    }
    resp = client.post("/products", json=payload)
    return resp.json()["data"]


# ==========================================
# TESTS POST /cart/{userId}/items
# ==========================================


def test_add_item_to_cart_success(client):
    product = create_test_product(client, "Teclado", 45.99)

    response = client.post("/cart/1/items", json={"productId": product["id"]})

    assert response.status_code == 201
    data = response.json()["data"]
    assert "id" in data
    assert data["productId"] == product["id"]
    assert data["title"] == "Teclado"
    assert data["unitPrice"] == 45.99
    assert "addedAt" in data


def test_add_item_to_cart_missing_product_id(client):
    response = client.post("/cart/1/items", json={})
    assert_rfc7807(response, 400)


def test_add_item_product_not_found_rfc7807(client):
    response = client.post("/cart/1/items", json={"productId": 9999})
    assert_rfc7807(response, 404)


def test_add_item_saves_snapshot_of_product_data(client):
    product = create_test_product(client, "Silla Gamer", 150.00)
    client.post("/cart/1/items", json={"productId": product["id"]})
    update_payload = {
        "title": "Silla Gamer V2",
        "description": "Mejorada",
        "price": 180.00,
    }
    client.put(f"/products/{product['id']}", json=update_payload)

    # Verifico que el carrito conserve los valores originales
    response = client.get("/cart/1")
    cart_items = response.json()["data"]["items"]
    cart_item = next(item for item in cart_items if item["productId"] == product["id"])

    assert cart_item["title"] == "Silla Gamer"
    assert cart_item["unitPrice"] == 150.00


# ==========================================
# TESTS GET /cart/{userId}
# ==========================================


def test_get_empty_cart(client):
    response = client.get("/cart/1")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["userId"] == 1
    assert data["items"] == []
    assert data["totalPrice"] == 0


def test_get_populated_cart_calculates_total_and_sorts(client):
    prod1 = create_test_product(client, "Mouse", 10.50)
    prod2 = create_test_product(client, "Monitor", 200.00)

    # Agregar en orden
    client.post("/cart/1/items", json={"productId": prod1["id"]})
    client.post("/cart/1/items", json={"productId": prod2["id"]})

    response = client.get("/cart/1")
    assert response.status_code == 200
    data = response.json()["data"]

    assert data["userId"] == 1
    assert len(data["items"]) == 2
    assert data["totalPrice"] == 210.50  # Suma exacta

    # Verificar orden: addedAt descendente (el último agregado aparece primero)
    assert data["items"][0]["productId"] == prod2["id"]
    assert data["items"][1]["productId"] == prod1["id"]


# ==========================================
# TESTS DELETE /cart/{userId}/items/{cartItemId}
# ==========================================


def test_delete_cart_item_success(client):
    prod = create_test_product(client)
    add_resp = client.post("/cart/1/items", json={"productId": prod["id"]})
    cart_item_id = add_resp.json()["data"]["id"]

    # Eliminar el ítem
    del_resp = client.delete(f"/cart/1/items/{cart_item_id}")
    assert del_resp.status_code == 204

    # Verificar que el carrito quedó vacío
    get_resp = client.get("/cart/1")
    assert get_resp.json()["data"]["items"] == []


def test_delete_cart_item_not_found_rfc7807(client):
    response = client.delete("/cart/1/items/9999")
    assert_rfc7807(response, 404)


def test_delete_cart_item_wrong_user_rfc7807(client):
    prod = create_test_product(client)
    # Usuario 1 agrega un ítem
    add_resp = client.post("/cart/1/items", json={"productId": prod["id"]})
    cart_item_id = add_resp.json()["data"]["id"]

    # Usuario 2 intenta borrar el ítem del usuario 1
    response = client.delete(f"/cart/2/items/{cart_item_id}")
    assert_rfc7807(response, 404)


# ==========================================
# TESTS DELETE /cart/{userId} (Wipe cart)
# ==========================================


def test_wipe_cart_success_and_idempotent(client):
    prod = create_test_product(client)
    client.post("/cart/1/items", json={"productId": prod["id"]})
    client.post("/cart/1/items", json={"productId": prod["id"]})

    # Primera eliminación (tiene ítems)
    del_resp1 = client.delete("/cart/1")
    assert del_resp1.status_code == 204

    # Verificar que está vacío
    get_resp = client.get("/cart/1")
    assert get_resp.json()["data"]["items"] == []

    # Segunda eliminación (ya está vacío, prueba de idempotencia)
    del_resp2 = client.delete("/cart/1")
    assert del_resp2.status_code == 204
