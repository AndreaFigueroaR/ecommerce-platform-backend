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


# Helper to quickly create a test product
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


def test_should_successfully_add_item_to_cart(client):
    product = create_test_product(client, "Keyboard", 45.99)

    response = client.post("/cart/1/items", json={"productId": product["id"]})

    assert response.status_code == 201
    data = response.json()["data"]
    assert "id" in data
    assert data["productId"] == product["id"]
    assert data["title"] == "Keyboard"
    assert data["unitPrice"] == 45.99
    assert "addedAt" in data


def test_should_return_400_when_adding_item_with_missing_product_id(client):
    response = client.post("/cart/1/items", json={})
    assert_rfc7807(response, 400)


def test_should_return_404_when_adding_non_existent_product_to_cart(client):
    response = client.post("/cart/1/items", json={"productId": 9999})
    assert_rfc7807(response, 404)


def test_should_save_product_data_snapshot_when_adding_to_cart(client):
    product = create_test_product(client, "Gaming Chair", 150.00)
    client.post("/cart/1/items", json={"productId": product["id"]})
    update_payload = {
        "title": "Gaming Chair V2",
        "description": "Improved",
        "price": 180.00,
    }
    client.put(f"/products/{product['id']}", json=update_payload)

    # Verify that the cart preserves the original values
    response = client.get("/cart/1")
    cart_items = response.json()["data"]["items"]
    cart_item = next(item for item in cart_items if item["productId"] == product["id"])

    assert cart_item["title"] == "Gaming Chair"
    assert cart_item["unitPrice"] == 150.00


# ==========================================
# TESTS GET /cart/{userId}
# ==========================================


def test_should_return_empty_cart_for_new_user(client):
    response = client.get("/cart/1")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["userId"] == 1
    assert data["items"] == []
    assert data["totalPrice"] == 0


def test_should_calculate_total_price_and_sort_items_in_populated_cart(client):
    prod1 = create_test_product(client, "Mouse", 10.50)
    prod2 = create_test_product(client, "Monitor", 200.00)

    # Add in order
    client.post("/cart/1/items", json={"productId": prod1["id"]})
    client.post("/cart/1/items", json={"productId": prod2["id"]})

    response = client.get("/cart/1")
    assert response.status_code == 200
    data = response.json()["data"]

    assert data["userId"] == 1
    assert len(data["items"]) == 2
    assert data["totalPrice"] == 210.50  # Exact sum

    # Verify order: descending addedAt (last added appears first)
    assert data["items"][0]["productId"] == prod2["id"]
    assert data["items"][1]["productId"] == prod1["id"]


# ==========================================
# TESTS DELETE /cart/{userId}/items/{cartItemId}
# ==========================================


def test_should_successfully_delete_cart_item(client):
    prod = create_test_product(client)
    add_resp = client.post("/cart/1/items", json={"productId": prod["id"]})
    cart_item_id = add_resp.json()["data"]["id"]

    # Delete the item
    del_resp = client.delete(f"/cart/1/items/{cart_item_id}")
    assert del_resp.status_code == 204

    # Verify that the cart is now empty
    get_resp = client.get("/cart/1")
    assert get_resp.json()["data"]["items"] == []


def test_should_return_404_when_deleting_non_existent_cart_item(client):
    response = client.delete("/cart/1/items/9999")
    assert_rfc7807(response, 404)


def test_should_return_404_when_user_deletes_item_from_another_users_cart(client):
    prod = create_test_product(client)
    # User 1 adds an item
    add_resp = client.post("/cart/1/items", json={"productId": prod["id"]})
    cart_item_id = add_resp.json()["data"]["id"]

    # User 2 attempts to delete user 1's item
    response = client.delete(f"/cart/2/items/{cart_item_id}")
    assert_rfc7807(response, 404)


# ==========================================
# TESTS DELETE /cart/{userId} (Wipe cart)
# ==========================================


def test_should_successfully_wipe_cart_and_be_idempotent(client):
    prod = create_test_product(client)
    client.post("/cart/1/items", json={"productId": prod["id"]})
    client.post("/cart/1/items", json={"productId": prod["id"]})

    # First wipe (cart has items)
    del_resp1 = client.delete("/cart/1")
    assert del_resp1.status_code == 204

    # Verify it is empty
    get_resp = client.get("/cart/1")
    assert get_resp.json()["data"]["items"] == []

    # Second wipe (already empty, idempotent test)
    del_resp2 = client.delete("/cart/1")
    assert del_resp2.status_code == 204
