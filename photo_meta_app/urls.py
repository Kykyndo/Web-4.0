from django.urls import path
from . import views
app_name = 'photo_meta_app'
urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_metadata, name='add_metadata'),
    path('ajax/search/', views.ajax_search, name='ajax_search'),
    path('edit/<int:pk>/', views.edit_record, name='edit_record'),
    path('delete/<int:pk>/', views.delete_record, name='delete_record'),
]
