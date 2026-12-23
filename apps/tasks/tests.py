from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task

User = get_user_model()


class TaskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="TestPassword123!",
        )

        self.task = Task.objects.create(
            user=self.user,
            title="Test Task",
            description="Test Description",
        )

    def test_task_list_requires_login(self):
        response = self.client.get(reverse("tasks:task_list"))

        self.assertEqual(response.status_code, 302)

    def test_user_sees_only_own_tasks(self):
        Task.objects.create(
            user=self.other_user,
            title="Other User Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_list"))

        self.assertContains(response, "Test Task")
        self.assertNotContains(response, "Other User Task")

    def test_create_task(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(
            reverse("tasks:task_create"),
            {
                "title": "New Task",
                "description": "New Description",
                "due_date": "2026-12-30",
            },
        )

        self.assertRedirects(
            response,
            reverse("tasks:task_list"),
        )

        task = Task.objects.get(title="New Task")

        self.assertEqual(task.user, self.user)
        self.assertEqual(task.due_date, date(2026, 12, 30))

    def test_create_task_requires_title(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(
            reverse("tasks:task_create"),
            {"title": ""},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(user=self.user, title="").exists())

    def test_update_task(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(
            reverse("tasks:task_update", args=[self.task.pk]),
            {
                "title": "Updated Task",
                "description": "Updated Description",
                "due_date": "",
            },
        )

        self.assertRedirects(
            response,
            reverse("tasks:task_list"),
        )

        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "Updated Task")

    def test_user_cannot_update_other_users_task(self):
        other_task = Task.objects.create(
            user=self.other_user,
            title="Private Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_update", args=[other_task.pk]))

        self.assertEqual(response.status_code, 404)

    def test_toggle_task(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(reverse("tasks:task_toggle", args=[self.task.pk]))

        self.assertRedirects(
            response,
            reverse("tasks:task_list"),
        )

        self.task.refresh_from_db()
        self.assertTrue(self.task.is_completed)

    def test_delete_task(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(reverse("tasks:task_delete", args=[self.task.pk]))

        self.assertRedirects(
            response,
            reverse("tasks:task_list"),
        )

        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_user_cannot_delete_other_users_task(self):
        other_task = Task.objects.create(
            user=self.other_user,
            title="Private Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(reverse("tasks:task_delete", args=[other_task.pk]))

        self.assertEqual(response.status_code, 404)

        self.assertTrue(Task.objects.filter(pk=other_task.pk).exists())

    def test_toggle_requires_post(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_toggle", args=[self.task.pk]))

        self.assertEqual(response.status_code, 405)

    def test_filter_pending_tasks(self):
        Task.objects.create(
            user=self.user,
            title="Completed Task",
            is_completed=True,
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_list") + "?status=pending")

        self.assertContains(response, "Test Task")
        self.assertNotContains(response, "Completed Task")

    def test_filter_completed_tasks(self):
        Task.objects.create(
            user=self.user,
            title="Completed Task",
            is_completed=True,
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_list") + "?status=completed")

        self.assertContains(response, "Completed Task")
        self.assertNotContains(response, "Test Task")

    def test_search_tasks_by_title(self):
        Task.objects.create(
            user=self.user,
            title="Python Project",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(
            reverse("tasks:task_list"),
            {"q": "Python"},
        )

        self.assertContains(response, "Python Project")
        self.assertNotContains(response, "Test Task")

    def test_search_tasks_by_description(self):
        Task.objects.create(
            user=self.user,
            title="Another Task",
            description="Learn Django framework",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(
            reverse("tasks:task_list"),
            {"q": "Django"},
        )

        self.assertContains(response, "Another Task")

    def test_task_pagination(self):
        Task.objects.bulk_create(
            [Task(user=self.user, title=f"Task {number}") for number in range(10)]
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(
            reverse("tasks:task_list"),
        )

        self.assertEqual(len(response.context["tasks"]), 8)
        self.assertEqual(response.context["page_obj"].paginator.num_pages, 2)

    def test_user_cannot_edit_another_users_task(self):
        other_user = get_user_model().objects.create_user(
            username="edit_otheruser",
            password="OtherPassword123!",
        )
        other_task = Task.objects.create(
            user=other_user,
            title="Private Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_update", args=[other_task.pk]))

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_toggle_another_users_task(self):
        other_user = get_user_model().objects.create_user(
            username="toggle_otheruser",
            password="OtherPassword123!",
        )
        other_task = Task.objects.create(
            user=other_user,
            title="Private Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(reverse("tasks:task_toggle", args=[other_task.pk]))

        other_task.refresh_from_db()

        self.assertEqual(response.status_code, 404)
        self.assertFalse(other_task.is_completed)

    def test_user_cannot_delete_another_users_task(self):
        other_user = get_user_model().objects.create_user(
            username="delete_otheruser",
            password="OtherPassword123!",
        )
        other_task = Task.objects.create(
            user=other_user,
            title="Private Task",
        )

        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.post(reverse("tasks:task_delete", args=[other_task.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=other_task.pk).exists())

    def test_toggle_task_rejects_get(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_toggle", args=[self.task.pk]))

        self.assertEqual(response.status_code, 405)

    def test_delete_task_rejects_get(self):
        self.client.login(
            username="testuser",
            password="TestPassword123!",
        )

        response = self.client.get(reverse("tasks:task_delete", args=[self.task.pk]))

        self.assertEqual(response.status_code, 405)
