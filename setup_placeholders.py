import os

apps = ['dashboard', 'datasets', 'processing', 'ml_engine', 'ai_insights']
views_content = {
    'dashboard': 'from django.shortcuts import render\nfrom django.contrib.auth.decorators import login_required\n\n@login_required\ndef index(request):\n    return render(request, "dashboard/index.html")\n',
    'datasets': 'from django.shortcuts import render\nfrom django.contrib.auth.decorators import login_required\n\n@login_required\ndef list_datasets(request):\n    return render(request, "datasets/list.html")\n',
    'processing': 'from django.shortcuts import render\nfrom django.contrib.auth.decorators import login_required\n\n@login_required\ndef list_processing(request):\n    return render(request, "processing/list.html")\n',
    'ml_engine': 'from django.shortcuts import render\nfrom django.contrib.auth.decorators import login_required\n\n@login_required\ndef list_models(request):\n    return render(request, "ml_engine/list.html")\n',
    'ai_insights': 'from django.shortcuts import render\nfrom django.contrib.auth.decorators import login_required\n\n@login_required\ndef chat(request):\n    return render(request, "ai_insights/chat.html")\n',
}

urls_content = {
    'dashboard': "from django.urls import path\nfrom . import views\n\napp_name = 'dashboard'\nurlpatterns = [\n    path('', views.index, name='index'),\n]\n",
    'datasets': "from django.urls import path\nfrom . import views\n\napp_name = 'datasets'\nurlpatterns = [\n    path('', views.list_datasets, name='list'),\n]\n",
    'processing': "from django.urls import path\nfrom . import views\n\napp_name = 'processing'\nurlpatterns = [\n    path('', views.list_processing, name='list'),\n]\n",
    'ml_engine': "from django.urls import path\nfrom . import views\n\napp_name = 'ml_engine'\nurlpatterns = [\n    path('', views.list_models, name='list'),\n]\n",
    'ai_insights': "from django.urls import path\nfrom . import views\n\napp_name = 'ai_insights'\nurlpatterns = [\n    path('', views.chat, name='chat'),\n]\n",
}

templates_content = {
    'dashboard': '{% extends "base.html" %}\n{% block content %}\n<h2>Dashboard</h2>\n<p>Dashboard coming soon</p>\n{% endblock %}',
    'datasets': '{% extends "base.html" %}\n{% block content %}\n<h2>Datasets</h2>\n<p>Datasets management coming soon</p>\n{% endblock %}',
    'processing': '{% extends "base.html" %}\n{% block content %}\n<h2>Data Cleaning</h2>\n<p>Data cleaning coming soon</p>\n{% endblock %}',
    'ml_engine': '{% extends "base.html" %}\n{% block content %}\n<h2>ML Engine</h2>\n<p>ML models coming soon</p>\n{% endblock %}',
    'ai_insights': '{% extends "base.html" %}\n{% block content %}\n<h2>AI Assistant</h2>\n<p>AI Chat coming soon</p>\n{% endblock %}',
}

template_filenames = {
    'dashboard': 'index.html',
    'datasets': 'list.html',
    'processing': 'list.html',
    'ml_engine': 'list.html',
    'ai_insights': 'chat.html',
}

for app in apps:
    with open(f'{app}/views.py', 'w') as f:
        f.write(views_content[app])
    with open(f'{app}/urls.py', 'w') as f:
        f.write(urls_content[app])
    
    template_dir = f'templates/{app}'
    os.makedirs(template_dir, exist_ok=True)
    with open(f'{template_dir}/{template_filenames[app]}', 'w') as f:
        f.write(templates_content[app])

with open('bdip_project/urls.py', 'w') as f:
    f.write('''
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
''')

print("Placeholders created successfully.")
