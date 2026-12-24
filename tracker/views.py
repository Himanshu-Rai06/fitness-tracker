from django.shortcuts import render


def home(request):
    return render(request, 'tracker/index.html')


def goals(request):
    return render(request, 'tracker/goals.html')


def profile(request):
    return render(request, 'tracker/profile.html')