# Multi-Tenant SaaS Subscription Manager

A multi-tenant subscription management system where each company gets its own isolated PostgreSQL database. Company owners manage plans, users, subscriptions, and billing through a React dashboard.

---

## Project Overview

| Layer | Description |
|-------|-------------|
| **Platform** | Super admin (Django superuser) manages all companies via `/admin/` or `/superadmin/` API |
| **Tenant** | Each company has a dedicated Postgres DB (`tenant_acme_corp`, etc.) |
| **Owner** | Registers via API, gets JWT, manages plans/users/subs/billing |
| **Isolation** | JWT carries `company_id` → `TenantDBRouter` routes queries to the correct tenant DB |

```
saas_main (default DB)     →  Company registry only
tenant_acme_corp           →  users, plans, subscriptions, billing for Acme
tenant_beta_inc            →  same models, separate data for Beta
```

---

## Tech Stack

| Area | Technologies |
|------|----------------|
| **Backend** | Python, Django 5+, Django REST Framework |
| **Auth** | djangorestframework-simplejwt (JWT + refresh rotation) |
| **Database** | PostgreSQL (split DB per tenant) |
| **Config** | django-environ, split settings (`base`, `dev`, `prod`) |
| **CORS** | django-cors-headers |
| **Frontend** | React 19, Vite, React Router, Axios, Recharts |

---

## Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL (user needs `CREATEDB` privilege for tenant provisioning)
- Postman (optional, for API testing)

---

## Step-by-Step Setup

### 1. Clone and enter project

```bash
cd MultiTenantSaas
```

### 2. Backend virtual environment

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r backend/requirements.txt
```

### 3. Configure environment

```bash
cd backend
copy .env.example .env         # Windows
# cp .env.example .env         # macOS/Linux
```

Edit `backend/.env` with your Postgres credentials (see [ENV variables](#environment-variables) below).

### 4. Create main database and migrate

```bash
python manage.py setup_db
```

### 5. (Optional) Load demo data

```bash
python manage.py seed_mock_data
```

Creates **Acme Corp** with plans, users, subscriptions, and sample billing logs.

### 6. Create platform super admin

```bash
python manage.py createsuperuser
```

Used for Django admin (`/admin/`) and superadmin API (`/superadmin/`).

### 7. Start backend

```bash
python manage.py runserver
```

API base URL: `http://127.0.0.1:8000`

### 8. Start frontend

```bash
cd ../frontend
npm install
npm run dev
```

UI: `http://localhost:5173`

---

## Backend Run Instructions

```bash
cd backend
venv\Scripts\activate
python manage.py runserver
```

| Command | Purpose |
|---------|---------|
| `python manage.py setup_db` | Create `saas_main` DB + run migrations |
| `python manage.py seed_mock_data` | Load Acme Corp demo tenant |
| `python manage.py createsuperuser` | Platform super admin |
| `python manage.py migrate` | Run migrations only (DB must exist) |

---

## Frontend Run Instructions

```bash
cd frontend
npm install
npm run dev
```

Vite proxies API calls to `http://127.0.0.1:8000`.

**Demo owner login (after seed):**

| Field | Value |
|-------|-------|
| Company | `Acme Corp` |
| Email | `owner@acme.com` |
| Password | `password123` |

---

## Environment Variables

File: `backend/.env`

| Variable | Example | Description |
|----------|---------|-------------|
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` | Which settings file to load |
| `SECRET_KEY` | `your-secret-key` | Django secret — change in production |
| `DEBUG` | `True` | `True` for dev, `False` for prod |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated allowed hosts |
| `DB_NAME` | `saas_main` | Main registry database name |
| `DB_USER` | `postgres` | Postgres username |
| `DB_PASSWORD` | `yourpassword` | Postgres password |
| `DB_HOST` | `localhost` | Postgres host |
| `DB_PORT` | `5432` | Postgres port |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | React dev server origin |

> Tenant databases are **not** listed in `.env`. They are created automatically on company registration and named like `tenant_acme_corp`.

---

## API Endpoints

### Public (no token)

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/auth/register` | Register company + owner |
| POST | `/auth/login` | Login, returns JWT |
| POST | `/auth/refresh` | Refresh access token |

### Company owner (JWT required)

Header: `Authorization: Bearer <access_token>`

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/plans/` | List plans |
| POST | `/plans/` | Create plan |
| DELETE | `/plans/<id>/` | Delete plan |
| GET | `/users/` | List users |
| POST | `/users/` | Add user |
| GET | `/subscriptions/` | List subscriptions |
| POST | `/subscriptions/` | Assign plan to user |
| POST | `/billing/run-cycle/` | Run billing cycle |
| GET | `/billing/logs/` | Collection history |
| GET | `/dashboard/` | Analytics summary |

### Super admin (Django superuser)

Create with `python manage.py createsuperuser`.

**React UI:** `http://localhost:5173/superadmin/login`  
**Django admin:** `http://127.0.0.1:8000/admin/`

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/superadmin/login/` | Admin login (returns JWT) |
| GET | `/superadmin/dashboard/` | Platform stats + company list |
| GET | `/superadmin/companies/` | List all companies |
| POST | `/superadmin/companies/` | Create company + tenant DB |
| DELETE | `/superadmin/companies/<id>/` | Delete company + drop tenant DB |

---

## How Billing Cycle Works

`POST /billing/run-cycle/` processes all **active** subscriptions in the tenant DB:

1. If `end_date` is in the past → mark subscription **expired**
2. If already collected today → count as **already_collected** (no duplicate charge)
3. Otherwise → create a **success** billing log with the plan amount

**Response example:**

```json
{
  "billed": 2,
  "already_collected": 0,
  "expired": 0
}
```

**Typical flow in Postman:**

1. Login as owner → copy `tokens.access`
2. Create plans and assign subscriptions
3. `POST /billing/run-cycle/` with Bearer token
4. `GET /billing/logs/` to see collected payments
5. Run cycle again same day → `already_collected` increments, no new duplicate logs

---

## Postman Testing Guide

### Setup

1. Create a Postman environment variable `base_url` = `http://127.0.0.1:8000`
2. After login, set `access_token` from the response
3. For owner endpoints, add header: `Authorization: Bearer {{access_token}}`

---

### 1. Auth

**Register — new company**

```
POST {{base_url}}/auth/register
Content-Type: application/json
```

```json
{
  "company_name": "Gamma LLC",
  "email": "owner@gamma.com",
  "password": "password123"
}
```

**Login — Acme Corp (seed data)**

```
POST {{base_url}}/auth/login
```

```json
{
  "company_name": "Acme Corp",
  "email": "owner@acme.com",
  "password": "password123"
}
```

**Login — invalid (wrong company)**

```json
{
  "company_name": "Wrong Corp",
  "email": "owner@acme.com",
  "password": "password123"
}
```

**Refresh token**

```
POST {{base_url}}/auth/refresh
```

```json
{
  "refresh": "<paste refresh token from login>"
}
```

---

### 2. Plans (owner token required)

**List plans**

```
GET {{base_url}}/plans/
Authorization: Bearer {{access_token}}
```

**Create plan — valid**

```
POST {{base_url}}/plans/
```

```json
{
  "name": "Starter",
  "price": "19.99",
  "billing_interval": "monthly"
}
```

**Create plan — validation error (empty name)**

```json
{
  "name": "   ",
  "price": "9.99",
  "billing_interval": "monthly"
}
```

**Create plan — validation error (negative price)**

```json
{
  "name": "Bad Plan",
  "price": "-5.00",
  "billing_interval": "monthly"
}
```

**Delete plan**

```
DELETE {{base_url}}/plans/1/
Authorization: Bearer {{access_token}}
```

---

### 3. Users (owner token required)

**List users**

```
GET {{base_url}}/users/
```

**Add user — valid**

```
POST {{base_url}}/users/
```

```json
{
  "email": "dev@acme.com",
  "password": "password123"
}
```

**Add user — validation error (short password)**

```json
{
  "email": "bad@acme.com",
  "password": "123"
}
```

**Add user — duplicate email**

```json
{
  "email": "alice@acme.com",
  "password": "password123"
}
```

---

### 4. Subscriptions (owner token required)

**List subscriptions**

```
GET {{base_url}}/subscriptions/
```

**Assign plan — valid**

```json
{
  "user_id": 2,
  "plan_id": 1,
  "start_date": "2026-06-01",
  "end_date": "2026-12-31"
}
```

**Assign plan — invalid dates**

```json
{
  "user_id": 2,
  "plan_id": 1,
  "start_date": "2026-12-31",
  "end_date": "2026-06-01"
}
```

**Assign plan — user not found**

```json
{
  "user_id": 9999,
  "plan_id": 1,
  "start_date": "2026-06-01",
  "end_date": "2026-12-31"
}
```

**Assign plan — duplicate active subscription**

```json
{
  "user_id": 2,
  "plan_id": 2,
  "start_date": "2026-07-01",
  "end_date": "2027-01-01"
}
```

*(Returns error if user 2 already has an active subscription.)*

---

### 5. Billing (owner token required)

**Run billing cycle**

```
POST {{base_url}}/billing/run-cycle/
Authorization: Bearer {{access_token}}
```

No body required.

**Get billing logs**

```
GET {{base_url}}/billing/logs/
```

---

### 6. Dashboard (owner token required)

```
GET {{base_url}}/dashboard/
Authorization: Bearer {{access_token}}
```

**Sample response:**

```json
{
  "total_users": 4,
  "active_subscriptions": 2,
  "expired_subscriptions": 1,
  "total_revenue": "69.97",
  "plan_distribution": [
    { "plan_name": "Pro", "count": 1 },
    { "plan_name": "Basic", "count": 1 }
  ],
  "subscription_status": [
    { "status": "active", "count": 2 },
    { "status": "expired", "count": 1 }
  ],
  "revenue_trend": [
    { "month": "Jun 2026", "revenue": 69.97 }
  ],
  "billing_activity": [
    { "date": "2026-06-27", "success": 2, "skipped": 0 }
  ]
}
```

---

### 7. Super admin

**Login (get JWT)**

```
POST {{base_url}}/superadmin/login/
```

```json
{
  "username": "admin",
  "password": "your-superuser-password"
}
```

Use `Authorization: Bearer <access_token>` for endpoints below.

**Dashboard**

```
GET {{base_url}}/superadmin/dashboard/
```

**List companies**

```
GET {{base_url}}/superadmin/companies/
```

**Create company (name only)**

```json
{
  "name": "Delta Co"
}
```

**Create company with owner**

```json
{
  "name": "Epsilon Inc",
  "owner_email": "owner@epsilon.com",
  "owner_password": "password123"
}
```

**Delete company**

```
DELETE {{base_url}}/superadmin/companies/2/
```

---

## Project Structure

```
MultiTenantSaas/
├── backend/
│   ├── config/settings/     # base, dev, prod
│   ├── core/                # router, middleware, JWT auth, permissions
│   ├── tenants/             # Company model, superadmin, DB provisioning
│   ├── auth_app/            # register, login
│   ├── users_app/           # company users
│   ├── plans/
│   ├── subscriptions/
│   ├── billing/
│   ├── dashboard/
│   └── manage.py
└── frontend/
    └── src/                 # React pages + API client
```

---

## Validation Rules (summary)

| Field | Rule |
|-------|------|
| Plan name | Required, non-empty |
| Plan price | Must be > 0 |
| Subscription dates | `end_date` must be after `start_date`, not in past |
| Subscription user | Must exist in company, no duplicate active sub |
| User email | Required, unique per company |
| User password | Min 8 characters |
| Register/Login | Company name, email, password required |

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `database "saas_main" does not exist` | Run `python manage.py setup_db` |
| `connection 'tenant_1' doesn't exist` | Restart Django after registering companies |
| Django admin unstyled | Ensure `DEBUG=True`, restart server, hard refresh |
| React blank page | Run `npm run dev` on port 5173, not 8000 |
| 401 on owner APIs | Login first, set `Authorization: Bearer <token>` |
| Company not found on login | Match company name (case-insensitive), e.g. `Acme Corp` |
