from django.urls import path
from . import views

app_name = 'ml_engine'

urlpatterns = [
    path('', views.list_models, name='list'),
    path('get_columns/<int:dataset_id>/', views.get_columns, name='get_columns'),
]
