# RevoShop — Afrian 

# Checkpoint - 1 : Setup RevoShop Database

## Description
This project contains the database design for RevoShop online store.

### Tables Included:
- `users` - Store account records (no role column yet)
- `categories` - Product categories
- `products` - Store items linked to categories
- `orders` - Orders placed by users
- `order_items` - Junction table linking orders and products (many-to-many)

## Technologies
- PostgreSQL
- pgAdmin 4
- Git & GitHub

## Database Setup (Local)

### Step 1: Install PostgreSQL
1. Download and install PostgreSQL (minimum ver. 18) from the official website.
   > [https://www.postgresql.org/download/](https://www.postgresql.org/download/)
2. During setup, set a password for the `postgres` superuser (remember this password).
3. Verify the installation in your terminal:
   ```bash
   psql -U postgres -V
   ```

### Step 2: Create Database in pgAdmin 4
1. Download **pgAdmin4**.
   > [https://www.pgadmin.org/download/](https://www.pgadmin.org/download/)
2. Open **pgAdmin 4**.
3. Connect to your PostgreSQL server using your password.
4. In the left panel (Browser tree), right-click on **Databases** > **Create** > **Database...**.
5. Enter `revoshop_db` as the Database name.
6. Click **Save** and verify that `revoshop_db` appears in the server tree.

*(Or run `CREATE DATABASE revoshop_db;` in SQL Query Tool).*

### Step 3: Run SQL Scripts
Open the **Query Tool** on `revoshop_db` and run the scripts in this order:
1. Open and run `schema.sql` (Creates all tables and relationships)
2. Open and run `seed.sql` (Inserts realistic sample data)
3. Open and run `queries.sql` (Tests queries with WHERE, ORDER BY, and LIMIT)

## Verify Tables
You can verify that data has been loaded by running:
```sql
SELECT * FROM users;
SELECT * FROM categories;
SELECT * FROM products;
SELECT * FROM orders;
SELECT * FROM order_items;
```

## Schema Diagram (ERD)
The entity relationship diagram can be found in `docs/erd.png`:

![ERD Diagram](docs/erd.png)

## Screenshots
- **PostgreSQL Installation Verification** (`docs/ss_postgresql_version.png`):

  ![PostgreSQL Version](docs/ss_postgresql_version.png)

- **Database Setup in pgAdmin 4** (`docs/ss_revoshop_db_pgadmin4.png`):

  ![revoshop_db on pgAdmin 4](docs/ss_revoshop_db_pgadmin4.png)

#

# Checkpoint - 2 : Backend API & Database Integration

RevoShop is an e-commerce backend project built with **Flask**, **SQLAlchemy**, **Flask-Migrate (Alembic)**, and **PostgreSQL**. This repository builds upon the relational database schema from Checkpoint 1 and implements a modular REST API with managed database migrations, as well as **One-to-Many** and **Many-to-Many** relationships.

## Tech Stack

* **Language:** Python 3.x
* **Web Framework:** Flask
* **ORM & Migrations:** Flask-SQLAlchemy, Flask-Migrate (Alembic)
* **Database:** PostgreSQL (`revoshop_db`)
* **Environment Management:** `python-dotenv`
* **Security:** `werkzeug.security` (password hashing)

## Project Structure

```text
revoshop-afrian/
├── docs/                        # Documentation, ERD & verification screenshots
├── migrations/                  # Database schema migration history (Flask-Migrate)
├── models/
│   ├── __init__.py              # Exports all models & association table
│   ├── associations.py          # Many-to-Many association table (order_items)
│   ├── category.py              # Category model
│   ├── order.py                 # Order model
│   ├── product.py               # Product model
│   └── user.py                  # User model (including role column)
├── routes/
│   ├── __init__.py
│   ├── product_routes.py        # Product endpoints (GET /products, GET /products/<id>)
│   └── user_routes.py           # User endpoints (POST /users/register, GET /users/<id>)
├── .env                         # Local database credentials (ignored by Git)
├── .env.example                 # Safe environment variable template
├── .gitignore
├── app.py                       # Flask application entry point
├── config.py                    # SQLALCHEMY_DATABASE_URI & app configuration
├── extensions.py                # Shared db & migrate instances
├── queries.sql                  # SQL queries (Checkpoint 1)
├── README.md                    # Project documentation
├── requirements.txt             # Python dependencies
├── schema.sql                   # Manual DDL schema (Checkpoint 1)
├── seed.sql                     # Manual initial seed data (Checkpoint 1)
└── seed_m2m.py                  # Script to seed sample Many-to-Many order_items data
```

## Database Schema & Relationships

The application manages 5 core tables inside `revoshop_db`:

1. **`users`**: Stores user account details (`id`, `username`, `email`, `password_hash`, `role`, `created_at`).
2. **`categories`**: Stores product categories (`id`, `category_name`, `created_at`).
3. **`products`**: Stores product catalog items (`id`, `category_id`, `product_name`, `description`, `price`, `stock_quantity`, `created_at`).
4. **`orders`**: Stores customer orders (`id`, `user_id`, `order_date`, `status`, `total_amount`).
5. **`order_items`**: Association table (`db.Table()`) linking the **Many-to-Many** relationship between `orders` and `products` (`order_id`, `product_id`).

### Relationship Summary

* **One-to-Many:** One `User` can place multiple `Orders`.
* **One-to-Many:** One `Category` can contain multiple `Products`.
* **Many-to-Many:** One `Order` can include multiple `Products`, and one `Product` can belong to multiple `Orders` via `order_items`.

### Entity-Relationship Diagram (pgAdmin ERD)

![Database ERD](docs/erd-schema.png)

## Local Setup & Installation

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd revoshop-afrian
```

### 2. Create & Activate a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and update it with your local PostgreSQL credentials:

```bash
cp .env.example .env
```

Example `.env` content:

```env
DATABASE_URL=postgresql://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/revoshop_db
```

*(Ensure that the `revoshop_db` database already exists in PostgreSQL.)*

### 5. Apply Database Migrations

Run Flask-Migrate to apply all schema migrations to `revoshop_db`:

```bash
flask db upgrade
```

### 6. Start the Flask Server

```bash
python app.py
```

By default, the server runs at `http://127.0.0.1:5000`.

## API Endpoints Documentation

### 1. Health Check

* **URL:** `/`
* **Method:** `GET`
* **Description:** Verifies that the Flask API is running and actively connected to PostgreSQL (`SELECT 1`).
* **Response (`200 OK`):**

  ```json
  {
    "message": "RevoShop API and database connected"
  }
  ```

### 2. Get All Products

* **URL:** `/products`
* **Method:** `GET`
* **Description:** Retrieves all available products.
* **Response (`200 OK`):**

  ```json
  [
    {
      "id": 1,
      "name": "iPhone 18 Pro Max Burgundy 2TB",
      "price": 1499.99,
      "stock": 20
    }
  ]
  ```

### 3. Get Product by ID

* **URL:** `/products/<int:product_id>`
* **Method:** `GET`
* **Description:** Retrieves a single product by its ID.
* **Response (`200 OK`):**

  ```json
  {
    "id": 1,
    "name": "iPhone 18 Pro Max Burgundy 2TB",
    "price": 1499.99,
    "stock": 20
  }
  ```

* **Error Response (`404 Not Found`):**

  ```json
  {
    "error": "Product with id 999 not found"
  }
  ```

### 4. Register User

* **URL:** `/users/register`
* **Method:** `POST`
* **Request Body (`application/json`):**

  ```json
  {
    "username": "bintang_emon",
    "email": "bintang_e@example.com",
    "password": "hashed_pw_002"
  }
  ```

* **Response (`201 Created`):**

  ```json
  {
    "created_at": "2026-12-08T16:00:07.414699+07:00",
    "email": "bintang_e@example.com",
    "id": 2,
    "role": "customer",
    "username": "bintang_emon"
  }
  ```

* **Error Responses:**
  * `400 Bad Request` — Missing `username`, `email`, or `password`.
  * `409 Conflict` — Email address is already registered.

### 5. Get User by ID

* **URL:** `/users/<int:user_id>`
* **Method:** `GET`
* **Description:** Retrieves a single user profile by ID.
* **Response (`200 OK`):**

  ```json
  {
    "created_at": "2026-12-08T16:00:07.414699+07:00",
    "email": "bintang_e@example.com",
    "id": 2,
    "role": "customer",
    "username": "bintang_emon"
  }
  ```

* **Error Response (`404 Not Found`):**

  ```json
  {
    "error": "User with ID 999 not found"
  }
  ```

## Many-to-Many Seeding & Verification

After registering at least one user via `POST /users/register`, run the helper seeding script to populate sample categories, products, and an order linked to multiple products:

```bash
python seed_m2m.py
```

To inspect the Many-to-Many join results in **pgAdmin 4** (`revoshop_db` → Query Tool):

```sql
SELECT o.id AS order_id, u.username, p.id AS product_id, p.product_name
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN users u ON o.user_id = u.id
JOIN products p ON oi.product_id = p.id;
```

## Migration History (Flask-Migrate)

1. **Initial Migration:** Created the core `users`, `categories`, `products`, and `orders` tables.
2. **Add `role` to `users`:** Added `role` (`VARCHAR(20)`, `NOT NULL`, `server_default='customer'`) without breaking existing user records.
3. **Rename `categories.name` to `categories.category_name`:** Aligned category naming with the Checkpoint 1 schema.
4. **Add `order_items` Association Table:** Created the `order_items` join table for the Many-to-Many relationship between `orders` and `products`.

## Verification Screenshots

### 1. API & Database Health Check (`GET /`)

![Health Check Response](docs/postman-health-check.png)

### 2. Product Validation (`GET /products` & `GET/products/<id>`)

* **Successful Get All Products (`GET / products → 200 OK`):**

  ![Get All Products Success](docs/postman-products-list.png)

* **Successful Get Products by ID (`GET/products/1 → 200 OK`):**

  ![Get Products ID Success](docs/postman-product-detail-200.png)

### 3. User Registration & Validation (`POST /users/register`)

* **Successful Registration (`201 Created`):**

  ![User Register Success](docs/postman-user-register-201.png)

* **Successful Get User by ID (`GET/users/1 → 200 OK`):**

  ![Get User ID Success](docs/postman-user-get-200.png)


* **Duplicate Email Validation (`409 Conflict`):**

  ![User Register Duplicate Email](docs/postman-user-register-409.png)

* **User Not Found Handling (`GET /users/999` → `404 Not Found`):**

  ![User Not Found 404](docs/postman-user-404.png)

### 4. Database Migration Verification (`users` with `role` Column)

![pgAdmin Users Role Migration](docs/pgadmin-users-role.png)

### 5. Many-to-Many Relationship Verification (`order_items`)

![pgAdmin Many-to-Many Query](docs/pgadmin-m2m-order-items.png)

#

# Checkpoint - 3 : Complete REST API & Quality Assurance

## Overview
**RevoShop** is a modular e-commerce backend REST API built with **Flask**, **SQLAlchemy**, **Flask-Migrate**, and **PostgreSQL**. Building on the relational database design (Checkpoint 1) and Flask/SQLAlchemy integration (Checkpoint 2), Checkpoint 3 completes full CRUD operations across Users, Products, Categories, and Orders, adds comprehensive input validation, automated unit/integration testing with `pytest`, load testing with `Locust`, and environment-based configuration via `.env`.

## Features Implemented
* **User Registration & Login:** Register users (`POST /users` / `POST /users/register`), fetch user profiles (`GET /users/<id>`), and authenticate credentials (`POST /auth/login`) using hashed passwords (`werkzeug.security`).
* **Full CRUD for Products, Categories, and Orders:** Create, read, update, and delete endpoints across `/products`, `/categories`, and `/orders`, returning JSON responses via `jsonify()` and model `to_dict()` methods.
* **Many-to-Many Relationship (`orders` ↔ `products`):** Orders link to one or more products through the `order_items` association table, automatically computing `total_amount` from product prices and returning `order_items` details on order retrieval.
* **Data & Input Validation:** Strict type, non-empty string, numeric range (`price >= 0`, `stock_quantity >= 0`), allowed order status, and foreign-key existence checks before database writes.
* **Error Handling (`try/except`):** Database operations are wrapped in `try/except` (`IntegrityError` and `SQLAlchemyError`) with `db.session.rollback()` and meaningful JSON error responses (`400`, `401`, `404`, `409`, `500`).
* **Deletion Guard (`409 Conflict`):** Blocks deleting a product if active orders are still linked to it, and blocks deleting a category if products still belong to it.
* **Automated QA & Load Testing:** `pytest` suite covering happy paths and error cases for all Category CRUD endpoints, plus a `Locust` sequential user journey scaled from 50 to 200 concurrent users.

## Technologies Used
* **Backend Framework:** Flask
* **ORM & Migrations:** SQLAlchemy (`Flask-SQLAlchemy`), `Flask-Migrate` (Alembic)
* **Database & Admin:** PostgreSQL (`revoshop_db`), pgAdmin 4
* **Configuration & Secrets:** `python-dotenv` (`os.getenv()`)
* **Testing & Load Testing:** `pytest`, `Locust`

## Updated Project Structure

```text
revoshop-afrian-grouping/
├── docs/                        # ERD and verification screenshots (Postman, pgAdmin, Locust)
├── migrations/                  # Flask-Migrate / Alembic database migrations
├── models/
│   ├── __init__.py
│   ├── associations.py          # order_items Many-to-Many association table
│   ├── category.py              # Category model + to_dict()
│   ├── order.py                 # Order model + to_dict()
│   ├── product.py               # Product model + to_dict()
│   └── user.py                  # User model + to_dict()
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py           # POST /auth/login
│   ├── category_routes.py       # Category CRUD (/categories)
│   ├── order_routes.py          # Order CRUD (/orders)
│   ├── product_routes.py        # Product CRUD (/products)
│   └── user_routes.py           # User register & retrieve (/users)
├── tests/
│   ├── conftest.py              # pytest app, client, and database fixtures
│   └── test_categories.py       # Happy path & error tests for Category CRUD
│   └── test_orders.py           # Happy path & error tests for Orders CRUD
│   └── test_products.py         # Happy path & error tests for Products CRUD
│   └── test_users.py            # Happy path & error tests for Users CRUD  
├── .env                         # Local secrets & DB URL (ignored by Git)
├── .env.example                 # Safe placeholder template for environment variables
├── .gitignore
├── app.py                       # Flask application factory & blueprint registration
├── config.py                    # Loads configuration from .env via python-dotenv
├── extensions.py                # Shared db & migrate instances
├── locustfile.py                # Locust sequential load test script
├── README.md
└── requirements.txt
```

## How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd revoshop-afrian-grouping
   ```

2. **Create and activate a virtual environment:**
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your local PostgreSQL credentials and secret key:
   * **Windows (PowerShell):**
     ```powershell
     Copy-Item .env.example .env
     ```
   * **macOS / Linux:**
     ```bash
     cp .env.example .env
     ```
   Example `.env`:
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/revoshop_db
   SECRET_KEY=your_secret_key
   FLASK_DEBUG=False
   ```

5. **Apply database migrations:**
   ```bash
   flask db upgrade
   ```

6. **Run the Flask server:**
   ```bash
   flask run
   ```
   The API will be available at `http://127.0.0.1:5000`.

---

## Checkpoint 3 API Endpoints Documentation

### Auth Module

#### `POST /auth/login` — User Login
* **Request Body (`application/json`):**
  ```json
  {
    "email": "bintang_e@example.com",
    "password": "hashed_pw_002"
  }
  ```
* **Success Response (`200 OK`):**
  ```json
  {
    "message": "Login successful",
    "user": {
      "id": 2,
      "username": "bintang_emon",
      "email": "bintang_e@example.com",
      "role": "customer",
      "created_at": "2026-12-08T16:00:07.414699+07:00"
    }
  }
  ```
* **Error Responses:** `400 Bad Request` (missing/invalid JSON or fields), `401 Unauthorized` (`Invalid email or password`).

---

### Product Module (Completed CRUD)
*(Builds on `GET /products` and `GET /products/<id>` from Checkpoint 2.)*

* **`POST /products`** — Create a new product (`201 Created`, `400 Bad Request` on missing/invalid fields, `404 Not Found` if `category_id` does not exist).
  ```json
  {
    "product_name": "iPad Pro M6 1TB",
    "description": "Apple tablet",
    "category_id": 1,
    "price": 899.99,
    "stock_quantity": 10
  }
  ```
* **`PUT /products/<int:product_id>`** — Update product fields (`200 OK`, `400 Bad Request`, `404 Not Found`).
* **`DELETE /products/<int:product_id>`** — Delete a product (`200 OK`, `404 Not Found`, **`409 Conflict`** if linked to active orders: `Cannot delete product with active orders`).

---

### Category Module

#### 1. `GET /categories` — List All Categories
* **Success Response (`200 OK`):**
  ```json
  [
    {
      "id": 1,
      "category_name": "Electronics",
      "created_at": "2026-12-08T16:05:00+07:00"
    }
  ]
  ```

#### 2. `GET /categories/<int:category_id>` — Get Category with Its Products
* **Success Response (`200 OK`):**
  ```json
  {
    "id": 1,
    "category_name": "Electronics",
    "created_at": "2026-12-08T16:05:00+07:00",
    "products": [
      {
        "id": 1,
        "category_id": 1,
        "product_name": "iPhone 18 Pro Max Burgundy 2TB",
        "description": "Apple smartphone",
        "price": 1499.99,
        "stock_quantity": 20,
        "created_at": "2026-12-08T16:05:00+07:00"
      }
    ]
  }
  ```
* **Error Response:** `404 Not Found` if category does not exist.

#### 3. `POST /categories` — Create a New Category
* **Request Body (`application/json`):**
  ```json
  {
    "category_name": "Accessories"
  }
  ```
* **Responses:** `201 Created`, `400 Bad Request` (missing/blank/too long), `409 Conflict` (duplicate category name).

#### 4. `PUT /categories/<int:category_id>` — Update a Category
* **Request Body (`application/json`):**
  ```json
  {
    "category_name": "Consumer Electronics"
  }
  ```
* **Responses:** `200 OK`, `400 Bad Request`, `404 Not Found`, `409 Conflict` (duplicate name).

#### 5. `DELETE /categories/<int:category_id>` — Delete a Category
* **Responses:** `200 OK` (`{"message": "Category deleted successfully"}`), `404 Not Found`, `409 Conflict` (blocked if products still belong to the category).

---

### Order Module

#### 1. `POST /orders` — Place a New Order
* **Request Body (`application/json`):**
  ```json
  {
    "user_id": 1,
    "product_ids": [1, 2],
    "status": "pending"
  }
  ```
* **Success Response (`201 Created`):** Returns the created order with computed `total_amount` and linked `order_items`.
* **Error Responses:** `400 Bad Request` (missing/invalid `user_id`, `product_ids`, or `status`), `404 Not Found` (user does not exist).

#### 2. `GET /orders` — List Orders (All or Filtered by User)
* **Query Parameter (optional):** `?user_id=<int>` to list all orders for a specific user.
* **Success Response (`200 OK`):** JSON array of orders with their `order_items`.
* **Error Response:** `400 Bad Request` if `user_id` query parameter is not an integer.

#### 3. `GET /orders/<int:order_id>` — Get Specific Order with Items & Product Details
* **Success Response (`200 OK`):**
  ```json
  {
    "id": 1,
    "user_id": 1,
    "order_date": "2026-12-16T15:00:00+07:00",
    "status": "pending",
    "total_amount": 1524.98,
    "order_items": [
      {
        "id": 1,
        "category_id": 1,
        "product_name": "iPhone 18 Pro Max Burgundy 2TB",
        "description": "Apple smartphone",
        "price": 1499.99,
        "stock_quantity": 20,
        "created_at": "2026-12-08T16:05:00+07:00"
      }
    ]
  }
  ```
* **Error Response:** `404 Not Found` if order does not exist.

#### 4. `PUT /orders/<int:order_id>` — Update an Order
* **Request Body (`application/json`):** Update `status` (`pending`, `paid`, `processing`, `shipped`, `delivered`, `cancelled`) and/or `product_ids`:
  ```json
  {
    "status": "paid"
  }
  ```
* **Responses:** `200 OK`, `400 Bad Request`, `404 Not Found`.

#### 5. `DELETE /orders/<int:order_id>` — Delete an Order
* **Responses:** `200 OK` (`{"message": "Order deleted successfully"}`), `404 Not Found`.

---

## Testing & Quality Assurance

### 1. Automated Unit/Integration Tests (`pytest`)
Tests in `tests/test_categories.py` cover both happy paths and error cases for all Category CRUD endpoints (`GET` all, `GET` by ID, `POST`, `PUT`, `DELETE`) using an isolated in-memory test database:

```bash
pytest -v
```
*(Or `python -m pytest -v` inside the active virtual environment.)*

### 2. Load Testing (`Locust`)
`locustfile.py` uses `SequentialTaskSet` to simulate a realistic end-to-end user journey:
1. `GET /products`
2. `GET /products/<id>`
3. `POST /orders`
4. `GET /orders/<id>`

1. Make sure the Flask server is running locally (`flask run`) and at least one user (`user_id = 1`) and product exist in `revoshop_db`.
2. Start Locust:
   ```bash
   locust -f locustfile.py --host http://127.0.0.1:5000
   ```
3. Open `http://localhost:8089`, start with **50 users**, then gradually scale up to **200 users** and monitor response times and `0%` failures.

---

## Checkpoint 3 Verification Screenshots

### Postman End-to-End API Requests (`GET`, `POST`, `PUT`, `DELETE`)
### 1. 🧑 User Module
* **`POST /users` - Register a new user (Create New User — `201 Created`):**

  ![Postman POST Request](docs/postman-post-register-new-user-201-ok.png)

* **`POST /auth/login` - User Login (Auth User Login — `200 OK`):**

  ![Postman POST Request](docs/postman-post-user-login-200-ok.png)

### 2. 📦 Product Module
* **`POST /products` - Create a new product (Create New Products — `201 Created`):**

  ![Postman POST Request](docs/postman-post-create-new-products-201-created.png)

* **`GET /products` - List all products (List of Products — `200 OK`):**

  ![Postman POST Request](docs/postman-get-list-all-products-200-ok.png)

* **`GET /products/<id>` - Get a specific products (Products id 6 — `200 OK`):**

  ![Postman POST Request](docs/postman-get-product-id-6-200-ok.png)

* **`PUT /products/<id>` - Update a specific products (Products id 6 — `200 OK`):**

  ![Postman POST Request](docs/postman-put-update-products-6-200-ok.png)

* **`DELETE /products/<id>` - Delete a specific products (Products id 6 — `200 OK`):**

  ![Postman POST Request](docs/postman-delete-product-6-200-ok.png)

### 3. 🗂️ Category Module
* **`POST /categories` - Create a new categories (Create New Category — `201 Created`):**

  ![Postman POST Request](docs/postman-post-create-new-category-201-created.png)

* **`GET /categories` - List all categories (List of Category — `200 OK`):**

  ![Postman POST Request](docs/postman-get-list-all-categories-200-ok.png)

* **`GET /categories/<id>` - Get a specific categories along with its products (categories id 2 — `200 OK`):**

  ![Postman POST Request](docs/postman-get-list-categories-by-id-2-200-ok.png)

* **`PUT /categories/<id>` - Update a specific categories (Categories id 4 — `200 OK`):**

  ![Postman POST Request](docs/postman-put-change-categories-name-id-4-200-ok.png)

* **`DELETE /categories/<id>` - Delete a specific categories (Categories ID 6 — `200 OK`):**

  ![Postman POST Request](docs/postman-delete-categories-by-id-4-200-ok.png)

### 4. 🛒 Order Module
* **`POST /orders` - Place a new order linked to logged-in user (Create New Orders — `201 Created`):**

  ![Postman POST Request](docs/postman-post-new-order-id-1-201-created.png)

* **`GET /orders` - List all orders for current user (List of Orders User ID 1 — `200 OK`):**

  ![Postman POST Request](docs/postman-get-list-orders-user-id-1-200-ok.png)

* **`GET /orders/<id>` - View a specific orders with its order items and product details (Orders ID 6961 — `200 OK`):**

  ![Postman POST Request](docs/postman-get-orders-id-6961-200-ok.png)

* **`DELETE /orders/<id>` - Delete a specific order by id (Order ID 6961 — `200 OK`):**

  ![Postman POST Request](docs/postman-delete-orders-id-6961-200-ok.png)


### 5. pgAdmin Database View (All 5 Tables)
Shows `users`, `categories`, `products`, `orders`, and `order_items` in `revoshop_db`:

![pgAdmin All 5 Tables](docs/pgadmin-all-tables.png)

### 6. Locust Load Test Dashboard (50 → 200 Users)
![Locust Dashboard 200 Users](docs/locust-dashboard.png)


## Author
**Afrian Suprobo**
