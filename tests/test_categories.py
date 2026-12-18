def test_get_categories_empty(client):                                                                              # Test GET /categories when no categories exist
    """Happy path: GET /categories returns an empty list when no categories exist"""
    response = client.get("/categories")                                                                            # Send GET request to /categories endpoint
    assert response.status_code == 200                                                                              # Assert that the response status code is 200 (OK)
    assert response.get_json() == []                                                                                # Assert that the response JSON is an empty list when no categories exist

def test_get_categories_with_data(client, sample_category):                                                         # Test GET /categories when categories exist
    """Happy path: GET /categories returns a list with existing categories"""
    response = client.get("/categories")                                                                            # Send GET request to /categories endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 200                                                                              # Assert that the response status code is 200 (OK)
    assert len(data) == 1                                                                                           # Assert that there is one category in the response
    assert data[0]["id"] == sample_category.id                                                                      # Assert that the category ID matches the sample category
    assert data[0]["category_name"] == "Home Appliances"                                                            # Assert that the category name matches the sample category name

def test_get_category_by_id_success(client, sample_category_with_product):                                          # Test GET /categories/<id> when the category exists
    """Happy path: GET /categories/<id> returns the category along with its products"""
    response = client.get(f"/categories/{sample_category_with_product.id}")                                         # Send GET request to /categories/<id> endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 200                                                                              # Assert that the response status code is 200 (OK)
    assert data["category_name"] == "Home Appliances"                                                               # Assert that the category name matches the sample category name
    assert "products" in data                                                                                       # Assert that the response contains the products key
    assert len(data["products"]) == 1                                                                               # Assert that there is one product in the response
    assert data["products"][0]["product_name"] == "Air Fryer"                                                       # Assert that the product name matches the sample product name
    assert data["products"][0]["description"] == "Digital air fryer"                                                # Assert that the product description matches the sample product description
    assert data["products"][0]["price"] == 89.99                                                                    # Assert that the product price matches the sample product price
    assert data["products"][0]["stock_quantity"] == 25                                                              # Assert that the product stock quantity matches the sample product stock quantity   

def test_get_category_by_id_not_found(client):                                                                      # Test GET /categories/<id> when the category does not exist
    """Error case: GET /categories/<id> returns 404 when the category does not exist"""
    response = client.get("/categories/999")                                                                        # Send GET request to /categories/999 endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 404                                                                              # Assert that the response status code is 404 (Not Found)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_create_category_success(client):                                                                           # Test POST /categories for successful category creation
    """Happy path: POST /categories creates and returns a new category with 201"""
    response = client.post("/categories", json={"category_name": "Books"})                                          # Send POST request to /categories endpoint with JSON body containing category_name "Books"
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 201                                                                              # Assert that the response status code is 201 (Created)
    assert data["category_name"] == "Books"                                                                         # Assert that the category name matches the requested category name
    assert "id" in data                                                                                             # Assert that the response contains the id key

def test_create_category_missing_body(client):                                                                      # Test POST /categories when JSON body is missing
    """Error case: POST /categories fails with 400 when JSON body is missing"""
    response = client.post("/categories", json={})                                                                  # Send POST request to /categories endpoint with empty JSON body
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 400                                                                              # Assert that the response status code is 400 (Bad Request)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_create_category_blank_name(client):                                                                        # Test POST /categories when category_name is blank
    """Error case: POST /categories fails with 400 when category_name is blank"""
    response = client.post("/categories", json={"category_name": ""})                                               # Send POST request to /categories endpoint with blank category_name
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 400                                                                              # Assert that the response status code is 400 (Bad Request)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_create_category_duplicate_name(client, sample_category):                                                   # Test POST /categories when category_name already exists
    """Error case: POST /categories fails with 409 when category_name already exists"""
    response = client.post("/categories", json={"category_name": "Home Appliances"})                                # Send POST request to /categories endpoint with duplicate category_name
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 409                                                                              # Assert that the response status code is 409 (Conflict)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_update_category_success(client, sample_category):                                                          # Test PUT /categories/<id> with valid input
    """Happy path: PUT /categories/<id> updates category_name and returns 200."""
    response = client.put(f"/categories/{sample_category.id}", json={"category_name": "Consumer Electronics"})      # Send PUT request to /categories/<id> endpoint with updated category_name
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 200                                                                              # Assert that the response status code is 200 (OK)
    assert data["id"] == sample_category.id                                                                         # Assert that the returned category ID matches the sample category ID
    assert data["category_name"] == "Consumer Electronics"                                                          # Assert that the returned category_name matches the updated value

def test_update_category_not_found(client):                                                                         # Test PUT /categories/<id> when category does not exist
    """Error case: PUT /categories/<id> returns 404 when the category does not exist"""
    response = client.put("/categories/999", json={"category_name": "Toys"})
    data = response.get_json()
    assert response.status_code == 404                                                                              # Assert that the response status code is 404 (Not Found)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_update_category_invalid_input(client, sample_category):                                                    # Test PUT /categories/<id> with invalid input
    """Error case: PUT /categories/<id> returns 400 when category_name is missing/empty/blank."""
    response = client.put(f"/categories/{sample_category.id}", json={"category_name": ""})                          # Send PUT request with empty category_name
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 400                                                                              # Assert that the response status code is 400 (Bad Request)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_delete_category_success(client, sample_category):                                                          # Test DELETE /categories/<id> with valid input
    """Happy path: DELETE /categories/<id> remove category and returns 200."""
    response = client.delete(f"/categories/{sample_category.id}")                                                   # Send DELETE request to /categories/<id> endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 200                                                                              # Assert that the response status code is 200 (OK)
    assert data["message"] == "Category deleted successfully"                                                       # Assert that the response contains the success message

def test_delete_category_not_found(client):                                                                         # Test DELETE /categories/<id> when category does not exist
    """Error case: DELETE /categories/<id> returns 404 when the category does not exist"""
    response = client.delete("/categories/999")                                                                     # Send DELETE request to /categories/999 endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 404                                                                              # Assert that the response status code is 404 (Not Found)
    assert "error" in data                                                                                          # Assert that the response contains the error key

def test_delete_category_with_products_blocked(client, sample_category_with_product):                               # Test DELETE /categories/<id> when category still has products    
    """Error case: DELETE /categories/<id> returns 409 when category still has products."""
    response = client.delete(f"/categories/{sample_category_with_product.id}")                                      # Send DELETE request to /categories/<id> endpoint
    data = response.get_json()                                                                                      # Parse the response JSON
    assert response.status_code == 409                                                                              # Assert that the response status code is 409 (Conflict)
    assert "error" in data                                                                                          # Assert that the response contains the error key