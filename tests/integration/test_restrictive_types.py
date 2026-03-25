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
