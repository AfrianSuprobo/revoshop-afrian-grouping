def test_get_products_empty(client):
    """Happy path: GET /products returns an empty list when no products exist."""
    response = client.get("/products")
    assert response.status_code == 200
    assert response.get_json() == []

def test_get_products_with_data(client, sample_product):
    """Happy path: GET /products returns all existing products."""
    response = client.get("/products")
    data = response.get_json()
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["id"] == sample_product.id
    assert data[0]["product_name"] == "Air Fryer"
    assert data[0]["price"] == 89.99

def test_get_product_by_id_success(client, sample_product):
    """Happy path: GET /products/<id> returns the matching product."""
    response = client.get(f"/products/{sample_product.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_product.id
    assert data["product_name"] == "Air Fryer"
    assert data["stock_quantity"] == 25

def test_get_product_by_id_not_found(client):
    """Error case: GET /products/<id> returns 404 when the product does not exist."""
    response = client.get("/products/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_create_product_success(client, sample_category):
    """Happy path: POST /products creates a product and returns 201."""
    response = client.post(
        "/products",
        json={
            "product_name": "iPad Pro M6 1TB",
            "description": "Apple tablet",
            "category_id": sample_category.id,
            "price": 899.99,
            "stock_quantity": 10,
        },
    )
    data = response.get_json()
    assert response.status_code == 201
    assert data["product_name"] == "iPad Pro M6 1TB"
    assert data["category_id"] == sample_category.id
    assert data["price"] == 899.99
    assert data["stock_quantity"] == 10

def test_create_product_missing_body(client):
    """Error case: POST /products returns 400 when JSON body is empty."""
    response = client.post("/products", json={})
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_create_product_missing_fields(client, sample_category):
    """Error case: POST /products returns 400 when a required field is missing."""
    response = client.post(
        "/products",
        json={
            "product_name": "Incomplete Item",
            "category_id": sample_category.id,
        },
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "Missing required fields" in data["error"]

def test_create_product_invalid_values(client, sample_category):
    """Error case: POST /products returns 400 for negative price or invalid stock quantity."""
    bad_price = client.post(
        "/products",
        json={
            "product_name": "Bad Price Item",
            "description": "Invalid price",
            "category_id": sample_category.id,
            "price": -10,
            "stock_quantity": 5,
        },
    )
    assert bad_price.status_code == 400
    assert "error" in bad_price.get_json()

    bad_stock = client.post(
        "/products",
        json={
            "product_name": "Bad Stock Item",
            "description": "Invalid stock",
            "category_id": sample_category.id,
            "price": 10.0,
            "stock_quantity": -1,
        },
    )
    assert bad_stock.status_code == 400
    assert "error" in bad_stock.get_json()

def test_create_product_nonexistent_category(client):
    """Error case: POST /products returns 400 when category_id does not exist."""
    response = client.post(
        "/products",
        json={
            "product_name": "Orphan Product",
            "description": "Missing category",
            "category_id": 999,
            "price": 50.0,
            "stock_quantity": 5,
        },
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_update_product_success(client, sample_product):
    """Happy path: PUT /products/<id> updates product fields and returns 200."""
    response = client.put(
        f"/products/{sample_product.id}",
        json={
            "product_name": "Air Fryer Pro",
            "price": 99.5,
            "stock_quantity": 40,
        },
    )
    data = response.get_json()
    assert response.status_code == 200
    assert data["product_name"] == "Air Fryer Pro"
    assert data["price"] == 99.5
    assert data["stock_quantity"] == 40

def test_update_product_not_found(client):
    """Error case: PUT /products/<id> returns 404 when product does not exist."""
    response = client.put(
        "/products/999",
        json={
            "price": 10.0,
        },
    )
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_update_product_empty_body(client, sample_product):
    """Error case: PUT /products/<id> returns 400 when JSON body is empty."""
    response = client.put(
        f"/products/{sample_product.id}",
        json={},
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_update_product_invalid_price_and_category(client, sample_product):
    """Error case: PUT /products/<id> validates price (400) and missing category_id (404)."""
    bad_price = client.put(
        f"/products/{sample_product.id}",
        json={
            "price": -5,
        },
    )
    assert bad_price.status_code == 400
    assert "error" in bad_price.get_json()

    missing_cat = client.put(
        f"/products/{sample_product.id}",
        json={
            "category_id": 999,
        },
    )
    assert missing_cat.status_code == 404
    assert "error" in missing_cat.get_json()

def test_delete_product_success(client, sample_product):
    """Happy path: DELETE /products/<id> removes a product without active orders."""
    response = client.delete(f"/products/{sample_product.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["message"] == "Product deleted successfully"

    follow_up = client.get(f"/products/{sample_product.id}")
    assert follow_up.status_code == 404

def test_delete_product_not_found(client):
    """Error case: DELETE /products/<id> returns 404 when product does not exist."""
    response = client.delete("/products/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_delete_product_blocked_by_active_order(client, sample_order,sample_product):
    """Error case: DELETE /products/<id> returns 409 when product has active orders."""
    response = client.delete(f"/products/{sample_product.id}")
    data = response.get_json()
    assert response.status_code == 409
    assert data["error"] == "Cannot delete product with active orders"