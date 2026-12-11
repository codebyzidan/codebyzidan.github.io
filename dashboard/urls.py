"""URL configuration for Custom Admin Dashboard."""

from django.urls import path

from dashboard import views

app_name = 'dashboard'

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # Overview
    path('', views.index, name='index'),
    # Portfolio & Gallery
    path('portfolio/', views.project_list, name='project_list'),
    path('portfolio/tambah/', views.project_create, name='project_create'),
    path('portfolio/<int:pk>/edit/', views.project_edit, name='project_edit'),
    path('portfolio/<int:pk>/hapus/', views.project_delete, name='project_delete'),
    path(
        'portfolio/<int:project_pk>/galeri/<int:image_pk>/update/',
        views.project_image_update,
        name='project_image_update',
    ),
    path(
        'portfolio/<int:project_pk>/galeri/<int:image_pk>/hapus/',
        views.project_image_delete,
        name='project_image_delete',
    ),
    path('portfolio/quick-tech-stack/', views.quick_tech_stack, name='quick_tech_stack'),
    # Categories & Tech Stack
    path('taxonomies/', views.taxonomy_list, name='taxonomy_list'),
    path('taxonomies/kategori/simpan/', views.category_save, name='category_save'),
    path('taxonomies/kategori/<int:pk>/hapus/', views.category_delete, name='category_delete'),
    path('taxonomies/tech/simpan/', views.tech_save, name='tech_save'),
    path('taxonomies/tech/<int:pk>/hapus/', views.tech_delete, name='tech_delete'),
    # Profile, Photo, CV & Experiences
    path('profile/', views.profile_edit, name='profile_edit'),
    path('profile/pengalaman/simpan/', views.experience_save, name='experience_save'),
    path('profile/pengalaman/<int:pk>/hapus/', views.experience_delete, name='experience_delete'),
    # Services
    path('services/', views.service_list, name='service_list'),
    path('services/simpan/', views.service_save, name='service_save'),
    path('services/<int:pk>/hapus/', views.service_delete, name='service_delete'),
    # FAQ
    path('faq/', views.faq_list, name='faq_list'),
    path('faq/simpan/', views.faq_save, name='faq_save'),
    path('faq/<int:pk>/hapus/', views.faq_delete, name='faq_delete'),
    # Site Settings & WhatsApp
    path('settings/', views.settings_edit, name='settings_edit'),
]
