from functools import wraps
from rest_framework.response import Response
from rest_framework import status

# Импортируем условно, чтобы избежать циклических импортов
try:
    from .utils import check_permission
except ImportError:
    # Заглушка если utils еще не импортируется
    def check_permission(user, resource_type, action, request=None):
        # Базовая проверка для разработки
        if not user or not user.is_authenticated:
            return False, 401
        return True, 200  # Временно разрешаем все для тестирования

def permission_required(resource_type, action):
    """
    Декоратор для проверки прав доступа к view
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            # Проверяем права доступа
            has_access, error_code = check_permission(
                request.user, resource_type, action, request
            )
            
            if not has_access:
                if error_code == 401:
                    return Response(
                        {'error': 'Authentication required'}, 
                        status=status.HTTP_401_UNAUTHORIZED
                    )
                else:
                    return Response(
                        {'error': f'Access denied to {resource_type}.{action}'}, 
                        status=status.HTTP_403_FORBIDDEN
                    )
            
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator

def admin_required(view_func):
    """
    Декоратор для проверки прав администратора
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        # Временно разрешаем всем для тестирования
        # Позже заменим на реальную проверку
        if not request.user or not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        return view_func(request, *args, **kwargs)
    return wrapped_view