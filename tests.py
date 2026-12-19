from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Task


User = get_user_model()


class TaskAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="Strong-Passphrase-742!")
        self.other_user = User.objects.create_user(
            username="bob",
            password="Another-Strong-Passphrase-863!",
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.list_url = reverse("api-task-list")

    def test_requires_authentication(self):
        self.client.credentials()

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 401)

    def test_task_crud_is_limited_to_authenticated_owner(self):
        create_response = self.client.post(
            self.list_url,
            {"title": "Write API tests", "note": "Cover ownership", "priority": "high"},
            format="json",
        )

        self.assertEqual(create_response.status_code, 201)
        task_id = create_response.data["id"]
        task = Task.objects.get(pk=task_id)
        self.assertEqual(task.user, self.user)

        other_task = Task.objects.create(user=self.other_user, title="Private task")
        list_response = self.client.get(self.list_url)
        self.assertEqual(list_response.status_code, 200)
        self.assertEqual([item["id"] for item in list_response.data], [task_id])

        detail_url = reverse("api-task-detail", args=[task_id])
        update_response = self.client.put(
            detail_url,
            {
                "title": "Updated API tests",
                "note": "Full replacement",
                "completed": True,
                "due_date": None,
                "priority": "medium",
            },
            format="json",
        )
        self.assertEqual(update_response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.title, "Updated API tests")
        self.assertTrue(task.completed)

        self.assertEqual(
            self.client.get(reverse("api-task-detail", args=[other_task.pk])).status_code,
            404,
        )
        self.assertEqual(self.client.delete(detail_url).status_code, 204)
        self.assertFalse(Task.objects.filter(pk=task_id).exists())

    def test_invalid_task_fields_return_validation_errors(self):
        response = self.client.post(
            self.list_url,
            {"title": "", "priority": "urgent"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("title", response.data)
        self.assertIn("priority", response.data)


class TokenAuthenticationAPITests(APITestCase):
    def test_register_login_and_logout(self):
        register_response = self.client.post(
            reverse("api-register"),
            {
                "username": "new-user",
                "email": "new@example.com",
                "password": "Strong-Passphrase-742!",
            },
            format="json",
        )

        self.assertEqual(register_response.status_code, 201)
        self.assertEqual(register_response.data["user"]["username"], "new-user")
        token = register_response.data["token"]
        self.assertTrue(Token.objects.filter(key=token).exists())

        login_response = self.client.post(
            reverse("api-login"),
            {"username": "new-user", "password": "Strong-Passphrase-742!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(login_response.data["token"], token)

        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        logout_response = self.client.post(reverse("api-logout"))
        self.assertEqual(logout_response.status_code, 204)
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.assertEqual(self.client.get(reverse("api-task-list")).status_code, 401)

    def test_invalid_login_and_registration_are_rejected(self):
        invalid_login = self.client.post(
            reverse("api-login"),
            {"username": "missing", "password": "incorrect"},
            format="json",
        )
        self.assertEqual(invalid_login.status_code, 400)

        invalid_registration = self.client.post(
            reverse("api-register"),
            {"username": "short-password", "password": "short"},
            format="json",
        )
        self.assertEqual(invalid_registration.status_code, 400)
        self.assertIn("password", invalid_registration.data)
