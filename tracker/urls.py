from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('goals/', views.goals, name='goals'),
    path('goals/delete/<int:pk>/', views.delete_workout, name='delete_workout'),
    path('profile/', views.profile, name='profile'),
    path('signup/', views.signup, name='signup'),
    path('goals/add/', views.workout_form, name='add_workout'),
    path('goals/edit/<int:pk>/', views.workout_form, name='edit_workout'),
]
