# FastAPI JWT Authentication System

A RESTful backend application built using **Python, FastAPI, and SQLite** with JWT (JSON Web Token) authentication. This project demonstrates user registration, login, secure password hashing, token generation, and protected API endpoints.

## 🚀 Features

- User Registration
- User Login and Authentication
- Secure Password Hashing
- JWT Access Token Generation
- Token-Based Authorization
- Protected API Endpoints
- SQLite Database Integration
- SQLAlchemy ORM
- Interactive API Documentation using Swagger UI

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| FastAPI | REST API Development |
| SQLite | Database |
| SQLAlchemy | Database ORM |
| JWT | Authentication and Authorization |
| Passlib | Password Hashing |
| Uvicorn | ASGI Server |

## 📁 Project Structure

```text
FastAPI-JWT-Authentication/
│
├── main.py
├── database.py
├── models.py
├── auth.py
├── schemas.py
├── requirements.txt
├── README.md
└── app.db
```

*Note: Adjust the file structure according to your actual project.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/fastapi-jwt-authentication.git
```

### 2. Navigate to Project Directory

```bash
cd fastapi-jwt-authentication
```

### 3. Create Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

Windows:

```powershell
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the FastAPI Server

```bash
python -m uvicorn main:app --reload
```

## 🌐 API Documentation

Once the server starts, open:

**Swagger UI:**
http://127.0.0.1:8000/docs

**API Base URL:**
http://127.0.0.1:8000

## 🔐 Authentication Workflow

1. User registers with a username and password.
2. Password is hashed before storing in the SQLite database.
3. User logs in using their credentials.
4. Backend verifies the credentials.
5. JWT access token is generated.
6. Client sends the token to access protected endpoints.
7. Backend validates the token before granting access.

## 🗄️ Database

This project uses SQLite for storing user information. SQLAlchemy ORM handles database operations.

## 🎯 Learning Outcomes

- Building REST APIs using FastAPI.
- Implementing JWT authentication.
- Understanding authentication vs authorization.
- Working with relational databases.
- Using SQLAlchemy ORM.
- Implementing password hashing.
- Testing APIs using Swagger UI.

## 👨‍💻 Author

**Adityavardhan Kakade**

GitHub: https://github.com/Avk07-coder

---

⭐ If you find this project useful, feel free to star the repository!
