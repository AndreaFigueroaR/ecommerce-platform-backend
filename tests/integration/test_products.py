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


def test_should_successfully_create_product(client):
    payload = {
        "sellerId": 1,
        "title": "Mechanical Keyboard",
        "description": "Red switches",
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


def test_should_return_400_when_creating_product_with_invalid_data(client):
    payload = {"sellerId": 1, "description": "Red switches", "price": -5.00}
    response = client.post("/products", json=payload)

    assert_rfc7807(response, 400)


def test_should_return_400_instead_of_422_on_pydantic_validation_error(client):
    invalid_payload = {
        "sellerId": 1,
        "description": "Description without title",
        "price": 0.001,
    }

    response = client.post("/products", json=invalid_payload)

    assert (
        response.status_code != 422
    ), "Server returned 422. The exception_handler is not working correctly."

    assert response.status_code == 400
    assert response.headers["content-type"] == "application/problem+json"

    error_data = response.json()
    assert error_data["type"] == "about:blank"
    assert error_data["title"] == "Bad Request"
    assert error_data["status"] == 400
    assert "detail" in error_data
    assert error_data["instance"] == "/products"


def test_should_return_empty_list_when_no_products_exist(client):
    response = client.get("/products")

    assert response.status_code == 200
    assert response.json()["data"] == []


def test_should_return_all_products_when_populated(client):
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


def test_should_successfully_get_product_by_id(client):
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


def test_should_return_404_when_getting_non_existent_product(client):
    response = client.get("/products/9999")
    assert_rfc7807(response, 404)


def test_should_successfully_update_product(client):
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


def test_should_return_404_when_updating_non_existent_product(client):
    update_payload = {"title": "A", "description": "B", "price": 10}
    response = client.put("/products/9999", json=update_payload)
    assert_rfc7807(response, 404)


def test_should_return_400_when_updating_product_with_invalid_data(client):
    create_resp = client.post(
        "/products",
        json={"sellerId": 1, "title": "Cable", "description": "USB", "price": 5.00},
    )
    product_id = create_resp.json()["data"]["id"]

    response = client.put(
        f"/products/{product_id}", json={"title": "Cable USB-C", "price": 6.00}
    )
    assert_rfc7807(response, 400)


def test_should_successfully_delete_product(client):
    create_resp = client.post(
        "/products",
        json={"sellerId": 1, "title": "Webcam", "description": "720p", "price": 30.00},
    )
    product_id = create_resp.json()["data"]["id"]

    delete_resp = client.delete(f"/products/{product_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/products/{product_id}")
    assert_rfc7807(get_resp, 404)


def test_should_return_404_when_deleting_non_existent_product(client):
    response = client.delete("/products/9999")
    assert_rfc7807(response, 404)


def test_should_cascade_delete_product_to_cart_items(client):
    # Create original product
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

    # Add it to carts
    client.post("/cart/1/items", json={"productId": product_id})
    client.post("/cart/2/items", json={"productId": product_id})

    # Verify that both carts have the item
    assert len(client.get("/cart/1").json()["data"]["items"]) == 1
    assert len(client.get("/cart/2").json()["data"]["items"]) == 1

    # Delete the product
    del_resp = client.delete(f"/products/{product_id}")
    assert del_resp.status_code == 204

    # Verify that the item was cascaded and removed from carts
    assert len(client.get("/cart/1").json()["data"]["items"]) == 0
    assert len(client.get("/cart/2").json()["data"]["items"]) == 0
