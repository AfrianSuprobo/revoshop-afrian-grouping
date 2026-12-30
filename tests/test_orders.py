def test_get_orders_missing_user_id_returns_400(client):
    """Error case: GET /orders without user_id returns 400."""
    response = client.get("/orders")
    data = response.get_json()
    assert response.status_code == 400
    assert data["error"] == "user_id query parameter is required"


def test_get_orders_by_user_id_success(client, sample_order, sample_user, second_user):
    """Happy path: GET /orders?user_id=<id> returns orders only for the specified user."""
    user_orders = client.get(f"/orders?user_id={sample_user.id}")
    data = user_orders.get_json()
    assert user_orders.status_code == 200
    assert len(data) == 1
    assert data[0]["user_id"] == sample_user.id
    assert len(data[0]["order_items"]) == 1

    other_orders = client.get(f"/orders?user_id={second_user.id}")
    assert other_orders.status_code == 200
    assert other_orders.get_json() == []


def test_get_orders_invalid_user_id_param(client):
    """Error case: GET /orders?user_id=abc returns 400 when user_id is not an integer."""
    response = client.get("/orders?user_id=abc")
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data


def test_get_order_by_id_success(client, sample_order, sample_product):
    """Happy path: GET /orders/<id> returns order details with quantity and unit_price."""
    response = client.get(f"/orders/{sample_order.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_order.id
    assert data["status"] == "pending"
    assert data["total_amount"] == 89.99
    assert len(data["order_items"]) == 1
    assert data["order_items"][0]["product_id"] == sample_product.id
    assert data["order_items"][0]["quantity"] == 1
    assert data["order_items"][0]["unit_price"] == 89.99


def test_get_order_by_id_not_found(client):
    """Error case: GET /orders/<id> returns 404 when order does not exist."""
    response = client.get("/orders/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data


def test_create_order_with_quantity_calculates_total_and_deducts_stock(
    client, sample_user, sample_product
):
    """Happy path: POST /orders multiplies price * quantity and deducts product stock."""
    response = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "items": [{"product_id": sample_product.id, "quantity": 3}],
        },
    )
    data = response.get_json()
    assert response.status_code == 201
    assert data["user_id"] == sample_user.id
    assert data["total_amount"] == 269.97
    assert data["order_items"][0]["quantity"] == 3
    assert data["order_items"][0]["unit_price"] == 89.99
    assert data["order_items"][0]["subtotal"] == 269.97

    product_res = client.get(f"/products/{sample_product.id}")
    assert product_res.get_json()["stock_quantity"] == 22


def test_create_order_with_product_ids_defaults_quantity_to_one(
    client, sample_user, sample_product
):
    """Happy path: POST /orders with product_ids defaults quantity to 1 and deducts stock."""
    response = client.post(
        "/orders",
        json={"user_id": sample_user.id, "product_ids": [sample_product.id]},
    )
    data = response.get_json()
    assert response.status_code == 201
    assert data["total_amount"] == 89.99
    assert data["order_items"][0]["quantity"] == 1

    product_res = client.get(f"/products/{sample_product.id}")
    assert product_res.get_json()["stock_quantity"] == 24


def test_create_order_insufficient_stock_returns_400(client, sample_user, sample_product):
    """Error case: POST /orders returns 400 when quantity exceeds available stock."""
    response = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "items": [{"product_id": sample_product.id, "quantity": 99}],
        },
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "Insufficient stock" in data["error"]

    # Confirm stock was NOT modified
    product_res = client.get(f"/products/{sample_product.id}")
    assert product_res.get_json()["stock_quantity"] == 25


def test_create_order_invalid_quantity_returns_400(client, sample_user, sample_product):
    """Error case: POST /orders returns 400 when quantity <= 0 or non-integer."""
    zero_res = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "items": [{"product_id": sample_product.id, "quantity": 0}],
        },
    )
    assert zero_res.status_code == 400
    assert "error" in zero_res.get_json()


def test_create_order_missing_body(client):
    """Error case: POST /orders returns 400 when JSON body is empty."""
    response = client.post("/orders", json={})
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data


def test_create_order_user_not_found(client, sample_product):
    """Error case: POST /orders returns 404 when user_id does not exist."""
    response = client.post(
        "/orders",
        json={"user_id": 999, "items": [{"product_id": sample_product.id, "quantity": 1}]},
    )
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data


def test_create_order_invalid_products_or_status(client, sample_user, sample_product):
    """Error case: POST /orders returns 400 for empty items, missing product, or invalid status."""
    empty_res = client.post(
        "/orders",
        json={"user_id": sample_user.id, "items": []},
    )
    assert empty_res.status_code == 400

    missing_res = client.post(
        "/orders",
        json={"user_id": sample_user.id, "items": [{"product_id": 999, "quantity": 1}]},
    )
    assert missing_res.status_code == 400

    bad_status = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "items": [{"product_id": sample_product.id, "quantity": 1}],
            "status": "unknown_status",
        },
    )
    assert bad_status.status_code == 400


def test_update_order_status_success(client, sample_order):
    """Happy path: PUT /orders/<id> updates order status and returns 200."""
    response = client.put(f"/orders/{sample_order.id}", json={"status": "paid"})
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_order.id
    assert data["status"] == "paid"


def test_update_order_not_found(client):
    """Error case: PUT /orders/<id> returns 404 when order does not exist."""
    response = client.put("/orders/999", json={"status": "paid"})
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data


def test_update_order_empty_body_and_invalid_status(client, sample_order):
    """Error case: PUT /orders/<id> returns 400 for empty body or invalid status."""
    empty_res = client.put(f"/orders/{sample_order.id}", json={})
    assert empty_res.status_code == 400

    bad_status = client.put(f"/orders/{sample_order.id}", json={"status": "refunded"})
    assert bad_status.status_code == 400
    assert "error" in bad_status.get_json()


def test_delete_order_success_restores_stock(client, sample_order, sample_product):
    """Happy path: DELETE /orders/<id> removes the order and restores product stock."""
    response = client.delete(f"/orders/{sample_order.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["message"] == "Order deleted successfully"

    follow_up = client.get(f"/orders/{sample_order.id}")
    assert follow_up.status_code == 404

    product_res = client.get(f"/products/{sample_product.id}")
    assert product_res.get_json()["stock_quantity"] == 25


def test_delete_order_not_found(client):
    """Error case: DELETE /orders/<id> returns 404 when order does not exist."""
    response = client.delete("/orders/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data