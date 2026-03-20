def assert_rfc7807(response, expected_status):
    assert response.status_code == expected_status
    assert response.headers["content-type"] == "application/problem+json"
    error_data = response.json()
    assert "status" in error_data
    assert error_data["status"] == expected_status


def test_should_sanitize_sql_injection_in_product_title(client):
    # Attempt to close a string and inject a condition or comment
    payload = {
        "sellerId": 1,
        "title": "Product' OR '1'='1",
        "description": "Normal description",
        "price": 10.0,
    }
    response = client.post("/products", json=payload)

    # Should be created successfully as a literal string
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["title"] == "Product' OR '1'='1"


def test_should_handle_sql_injection_attempt_in_product_description(client):
    # Attempt to inject a DROP TABLE command (unlikely to work with ORM, but worth testing)
    payload = {
        "sellerId": 1,
        "title": "Dangerous Product",
        "description": "Desc'); DROP TABLE products; --",
        "price": 10.0,
    }
    response = client.post("/products", json=payload)

    assert response.status_code == 201
    data = response.json()["data"]
    assert data["description"] == "Desc'); DROP TABLE products; --"

    list_response = client.get("/products")
    assert list_response.status_code == 200


def test_should_reject_sql_injection_in_product_id_path(client):
    # Attempt to inject in the URL path
    response = client.get("/products/1 OR 1=1")
    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_should_sanitize_sql_injection_in_update_product_payload(client):
    # Create a product first
    create_resp = client.post(
        "/products",
        json={"sellerId": 1, "title": "Original", "description": "Desc", "price": 10},
    )
    product_id = create_resp.json()["data"]["id"]

    # Update with injection payload
    payload = {
        "title": "Updated' WHERE id=1; --",
        "description": "New Desc",
        "price": 20.0,
    }
    response = client.put(f"/products/{product_id}", json=payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["title"] == "Updated' WHERE id=1; --"
    assert data["id"] == product_id


def test_should_reject_sql_injection_in_cart_user_id_path(client):
    # userId is a path parameter, should be validated as int
    response = client.get("/cart/1 OR 1=1")

    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_should_reject_sql_injection_in_cart_add_item_payload(client):
    # productId is a body parameter
    payload = {"productId": "1; DROP TABLE products"}
    response = client.post("/cart/1/items", json=payload)

    # Pydantic should catch the string instead of the int
    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_should_not_be_vulnerable_to_time_based_sql_injection(client):
    # Blind injection attempt; if vulnerable, this request would take about 5 seconds
    import time

    start_time = time.time()

    payload = {
        "sellerId": 1,
        "title": "Slow Product",
        "description": "Wait'); SELECT pg_sleep(5); --",
        "price": 10.0,
    }
    response = client.post("/products", json=payload)
    end_time = time.time()

    assert response.status_code == 201
    assert end_time - start_time < 2.0
