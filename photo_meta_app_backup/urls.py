from django.urls import path
from . import views

app_name = 'photo_meta_app'

urlpatterns = [
        path('upload_raw/', views.upload_raw, name='upload_raw'),
        path('view_raw/<str:filename>/', views.view_raw, name='view_raw'),
        path('ajax/search_all/', views.ajax_search_all, name='ajax_search_all'),
    path('', views.index, name='index'),
    path('add/', views.add_metadata, name='add_metadata'),
    path('upload/', views.upload_file, name='upload_file'),
    path('view/<str:filename>/', views.view_file, name='view_file'),
]
