"""URL configuration for portfolio pages."""

from django.urls import path

from portfolio import views

app_name = 'portfolio'

urlpatterns = [
    path('', views.project_list, name='list'),
    path('<slug:slug>/', views.project_detail, name='detail'),
]
