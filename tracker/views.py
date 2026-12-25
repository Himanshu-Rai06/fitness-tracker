from datetime import timedelta

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .forms import ManualWorkoutForm, ProfileForm, StepsForm, WorkoutForm
from .models import DailySteps, Profile, Workout


def today_workouts(user):
    return Workout.objects.filter(user=user, created_at__date=timezone.localdate())


def week(user):
    today = timezone.localdate()
    days = [today - timedelta(days=n) for n in range(6, -1, -1)]
    totals = [Workout.objects.filter(user=user, created_at__date=d)
              .aggregate(t=Sum('calories'))['t'] or 0 for d in days]
    top = max(totals) or 1
    return [{'day': d.strftime('%a'), 'cal': c, 'height': c * 100 // top}
            for d, c in zip(days, totals)]


def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect('profile')
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def home(request):
    today = timezone.localdate()
    row = DailySteps.objects.filter(user=request.user, date=today).first()
    form = StepsForm(request.POST or None)
    if form.is_valid():
        DailySteps.objects.update_or_create(
            user=request.user, date=today, defaults=form.cleaned_data)
        return redirect('home')
    workouts = today_workouts(request.user)
    return render(request, 'tracker/index.html', {
        'steps': row.steps if row else 0,
        'calories': workouts.aggregate(t=Sum('calories'))['t'] or 0,
        'minutes': sum(services.minutes(w.duration_seconds) for w in workouts),
        'week': week(request.user),
        'form': form,
    })


@login_required
def goals(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = WorkoutForm(request.POST or None)
    if form.is_valid():
        workout = form.save(commit=False)
        workout.user = request.user
        workout.calories = services.calories(workout.type, workout.duration_seconds)
        workout.save()
        return redirect('goals')
    burned = today_workouts(request.user).aggregate(t=Sum('calories'))['t'] or 0
    return render(request, 'tracker/goals.html', {
        'burned': burned,
        'goal': profile.calorie_goal,
        'percent': min(100, burned * 100 // profile.calorie_goal),
        'week': week(request.user),
        'types': Workout.TYPES,
    })


@login_required
def history(request):
    pages = Paginator(Workout.objects.filter(user=request.user), 8)
    return render(request, 'tracker/history.html',
                  {'page': pages.get_page(request.GET.get('page'))})


@login_required
@require_POST
def delete_workout(request, pk):
    get_object_or_404(Workout, pk=pk, user=request.user).delete()
    return redirect('history')


@login_required
def profile(request):
    obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=obj,
                       initial={'name': request.user.first_name})
    if form.is_valid():
        form.save()
        request.user.first_name = form.cleaned_data['name']
        request.user.save(update_fields=['first_name'])
        return redirect('profile')
    saved = Profile.objects.get(pk=obj.pk)
    return render(request, 'tracker/profile.html', {
        'form': form, 'avatar': saved.avatar,
        'bmi': services.bmi(saved.height_cm, saved.weight_kg)})


@login_required
def workout_form(request, pk=None):
    if pk:
        workout = get_object_or_404(Workout, pk=pk, user=request.user)
        initial = {'minutes': services.minutes(workout.duration_seconds)}
    else:
        workout = Workout(user=request.user)
        initial = {}
    form = ManualWorkoutForm(request.POST or None, instance=workout, initial=initial)
    if form.is_valid():
        workout = form.save(commit=False)
        workout.duration_seconds = form.cleaned_data['minutes'] * 60
        workout.calories = services.calories(workout.type, workout.duration_seconds)
        workout.save()
        return redirect('history')
    return render(request, 'tracker/workout_form.html', {'form': form, 'editing': pk})
