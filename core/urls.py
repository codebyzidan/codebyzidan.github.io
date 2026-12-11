"""URL configuration for core public pages."""

from django.urls import path

from core import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('tentang/', views.about, name='about'),
    path('tentang/cv/download/', views.cv_download, name='cv_download'),
]
