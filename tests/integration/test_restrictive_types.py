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


def test_should_return_400_when_creating_product_with_empty_title(client):
    payload = {
        "sellerId": 1,
        "title": "",
        "description": "Any description",
        "price": 10.00,
    }
    response = client.post("/products", json=payload)

    assert_rfc7807(response, 400)


def test_should_return_400_when_creating_product_with_whitespace_title(client):
    payload = {
        "sellerId": 1,
        "title": "   ",
        "description": "Any description",
        "price": 10.00,
    }
    response = client.post("/products", json=payload)

    assert_rfc7807(response, 400)


def test_should_return_400_when_creating_product_with_boolean_seller_id(client):
    payload = {
        "sellerId": True,
        "title": "Valid Title",
        "description": "Any description",
        "price": 10.00,
    }
    response = client.post("/products", json=payload)

    assert_rfc7807(response, 400)


def test_should_return_400_when_adding_item_to_cart_with_boolean_product_id(client):
    response = client.post("/cart/1/items", json={"productId": True})

    assert_rfc7807(response, 400)


def test_should_return_400_when_getting_product_with_boolean_path_id(client):
    response = client.get("/products/true")
    assert_rfc7807(response, 400)


def test_should_return_400_when_getting_cart_with_boolean_user_id(client):
    response = client.get("/cart/true")
    assert_rfc7807(response, 400)


def test_should_return_400_when_deleting_cart_item_with_boolean_item_id(client):
    response = client.delete("/cart/1/items/true")
    assert_rfc7807(response, 400)


def test_should_return_400_when_creating_product_with_negative_seller_id(client):
    payload = {
        "sellerId": -1,
        "title": "Valid Title",
        "description": "Any description",
        "price": 10.00,
    }
    response = client.post("/products", json=payload)
    assert_rfc7807(response, 400)


def test_should_return_400_when_getting_product_with_negative_path_id(client):
    response = client.get("/products/-1")
    assert_rfc7807(response, 400)


def test_should_return_400_when_adding_item_to_cart_with_negative_product_id(client):
    response = client.post("/cart/1/items", json={"productId": -1})
    assert_rfc7807(response, 400)


def test_should_return_400_when_getting_cart_with_negative_user_id(client):
    response = client.get("/cart/-1")
    assert_rfc7807(response, 400)


# Tests for high values of price


def test_should_return_400_when_creating_product_with_price_exceeding_limit(client):
    payload = {
        "sellerId": 1,
        "title": "Expensive Item",
        "description": "Any description",
        "price": 100000000000000.00,  # 10^14, one more than the limit 99...9.99 (16 digits)
    }
    response = client.post("/products", json=payload)
    assert_rfc7807(response, 400)


def test_should_successfully_create_product_with_max_allowed_price(client):
    payload = {
        "sellerId": 1,
        "title": "Expensive but Valid Item",
        "description": "Any description",
        "price": 99999999999999.99,  # 16 digits total: exactly the limit
    }
    response = client.post("/products", json=payload)
    assert response.status_code == 201
    assert response.json()["data"]["price"] == 99999999999999.99


def test_should_return_400_when_price_is_string(client):
    payload = {
        "sellerId": 1,
        "title": "Item with String Price",
        "description": "Any description",
        "price": "100.00",  # String price should be rejected strictly
    }
    response = client.post("/products", json=payload)
    assert_rfc7807(response, 400)
