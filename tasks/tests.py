from django.test import TestCase
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient
from rest_framework import status
from .models import Task


def make_group(name):
    group, _ = Group.objects.get_or_create(name=name)
    return group


# ── 1. MODEL TESTS ────────────────────────────────────────────
class TaskModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='password123'
        )

    def test_task_creation(self):
        task = Task.objects.create(title='Learn Django', owner=self.user)
        self.assertEqual(task.title, 'Learn Django')
        self.assertFalse(task.status)

    def test_default_priority_is_medium(self):
        task = Task.objects.create(title='Test', owner=self.user)
        self.assertEqual(task.priority, 'medium')

    def test_completed_at_is_null_by_default(self):
        task = Task.objects.create(title='Test', owner=self.user)
        self.assertIsNone(task.completed_at)

    def test_str_representation(self):
        task = Task.objects.create(title='My Task', owner=self.user)
        self.assertEqual(str(task), 'My Task (testuser)')


# ── 2. AUTHENTICATION TESTS ───────────────────────────────────
class AuthTest(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_register_user(self):
        r = self.client.post('/api/auth/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123',
        })
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('password', r.data)

    def test_register_duplicate_username_fails(self):
        User.objects.create_user(username='existing', password='pass1234')
        r = self.client.post('/api/auth/register/', {
            'username': 'existing',
            'password': 'password123',
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_tokens(self):
        User.objects.create_user(username='u', password='pass1234')
        r = self.client.post('/api/auth/login/', {
            'username': 'u', 'password': 'pass1234'
        })
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn('access', r.data)
        self.assertIn('refresh', r.data)

    def test_wrong_password_fails(self):
        User.objects.create_user(username='u2', password='right')
        r = self.client.post('/api/auth/login/', {
            'username': 'u2', 'password': 'wrong'
        })
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_no_token_returns_401(self):
        r = self.client.get('/api/tasks/')
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        User.objects.create_user(username='u3', password='pass1234')
        login = self.client.post('/api/auth/login/', {
            'username': 'u3', 'password': 'pass1234'
        })
        r = self.client.post('/api/auth/refresh/', {
            'refresh': login.data['refresh']
        })
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn('access', r.data)


# ── 3. RBAC(Role-based access control) TESTS ─────────────────────────────────────────────
class RBACTest(TestCase):

    def setUp(self):
        self.client = APIClient()

        admin_group = make_group('Admin')
        make_group('User')

        self.admin = User.objects.create_user(username='admin', password='pass1234')
        self.admin.groups.add(admin_group)

        self.user1 = User.objects.create_user(username='user1', password='pass1234')
        self.user2 = User.objects.create_user(username='user2', password='pass1234')

        self.u1_task = Task.objects.create(title='User1 Task', owner=self.user1)
        self.u2_task = Task.objects.create(title='User2 Task', owner=self.user2)

        def token(u):
            return self.client.post('/api/auth/login/', {
                'username': u, 'password': 'pass1234'
            }).data['access']

        self.admin_token = token('admin')
        self.u1_token    = token('user1')
        self.u2_token    = token('user2')

    def auth(self, t):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {t}')

    def test_admin_sees_all_tasks(self):
        self.auth(self.admin_token)
        r = self.client.get('/api/tasks/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data['count'], 2)

    def test_user_sees_only_own_tasks(self):
        self.auth(self.u1_token)
        r = self.client.get('/api/tasks/')
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(r.data['results'][0]['owner'], 'user1')

    def test_user_cannot_access_others_task(self):
        self.auth(self.u1_token)
        r = self.client.get(f'/api/tasks/{self.u2_task.id}/')
        self.assertIn(r.status_code, [403, 404])

    def test_admin_can_access_any_task(self):
        self.auth(self.admin_token)
        r = self.client.get(f'/api/tasks/{self.u1_task.id}/')
        self.assertEqual(r.status_code, 200)

    def test_user_blocked_from_admin_endpoint(self):
        self.auth(self.u1_token)
        r = self.client.get('/api/admin/users/')
        self.assertEqual(r.status_code, 403)

    def test_admin_can_access_user_list(self):
        self.auth(self.admin_token)
        r = self.client.get('/api/admin/users/')
        self.assertEqual(r.status_code, 200)

    def test_toggle_complete_own_task(self):
        self.auth(self.u1_token)
        r = self.client.patch(f'/api/tasks/{self.u1_task.id}/complete/')
        self.assertTrue(r.data['status'])
        self.assertIsNotNone(r.data['completed_at'])

    def test_user_cannot_toggle_others_task(self):
        self.auth(self.u1_token)
        r = self.client.patch(f'/api/tasks/{self.u2_task.id}/complete/')
        self.assertIn(r.status_code, [403, 404])