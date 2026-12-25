from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

User = settings.AUTH_USER_MODEL


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    height_cm = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(50), MaxValueValidator(260)])
    weight_kg = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True,
        validators=[MinValueValidator(20), MaxValueValidator(400)])
    calorie_goal = models.PositiveIntegerField(default=2000, validators=[MinValueValidator(1)])
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    code = models.CharField(max_length=12, blank=True)
    share_calories = models.BooleanField(default=False)
    share_minutes = models.BooleanField(default=False)
    share_steps = models.BooleanField(default=False)


class Workout(models.Model):
    TYPES = [(t, t.title()) for t in
             ('walking', 'running', 'cycling', 'weightlifting', 'swimming', 'other')]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=TYPES)
    duration_seconds = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(86400)])
    calories = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class DailySteps(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    steps = models.PositiveIntegerField(validators=[MaxValueValidator(200000)])

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'date'], name='one_per_day')]


class Buddy(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='+')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='+')
    accepted = models.BooleanField(default=False)
