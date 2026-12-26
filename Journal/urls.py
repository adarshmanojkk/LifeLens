from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('journal/', views.home, name='home'),
    path('create_entry/', views.create_entry, name='create_entry'),
    path('entry/<int:pk>/', views.entry_detail, name='entry_detail'),
    path('edit_entry/<int:pk>/', views.edit_entry, name='edit_entry'),
    path('delete_entry/<int:pk>/', views.delete_entry, name='delete_entry'),
    path('photo/<int:pk>/', views.view_photo, name='view_photo'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('edit_category/<int:pk>/', views.edit_category, name='edit_category'),
    path('delete_category/<int:pk>/', views.delete_category, name='delete_category'),
    path('contact/', views.contact, name='contact'),
]