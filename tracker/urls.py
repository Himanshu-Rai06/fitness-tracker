from django.contrib import admin
from django.urls import path

from tracker import views

urlpatterns = [
    path('', views.home, name='home'),
    path('goals/', views.goals, name='goals'),
    path('profile/', views.profile, name='profile'),
]