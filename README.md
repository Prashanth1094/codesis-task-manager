# Task Manager API

A Django REST API where users can register, log in using JWT tokens,
and manage personal tasks with Role-Based Access Control (Admin and User).

---

## Tech Stack

- Python 3.11
- Django 5.x
- Django REST Framework
- djangorestframework-simplejwt
- SQLite
- Docker

---

## Project Structure

```
task_manager/
├── task_manager/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── tasks/
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── .env
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── manage.py
└── requirements.txt
```

---

## Environment Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd task_manager
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Mac/Linux:
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create .env file

Create a `.env` file in the root folder (same level as manage.py):

```
SECRET_KEY=django-insecure-replace-this-with-a-long-random-string
DEBUG=True
```

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

Enter when prompted:
```
Username: admin
Email: admin@example.com
Password: admin@123
```

### 7. Assign superuser to Admin group

```bash
python manage.py shell
```

Paste inside shell:

```python
from django.contrib.auth.models import User, Group
user = User.objects.get(username='admin')
group = Group.objects.get(name='Admin')
user.groups.add(group)
print("Done!")
exit()
```

### 8. Run tests

```bash
python manage.py test
```

Expected output:
```
................
Ran 16 tests in 1.2s
OK
```

### 9. Start server

```bash
python manage.py runserver
```

API is live at: `http://127.0.0.1:8000`

---

## Running with Docker

```bash
docker-compose up --build
```

---

## How to Register a User

```
POST http://127.0.0.1:8000/api/auth/register/
Content-Type: application/json
```

Request body:
```json
{
    "username": "priya",
    "email": "priya@example.com",
    "password": "password123"
}
```

Response 201 Created:
```json
{
    "id": 1,
    "username": "priya",
    "email": "priya@example.com"
}
```

---

## How to Obtain JWT Tokens (Login)

```
POST http://127.0.0.1:8000/api/auth/login/
Content-Type: application/json
```

Request body:
```json
{
    "username": "priya",
    "password": "password123"
}
```

Response 200 OK:
```json
{
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

- **access token** - use this in every API request (expires in 60 minutes)
- **refresh token** - use this to get a new access token (expires in 1 day)

---

## How to Use JWT Token in Requests

Add this header to every request after login:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Example:
```
GET http://127.0.0.1:8000/api/tasks/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## How to Refresh Token

When access token expires after 60 minutes:

```
POST http://127.0.0.1:8000/api/auth/refresh/
Content-Type: application/json
```

Request body:
```json
{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Response 200 OK:
```json
{
    "access": "new_access_token_here..."
}
```

---

## Roles

| Role | Permissions |
|------|------------|
| **Admin** | View, create, update, delete ANY user's tasks. Access /api/admin/users/ |
| **User** | Can only create, view, update, delete their OWN tasks |

### How to assign a role

**Option 1 - Via Django Admin panel:**

1. Go to `http://127.0.0.1:8000/admin`
2. Login with superuser
3. Click Users
4. Click the user you want
5. Scroll to Groups section
6. Move Admin or User to Chosen groups
7. Click Save

**Option 2 - Via Django shell:**

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User, Group
user = User.objects.get(username='priya')
group = Group.objects.get(name='Admin')
user.groups.add(group)
exit()
```

> Note: New users registered via `/api/auth/register/` are automatically
> assigned to the **User** group.

---

## API Endpoints

### Authentication (No token required)

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/auth/register/` | Register new account |
| POST | `/api/auth/login/` | Login, returns JWT tokens |
| POST | `/api/auth/refresh/` | Get new access token |

### Tasks (Token required)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/tasks/` | List tasks (Admin=all, User=own) |
| POST | `/api/tasks/` | Create a new task |
| GET | `/api/tasks/<id>/` | Get one task |
| PUT | `/api/tasks/<id>/` | Update all fields |
| PATCH | `/api/tasks/<id>/` | Update some fields |
| DELETE | `/api/tasks/<id>/` | Delete a task |
| PATCH | `/api/tasks/<id>/complete/` | Toggle complete/incomplete |

### Admin Only (Admin token required)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/admin/users/` | List all users with roles |

---

## Example Task Request

```
POST http://127.0.0.1:8000/api/tasks/
Authorization: Bearer <your_access_token>
Content-Type: application/json
```

```json
{
    "title": "Finish project report",
    "description": "Complete the Q3 report",
    "priority": "high",
    "due_date": "2025-06-30"
}
```

Response 201 Created:
```json
{
    "id": 1,
    "title": "Finish project report",
    "description": "Complete the Q3 report",
    "status": false,
    "priority": "high",
    "due_date": "2025-06-30",
    "completed_at": null,
    "owner": "priya",
    "created_at": "2025-06-04T10:00:00Z",
    "updated_at": "2025-06-04T10:00:00Z"
}
```

---

## Toggle Task Complete

```
PATCH http://127.0.0.1:8000/api/tasks/1/complete/
Authorization: Bearer <your_access_token>
```

First call - marks complete:
```json
{
    "id": 1,
    "title": "Finish project report",
    "status": true,
    "completed_at": "2025-06-04T14:32:00Z"
}
```

Second call - marks incomplete:
```json
{
    "status": false,
    "completed_at": null
}
```

---

## Admin: Assign Task to Another User

Admin can assign a task to any user using owner_id:

```
POST http://127.0.0.1:8000/api/tasks/
Authorization: Bearer <admin_token>
Content-Type: application/json
```

```json
{
    "title": "Fix database issue",
    "description": "Check DB connection",
    "priority": "high",
    "due_date": "2025-06-20",
    "owner_id": 2
}
```

---

## Query Parameters (Bonus Filters)

```
# Filter by completion status
GET /api/tasks/?status=true
GET /api/tasks/?status=false

# Filter by priority
GET /api/tasks/?priority=high
GET /api/tasks/?priority=medium
GET /api/tasks/?priority=low

# Search by title or description
GET /api/tasks/?search=report

# Sort by due date earliest first
GET /api/tasks/?ordering=due_date

# Sort by due date latest first
GET /api/tasks/?ordering=-due_date

# Admin only: filter tasks by owner
GET /api/tasks/?owner=priya

# Combine multiple filters
GET /api/tasks/?priority=high&status=false&ordering=due_date
```

---

## Bonus Features Implemented

- Pagination - 10 tasks per page
- Filter by status, priority, owner
- Search by title and description
- Sort by due date
- completed_at timestamp when task is marked done
- priority field - low, medium, high
- Admin can assign tasks to other users
- Unit tests - Model, Authentication, RBAC
- Docker support - Dockerfile and docker-compose.yml
- Environment variables using python-decouple
- Auto-creates Admin and User groups on migrate