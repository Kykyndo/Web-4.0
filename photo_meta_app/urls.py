from django.urls import path
from . import views

app_name = 'photo_meta_app'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_metadata, name='add_metadata'),
    path('upload/', views.upload_file, name='upload_file'),
    path('view/<str:filename>/', views.view_file, name='view_file'),
    path('db/', views.db_list, name='db_list'),
    path('db/search/', views.db_search, name='db_search'),
    path('db/edit/<int:pk>/', views.db_edit, name='db_edit'),
    path('delete/<int:pk>/', views.delete_photo, name='delete_photo'),
]
