def test_register_user_via_users_root_success(client):
    """Happy path: POST /users creates a new user and returns 201 without password_hash"""
    response = client.post(
        "/users",
        json={
            "username": "bintang_emon",
            "email": "bintang@example.com",
            "password": "password123"
    })
    data = response.get_json()
    assert response.status_code == 201
    assert data["username"] == "bintang_emon"
    assert data["email"] == "bintang@example.com"
    assert data["role"] == "customer"
    assert "id" in data
    assert "password_hash" not in data

def test_register_user_via_register_route_success(client):
    """Happy path: POST /users/register creates a new user and returns 201."""
    response = client.post(
        "/users/register",
        json={
            "username": "citra_dev",
            "email": "citra@example.com",
            "password": "password123"
    })
    data = response.get_json()
    assert response.status_code == 201
    assert data["email"] == "citra@example.com"

def test_register_user_missing_body(client):
    """Error case: POST /users returns 400 when JSON body is missing/empty."""
    response = client.post(
        "/users",
        json={}
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_register_user_missing_fields(client):
    """Error case: POST /users returns 400 when username, email, or password is missing."""
    response = client.post(
        "/users",
        json={
            "username": "incomplete_user",
            "email": "incomplete@example.com"
        }
    )
    data = response.get_json()
    assert response.status_code == 400
    assert data["error"] == "username, email, and password are required"

def test_register_user_duplicate_email(client, sample_user):
    """Error case: POST /users returns 409 when email is already registered."""
    response = client.post(
        "/users",
        json={
            "username": "another_user",
            "email": sample_user.email,
            "password": "password123"
        }
    )
    data = response.get_json()
    assert response.status_code == 409
    assert data["error"] == "Email already registered"

def test_get_user_by_id_success(client, sample_user):
    """Happy path: GET /users/<id> returns the user profile with 200."""
    response = client.get(f"/users/{sample_user.id}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["id"] == sample_user.id
    assert data["username"] == "afrian_test"
    assert data["email"] == "afrian@example.com"
    assert "password_hash" not in data

def test_get_user_by_id_not_found(client):
    """Error case: GET /users/<id> returns 404 when the user does not exist."""
    response = client.get("/users/999")
    data = response.get_json()
    assert response.status_code == 404
    assert "error" in data

def test_login_success(client, sample_user):
    """Happy path: POST /auth/login returns 200 and user info with valid credentials."""
    response = client.post(
        "/auth/login",
        json={
            "email": sample_user.email,
            "password": "secret123"
        }
    )
    data = response.get_json()
    assert response.status_code == 200
    assert data["message"] == "Login successful"
    assert data["user"]["id"] == sample_user.id
    assert data["user"]["email"] == sample_user.email

def test_login_missing_body(client):
    """Error case: POST /auth/login returns 400 when JSON body is missing/empty."""
    response = client.post(
        "/auth/login",
        json={}
    )
    data = response.get_json()
    assert response.status_code == 400
    assert "error" in data

def test_login_missing_password(client, sample_user):
    """Error case: POST /auth/login returns 400 when email or password is missing."""
    response = client.post(
        "/auth/login",
        json={
            "email": sample_user.email
        }
    )
    data = response.get_json()
    assert response.status_code == 400
    assert data["error"] == "email and password are required"

def test_login_wrong_password(client, sample_user):
    """Error case: POST /auth/login returns 401 when password is incorrect."""
    response = client.post(
        "/auth/login",
        json={
            "email": sample_user.email,
            "password": "wrong_password"
        }
    )
    data = response.get_json()
    assert response.status_code == 401
    assert data["error"] == "Invalid email or password"

def test_login_nonexistent_email(client):
    """Error case: POST /auth/login returns 401 when email not registered."""
    response = client.post(
        "/auth/login",
        json={
            "email": "nobody@example.com",
            "password": "secret123"
        }
    )
    data = response.get_json()
    assert response.status_code == 401
    assert data["error"] == "Invalid email or password"