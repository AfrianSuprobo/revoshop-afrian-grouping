def test_get_categories_empty(client):
    """Happy path: GET /categories returns an empty list when no categories exist"""
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.get_json() == []

def test_get_categories_with_data(client, sample_category):
    """Happy path: GET /categories returns a list with existing categories"""
    response = client.get("/categories")
    data = response.get_json()
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["id"] == sample_category.id
    assert data[0]["category_name"] == "Home Appliances"

def test_get_category_by_id_success(client, sample_category_with_product):
    """Happy path: GET /categories/<id> returns the category along with its products"""
    response = client.get(f"/categories/{sample_category_with_product.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["category_name"] == "Home Appliances"
    assert "products" in data
    assert len(data["products"]) == 1
    assert data["products"][0]["product_name"] == "Air Fryer"

def test_get_category_by_id_not_found(client):
    """Error case: GET /categories/<id> returns 404 when the category does not exist"""
    response = client.get("/categories/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_create_category_success(client):
    """Happy path: POST /categories creates and returns a new category with 201"""
    response = client.post("/categories", json={"category_name": "Books"})
    data = response.get_json()
    assert response.status_code == 201
    assert data["category_name"] == "Books"
    assert "id" in data

def test_create_category_missing_body(client):
    """Error case: POST /categories fails with 400 when JSON body is missing"""
    response = client.post("/categories", json={})
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_create_category_blank_name(client):
    """Error case: POST /categories fails with 400 when category_name is blank"""
    response = client.post("/categories", json={"category_name": ""})
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_create_category_duplicate_name(client, sample_category):
    """Error case: POST /categories fails with 409 when category_name already exists"""
    response = client.post("/categories", json={"category_name": "Home Appliances"})
    data = response.get_json()
    assert response.status_code == 409
    assert "error" in data

def test_update_category_success(client, sample_category):
    """Happy path: PUT /categories/<id> updates category_name and returns 200."""
    response = client.put(f"/categories/{sample_category.id}", json={"category_name": "Consumer Electronics"})
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_category.id
    assert data["category_name"] == "Consumer Electronics"

def test_update_category_not_found(client):
    """Error case: PUT /categories/<id> returns 404 when the category does not exist"""
    response = client.put("/categories/999", json={"category_name": "Toys"})
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_update_category_invalid_input(client, sample_category):
    """Error case: PUT /categories/<id> returns 400 when category_name is missing/empty/blank."""
    response = client.put(f"/categories/{sample_category.id}", json={"category_name": ""})
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_delete_category_success(client, sample_category):
    """Happy path: DELETE /categories/<id> remove category and returns 200."""
    response = client.delete(f"/categories/{sample_category.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["message"] == "Category deleted successfully"

def test_delete_category_not_found(client):
    """Error case: DELETE /categories/<id> returns 404 when the category does not exist"""
    response = client.delete("/categories/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_delete_category_with_products_blocked(client, sample_category_with_product):
    """Error case: DELETE /categories/<id> returns 409 when category still has products."""
    response = client.delete(f"/categories/{sample_category_with_product.id}")
    data = response.get_json()
    assert response.status_code == 409
    assert "error" in data