from django.urls import path

from . import together, views

urlpatterns = [
    path('', views.home, name='home'),
    path('goals/', views.goals, name='goals'),
    path('goals/add/', views.workout_form, name='add_workout'),
    path('goals/edit/<int:pk>/', views.workout_form, name='edit_workout'),
    path('goals/delete/<int:pk>/', views.delete_workout, name='delete_workout'),
    path('history/', views.history, name='history'),
    path('together/', together.together, name='together'),
    path('profile/', views.profile, name='profile'),
    path('signup/', views.signup, name='signup'),
]
