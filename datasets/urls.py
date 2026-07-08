from django.urls import path
from . import views

app_name = 'datasets'

urlpatterns = [
    path('', views.list_datasets, name='list'),
    path('upload/', views.upload_dataset, name='upload'),
    path('<int:pk>/delete/', views.delete_dataset, name='delete'),
]
