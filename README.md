# 🏭 Warehouse Inventory Management System

A backend-focused ERP-style application for managing products, warehouses, and inventory operations. Built with **Django 5.2** and **Django REST Framework**.

## Features

- **JWT Authentication** — Secure token-based authentication with access/refresh tokens
- **Role-Based Access Control** — Three roles: Admin, Manager, and Inventory Staff
- **Product & Category Management** — CRUD operations for master product data
- **Multi-Warehouse Support** — Manage inventory across multiple warehouse locations
- **Real-Time Inventory Tracking** — Stock levels automatically updated on every transaction
- **Stock Transactions** — Stock-In, Stock-Out, and Stock Adjustments with concurrency safety
- **Immutable Transaction Ledger** — Complete history of all inventory movements
- **Audit Trail** — Records who changed what and when across the entire system
- **Dashboard API** — Aggregated metrics, low-stock alerts, and warehouse summaries
- **API Documentation** — Interactive Swagger UI and ReDoc

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Django 5.2, Django REST Framework 3.17 |
| Authentication | djangorestframework-simplejwt (JWT) |
| API Docs | drf-spectacular (OpenAPI 3.0) |
| Filtering | django-filter |
| Database | SQLite (dev) / PostgreSQL (prod) |

## Quick Start

### 1. Create Virtual Environment

```bash
py -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # Linux/Mac
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Seed Sample Data

```bash
python manage.py seed_data
```

This creates:
- 3 users (admin, manager, staff)
- 5 categories, 15 products, 3 warehouses
- Sample inventory transactions with low-stock scenarios

### 5. Start Development Server

```bash
python manage.py runserver
```

## API Documentation

Once the server is running, access:

- **Swagger UI**: http://127.0.0.1:8000/api/docs/
- **ReDoc**: http://127.0.0.1:8000/api/redoc/
- **OpenAPI Schema**: http://127.0.0.1:8000/api/schema/

## API Endpoints

### Authentication
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| POST | `/api/auth/register/` | Admin | Register new user |
| POST | `/api/auth/login/` | Public | Get JWT tokens |
| POST | `/api/auth/token/refresh/` | Public | Refresh access token |
| GET/PATCH | `/api/auth/profile/` | Authenticated | User profile |
| GET | `/api/auth/users/` | Admin | List all users |
| PUT | `/api/auth/change-password/` | Authenticated | Change password |

### Products & Categories
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET/POST | `/api/products/categories/` | Read: Staff, Write: Manager+ | Categories |
| GET/PUT/PATCH/DELETE | `/api/products/categories/{id}/` | Read: Staff, Write: Manager+ | Category detail |
| GET/POST | `/api/products/products/` | Read: Staff, Write: Manager+ | Products |
| GET/PUT/PATCH/DELETE | `/api/products/products/{id}/` | Read: Staff, Write: Manager+ | Product detail |

### Warehouses
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET/POST | `/api/warehouses/` | Read: Staff, Write: Admin | Warehouses |
| GET/PUT/PATCH/DELETE | `/api/warehouses/{id}/` | Read: Staff, Write: Admin | Warehouse detail |

### Inventory
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/api/inventory/` | Staff | List inventory items |
| GET | `/api/inventory/{id}/` | Staff | Inventory item detail |
| GET | `/api/inventory/low-stock/` | Manager+ | Low-stock items |

### Transactions
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/api/transactions/` | Staff | List transactions |
| POST | `/api/transactions/` | Staff | Create transaction |
| GET | `/api/transactions/{id}/` | Staff | Transaction detail |

### Audit Trail
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/api/audit/` | Manager+ | List audit logs |
| GET | `/api/audit/{id}/` | Manager+ | Audit log detail |

### Dashboard
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/api/dashboard/` | Manager+ | Dashboard metrics |

## Default Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@warehouse.com | admin123 |
| Manager | manager@warehouse.com | manager123 |
| Staff | staff@warehouse.com | staff123 |

## Project Structure

```
warehouse_ims/
├── config/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/            # User auth & roles
├── products/            # Products & categories
├── warehouses/          # Warehouse management
├── inventory/           # Stock tracking
├── transactions/        # Stock in/out/adjust
├── audit/               # Audit trail
├── dashboard/           # Metrics & reports
├── manage.py
├── requirements.txt
└── README.md
```

## Role Permissions

| Action | Admin | Manager | Staff |
|--------|-------|---------|-------|
| Register Users | ✅ | ❌ | ❌ |
| Manage Warehouses | ✅ | Read Only | Read Only |
| Manage Products/Categories | ✅ | ✅ | Read Only |
| Perform Transactions | ✅ | ✅ | ✅ |
| View Inventory | ✅ | ✅ | ✅ |
| View Low Stock | ✅ | ✅ | ❌ |
| View Dashboard | ✅ | ✅ | ❌ |
| View Audit Logs | ✅ | ✅ | ❌ |

## License

This project is for educational and demonstration purposes.
