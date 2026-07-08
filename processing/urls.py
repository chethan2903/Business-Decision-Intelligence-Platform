from django.urls import path
from . import views

app_name = 'processing'

urlpatterns = [
    path('', views.list_processing, name='list'),
    path('auto-clean/', views.auto_clean, name='auto_clean'),
]
