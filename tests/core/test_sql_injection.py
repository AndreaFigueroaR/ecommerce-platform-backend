def assert_rfc7807(response, expected_status):
    assert response.status_code == expected_status
    assert response.headers["content-type"] == "application/problem+json"
    error_data = response.json()
    assert "status" in error_data
    assert error_data["status"] == expected_status


def test_sql_injection_in_product_title(client):
    # Payload intentando cerrar un string e inyectar una condición o comentario
    payload = {
        "sellerId": 1,
        "title": "Product' OR '1'='1",
        "description": "Normal description",
        "price": 10.0,
    }
    response = client.post("/products", json=payload)

    # Debería crearse exitosamente como un string literal
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["title"] == "Product' OR '1'='1"


def test_sql_injection_in_product_description(client):
    # Payload intentando inyectar un comando DROP TABLE (poco probable que funcione con ORM pero vale la pena probar)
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


def test_sql_injection_in_product_id_path(client):
    # Payload intentando inyectar en la ruta de la URL
    response = client.get("/products/1 OR 1=1")
    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_sql_injection_in_update_product(client):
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


def test_sql_injection_in_cart_user_id(client):
    # userId es un parámetro de ruta, debería ser validado como int
    response = client.get("/cart/1 OR 1=1")

    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_sql_injection_in_cart_add_item(client):
    # productId es un parámetro de cuerpo
    payload = {"productId": "1; DROP TABLE products"}
    response = client.post("/cart/1/items", json=payload)

    # Pydantic debería atrapar el string en lugar del int
    assert response.status_code == 400
    assert_rfc7807(response, 400)


def test_sql_injection_time_based(client):
    # Intento de ataque a ciegas, si fuera vulnerable esta solicitud tomaría como 5 segundos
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
