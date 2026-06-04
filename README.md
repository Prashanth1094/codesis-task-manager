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

## Environment Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd task_manager
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create .env file
Create a `.env` file in the root folder (same level as manage.py):

### 5. Run migrations
```bash
python manage.py migrate
```

### 6. Create a superuser (Admin account)
```bash
python manage.py createsuperuser
```

### 7. Assign superuser to Admin group
```bash
python manage.py shell
```
Paste inside shell:
```python
from django.contrib.auth.models import User, Group
user = User.objects.get(username='your_superuser_name')
group = Group.objects.get(name='Admin')
user.groups.add(group)
exit()
```

### 8. Run tests
```bash
python manage.py test
```

### 9. Start server
```bash
python manage.py runserver
```

---

## Running with Docker

```bash
docker-compose up --build
```

---

## How to Register a User

---

## How to Obtain JWT Tokens (Login)

Response:
```json
{
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## How to Use JWT Token in Requests

Add this header to **every** request after login:

---

## How to Refresh Token

---

## Roles

| Role | Permissions |
|------|------------|
| **Admin** | View, create, update, delete ANY user's tasks. Access /api/admin/users/ |
| **User** | Can only create, view, update, delete their OWN tasks |

### How to assign a role

**Via Django Admin panel:**
Go to `http://127.0.0.1:8000/admin` → Users → click user → Groups → assign Admin or User

**Via Django shell:**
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

> Note: New users registered via `/api/auth/register/` are automatically assigned to the **User** group.

---

## API Endpoints

### Authentication

| Method | URL | Auth Required | Description |
|--------|-----|--------------|-------------|
| POST | `/api/auth/register/` | No | Register new account |
| POST | `/api/auth/login/` | No | Login, returns JWT tokens |
| POST | `/api/auth/refresh/` | No | Get new access token |

### Tasks

| Method | URL | Auth Required | Description |
|--------|-----|--------------|-------------|
| GET | `/api/tasks/` | Yes | List tasks (Admin=all, User=own) |
| POST | `/api/tasks/` | Yes | Create a new task |
| GET | `/api/tasks/<id>/` | Yes | Get one task |
| PUT | `/api/tasks/<id>/` | Yes | Update all fields |
| PATCH | `/api/tasks/<id>/` | Yes | Update some fields |
| DELETE | `/api/tasks/<id>/` | Yes | Delete a task |
| PATCH | `/api/tasks/<id>/complete/` | Yes | Toggle complete/incomplete |

### Admin Only

| Method | URL | Auth Required | Description |
|--------|-----|--------------|-------------|
| GET | `/api/admin/users/` | Admin only | List all users with roles |

---

## Query Parameters (Bonus Filters)