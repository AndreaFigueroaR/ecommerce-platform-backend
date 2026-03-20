def test_should_successfully_complete_user_shopping_journey(client):
    """
    E2E Test: Simulates a complete user journey.
    1. Create products (as a seller).
    2. List all products.
    3. Add one product to the cart.
    4. Add a second product to the cart.
    5. Verify the cart total and item count.
    6. Remove one item from the cart.
    7. Verify the remaining item and updated total.
    8. Wipe the cart.
    9. Verify the cart is empty.
    """
    user_id = 42

    # 1. Create products
    client.post(
        "/products",
        json={
            "sellerId": 1,
            "title": "Laptop",
            "description": "Powerful",
            "price": 1200.00,
        },
    )
    client.post(
        "/products",
        json={
            "sellerId": 1,
            "title": "Mouse",
            "description": "Wireless",
            "price": 25.50,
        },
    )

    # 2. List all products to find IDs
    list_resp = client.get("/products")
    products = list_resp.json()["data"]
    assert len(products) >= 2

    laptop = next(p for p in products if p["title"] == "Laptop")
    mouse = next(p for p in products if p["title"] == "Mouse")

    # 3. Add Laptop to cart
    add_laptop_resp = client.post(
        f"/cart/{user_id}/items", json={"productId": laptop["id"]}
    )
    assert add_laptop_resp.status_code == 201

    # 4. Add Mouse to cart
    add_mouse_resp = client.post(
        f"/cart/{user_id}/items", json={"productId": mouse["id"]}
    )
    assert add_mouse_resp.status_code == 201
    mouse_cart_item_id = add_mouse_resp.json()["data"]["id"]

    # 5. Verify cart total and item count
    cart_resp = client.get(f"/cart/{user_id}")
    cart_data = cart_resp.json()["data"]
    assert len(cart_data["items"]) == 2
    assert cart_data["totalPrice"] == 1225.50

    # 6. Remove Mouse from cart
    del_resp = client.delete(f"/cart/{user_id}/items/{mouse_cart_item_id}")
    assert del_resp.status_code == 204

    # 7. Verify remaining item and updated total
    cart_resp_updated = client.get(f"/cart/{user_id}")
    cart_data_updated = cart_resp_updated.json()["data"]
    assert len(cart_data_updated["items"]) == 1
    assert cart_data_updated["items"][0]["productId"] == laptop["id"]
    assert cart_data_updated["totalPrice"] == 1200.00

    # 8. Wipe the cart
    wipe_resp = client.delete(f"/cart/{user_id}")
    assert wipe_resp.status_code == 204

    # 9. Verify the cart is empty
    final_cart_resp = client.get(f"/cart/{user_id}")
    assert len(final_cart_resp.json()["data"]["items"]) == 0
    assert final_cart_resp.json()["data"]["totalPrice"] == 0
