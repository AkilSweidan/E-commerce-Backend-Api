# E-Commerce Backend API

A RESTful E-Commerce Backend API built with Python, FastAPI, SQLModel, and PostgreSQL.

This project is focused on developing the backend infrastructure of an e-commerce platform, with user authentication, role-based authorization, product management, categories, and shopping cart functionality.

## 🛠️ Tech Stack

- **Python 3.13+** – Programming language.
- **FastAPI** – REST API framework.
- **SQLModel** – ORM and data validation.
- **PostgreSQL** – Relational database.
- **Psycopg 3** – PostgreSQL database driver.
- **PyJWT** – JWT authentication.
- **pwdlib (Argon2)** – Password hashing.
- **python-dotenv** – Environment variable management.
- **uv** – Dependency and project management.

## ✨ Features

### User Management
- User registration.
- User login.
- JWT-based authentication.
- Retrieve authenticated user information.
- Retrieve users by username.
- Password changing.
- Secure password hashing.

### Role-Based Authorization
- User roles stored in the database.
- Protected endpoints.
- Seller and administrator permissions.
- Access control for seller-owned resources.

### Product Management
- Product creation and management.
- Product prices and stock management.
- Product categorization.
- Seller ownership through foreign keys.

### Category Management
- Create and manage product categories.
- Associate categories with sellers.
- Protect categories associated with existing products.

### Shopping Cart
- User-associated shopping carts.
- Add products to cart items.
- Track product quantities.
- Relational database structure connecting carts and products.

## 🗄️ Database Structure

The application uses PostgreSQL and SQLModel to manage its relational database.

Current database models:

| Model | Description |
|---|---|
| Users | Stores user information, credentials, and roles. |
| Categories | Stores product categories and their creators. |
| Products | Stores product details, prices, stock, and ownership. |
| Carts | Represents shopping carts belonging to users. |
| CartItems | Connects products to carts and tracks quantities. |

## 📂 Project Structure

```text
E-commerce-Backend-Api/
│
├── src/
│   └── e_commerce/
│       ├── database/
│       │   ├── connection.py
│       │   └── schema.py
│       │
│       └── ...
│
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/AkilSweidan/E-commerce-Backend-Api.git

cd E-commerce-Backend-Api
```

### 2. Install dependencies

Make sure Python 3.13+ and uv are installed.

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/ecommerce_db
```

Replace the credentials with your PostgreSQL database configuration.

### 4. Run the application

```bash
uv run fastapi dev <path-to-your-app>
```

### 5. API Documentation

Once the server is running, access the interactive API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 🔒 Security

- Passwords are hashed using Argon2.
- JWT tokens are used for authentication.
- Protected endpoints require authentication.
- Role-based authorization restricts access to specific operations.
- Seller ownership is represented through database relationships.

## 👨‍💻 Author

**Akil Sweidan**

- GitHub: [AkilSweidan](https://github.com/AkilSweidan)
- LinkedIn: [Akil Sweidan](https://www.linkedin.com/in/akil-sweidan-aa2185458/)

---

This project is part of my journey in backend development, focusing on REST APIs, relational databases, authentication, and building real-world applications.