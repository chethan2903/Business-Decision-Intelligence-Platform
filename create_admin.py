import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bdip_project.settings')
django.setup()

from users.models import CustomUser

if not CustomUser.objects.filter(username='admin').exists():
    CustomUser.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser created successfully with username: admin and password: admin123")
else:
    print("Superuser already exists.")
