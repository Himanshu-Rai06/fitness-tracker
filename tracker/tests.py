from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Workout


class WorkoutTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='test-pass-123')
        self.bob = User.objects.create_user('bob', password='test-pass-123')
        self.workout = Workout.objects.create(
            user=self.alice, type='running', duration_seconds=600, calories=100)

    def test_login_required(self):
        response = self.client.get(reverse('goals'))
        self.assertEqual(response.status_code, 302)

    def test_saving_calculates_calories(self):
        self.client.force_login(self.bob)
        self.client.post(reverse('goals'),
                         {'type': 'walking', 'duration_seconds': 600})
        self.assertEqual(Workout.objects.get(user=self.bob).calories, 40)

    def test_cannot_see_others_workouts(self):
        self.client.force_login(self.bob)
        response = self.client.get(reverse('history'))
        self.assertEqual(len(response.context['page']), 0)

    def test_cannot_delete_others_workouts(self):
        self.client.force_login(self.bob)
        response = self.client.post(
            reverse('delete_workout', args=[self.workout.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Workout.objects.filter(pk=self.workout.pk).exists())

    def test_cannot_edit_others_workouts(self):
        self.client.force_login(self.bob)
        response = self.client.get(
            reverse('edit_workout', args=[self.workout.pk]))
        self.assertEqual(response.status_code, 404)