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

<<<<<<< HEAD
#

=======
 
>>>>>>> 7df7a5478934e38505ad07510fb806130a81f99b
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
<<<<<<< HEAD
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
=======
>>>>>>> 7df7a5478934e38505ad07510fb806130a81f99b
├── .env                         # Local database credentials (ignored by Git)
├── .env.example                 # Safe environment variable template
├── .gitignore
├── app.py                       # Flask application entry point
├── config.py                    # SQLALCHEMY_DATABASE_URI & app configuration
├── extensions.py                # Shared db & migrate instances
<<<<<<< HEAD
├── queries.sql                  # SQL queries (Checkpoint 1)
├── README.md                    # Project documentation
├── requirements.txt             # Python dependencies
=======
├── models.py                    # SQLAlchemy models (User, Category, Order, Product) & order_items table
├── queries.sql                  # SQL queries (Checkpoint 1)
├── README.md                    # Project documentation
├── requirements.txt             # Python dependencies
├── routes.py                    # Product & User blueprints (/products, /products/<id>, /users/register, /users/<id>)
>>>>>>> 7df7a5478934e38505ad07510fb806130a81f99b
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

### 2. User Registration & Validation (`POST /users/register`)

* **Successful Registration (`201 Created`):**

  ![User Register Success](docs/postman-user-register-201.png)

* **Duplicate Email Validation (`409 Conflict`):**

  ![User Register Duplicate Email](docs/postman-user-register-409.png)

* **User Not Found Handling (`GET /users/999` → `404 Not Found`):**

  ![User Not Found 404](docs/postman-user-404.png)

### 3. Database Migration Verification (`users` with `role` Column)

![pgAdmin Users Role Migration](docs/pgadmin-users-role.png)

### 4. Many-to-Many Relationship Verification (`order_items`)

![pgAdmin Many-to-Many Query](docs/pgadmin-m2m-order-items.png)
<<<<<<< HEAD
### Author
=======


## Author
>>>>>>> 7df7a5478934e38505ad07510fb806130a81f99b
**Afrian Suprobo**
