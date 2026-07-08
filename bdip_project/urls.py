
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('', include('dashboard.urls')),
    path('datasets/', include('datasets.urls')),
    path('processing/', include('processing.urls')),
    path('ml_engine/', include('ml_engine.urls')),
    path('ai_insights/', include('ai_insights.urls')),
]
