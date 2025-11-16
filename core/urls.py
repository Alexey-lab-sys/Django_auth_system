from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.views.generic import TemplateView
from django.shortcuts import render
from auth_system.views import delete_account_web

def api_root(request):
    """Корневой endpoint API"""
    return JsonResponse({
        'message': 'Django Auth System API',
        'endpoints': {
            'admin': '/admin/',
            'web_interface': '/web/',
            'api_auth': '/api/auth/',
            'register': '/api/auth/register/',
            'login': '/api/auth/login/',
            'logout': '/api/auth/logout/',
            'profile': '/api/auth/profile/',
            'permissions': '/api/auth/permissions/',
        },
        'documentation': 'Visit /web/ for web interface or /api/auth/ for API docs'
    })

def web_interface(request):
    """Главная веб-страница"""
    return render(request, 'auth_system/index.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('auth_system.urls')),  # API endpoints
    path('web/', web_interface, name='web-interface'),  # Веб-интерфейс
    path('web/delete-account/', delete_account_web, name='web-delete-account'),
    path('', api_root, name='root'),  # Корневой URL
]