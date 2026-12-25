from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    height_cm = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(50), MaxValueValidator(260)])
    weight_kg = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        validators=[MinValueValidator(20), MaxValueValidator(400)])
    calorie_goal = models.PositiveIntegerField(default=2000, validators=[MinValueValidator(1)])
    avatar = models.ImageField(upload_to='avatars/', blank=True)


class Workout(models.Model):
    TYPES = [(t, t.title()) for t in
             ('walking', 'running', 'cycling', 'weightlifting', 'swimming', 'other')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=TYPES)
    duration_seconds = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(86400)])
    calories = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class DailySteps(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField()
    steps = models.PositiveIntegerField(validators=[MaxValueValidator(200000)])

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'date'], name='one_per_day')]
