def test_get_orders_empty(client):
    """Happy path: GET /orders returns an empty list when no orders exist."""
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.get_json() == []

def test_get_orders_and_filter_by_user(client, sample_order, sample_user, second_user):
    """Happy path: GET /orders?user_id=<id> returns orders for the specified user."""
    all_orders = client.get("/orders")
    assert all_orders.status_code == 200
    assert len(all_orders.get_json()) == 1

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
    """Happy path: GET /orders/<id> returns order detail along with order_items."""
    response = client.get(f"/orders/{sample_order.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_order.id
    assert data["status"] == "pending"
    assert data["total_amount"] == 89.99
    assert len(data["order_items"]) == 1
    assert data["order_items"][0]["id"] == sample_product.id

def test_get_order_by_id_not_found(client):
    """Error case: GET /orders/<id> returns 404 when order does not exist."""
    response = client.get("/orders/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_create_order_with_product_id_success(client, sample_user, sample_product):
    """Happy path: POST /orders creates an order using product_ids and computes total_amount."""
    response = client.post("/orders", json={
        "user_id": sample_user.id,
        "product_ids": [sample_product.id]},
    )
    data = response.get_json()
    assert response.status_code == 201
    assert data["user_id"] == sample_user.id
    assert data["status"] == "pending"
    assert data["total_amount"] == 89.99
    assert len(data["order_items"]) == 1

def test_create_order_with_items_payload_success(client, sample_user, sample_product):
    """Happy path: POST /orders also supports items=[{'product_id': ...}]."""
    response = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "items": [{"product_id": sample_product.id}],
            "status": "paid",
        },
    )
    data = response.get_json()
    assert response.status_code == 201
    assert data["status"] == "paid"
    assert data["total_amount"] == 89.99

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
        json={
            "user_id": 999,
            "product_ids": [sample_product.id]
        }
    )
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_create_order_invalid_products_or_status(client, sample_user, sample_product):
    """Error case: POST /orders returns 400 for empty product_ids, missing product, or invalid status."""
    empty_products = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "product_ids": []
        },
    )
    assert empty_products.status_code == 400
    
    missing_product = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "product_ids": [999]
        },
    )
    assert missing_product.status_code == 400

    bad_status = client.post(
        "/orders",
        json={
            "user_id": sample_user.id,
            "product_ids": [sample_product.id],
            "status": "unknown_status"
        },
    )
    assert bad_status.status_code == 400

def test_update_order_status_success(client, sample_order):
    """Happy path: PUT /orders/<id> updates the order status and returns 200."""
    response = client.put(
        f"/orders/{sample_order.id}",
        json={"status": "paid"}
    )
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_order.id
    assert data["status"] == "paid"

def test_update_order_not_found(client):
    """Error case: PUT /orders/<id> returns 404 when order does not exist."""
    response = client.put(
        "/orders/999",
        json={"status": "paid"}
    )
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_update_order_empty_body_and_invalid_status(client, sample_order):
    """Error case: PUT /orders/<id> returns 400 for empty body or invalid status."""
    empty_res = client.put(
        f"/orders/{sample_order.id}",
        json={}
    )
    assert empty_res.status_code == 400

    bad_status = client.put(
        f"/orders/{sample_order.id}",
        json={"status": "refunded"}
    )
    assert bad_status.status_code == 400
    assert "error" in bad_status.get_json()

def test_delete_order_success(client, sample_order):
    """Happy path: DELETE /orders/<id> removes the order and returns 200."""
    response = client.delete(f"/orders/{sample_order.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["message"] == "Order deleted successfully"

    follow_up = client.get(f"/orders/{sample_order.id}")
    assert follow_up.status_code == 404

def test_delete_order_not_found(client):
    """Error case: DELETE /orders/<id> returns 404 when order does not exist."""
    response = client.delete("/orders/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data