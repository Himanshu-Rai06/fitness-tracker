from django import forms

from .models import DailySteps, Profile, Workout


class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ['type', 'duration_seconds']


class StepsForm(forms.ModelForm):
    class Meta:
        model = DailySteps
        fields = ['steps']


class ProfileForm(forms.ModelForm):
    name = forms.CharField(max_length=150, required=False)

    class Meta:
        model = Profile
        fields = ['avatar', 'height_cm', 'weight_kg', 'calorie_goal']
        labels = {'height_cm': 'Height (cm)', 'weight_kg': 'Weight (kg)',
                  'calorie_goal': 'Daily calorie goal'}

class ManualWorkoutForm(forms.ModelForm):
    minutes = forms.IntegerField(min_value=1, max_value=1440)

    class Meta:
        model = Workout
        fields = ['type']