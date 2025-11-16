from .models import AuditLog
from django.utils import timezone

def check_permission(user, resource_type, action, request=None):
    """
    Проверка прав доступа пользователя к ресурсу
    """
    if not user or not user.is_authenticated:
        log_access_attempt(None, 'access_denied', resource_type, 
                         f"Unauthenticated access attempt to {resource_type}.{action}")
        return False, 401
    
    has_access = user.has_access(resource_type, action)
    
    if has_access:
        log_access_attempt(user, 'access_granted', resource_type, 
                         f"Access granted to {resource_type}.{action}")
        return True, 200
    else:
        log_access_attempt(user, 'access_denied', resource_type, 
                         f"Access denied to {resource_type}.{action}")
        return False, 403

def log_access_attempt(user, action, resource_type, description, request=None):
    """
    Логирование попыток доступа
    """
    audit_log = AuditLog(
        user=user,
        action=action,
        resource_type=resource_type,
        description=description
    )
    
    if request:
        audit_log.ip_address = get_client_ip(request)
        audit_log.user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    audit_log.save()

def get_client_ip(request):
    """
    Получение IP адреса клиента
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def user_can_manage_users(user):
    """
    Проверка может ли пользователь управлять другими пользователями
    """
    return user.has_access('admin_panel', 'manage') or user.is_superuser

def user_can_manage_roles(user):
    """
    Проверка может ли пользователь управлять ролями
    """
    return user.has_access('admin_panel', 'manage') or user.is_superuser

def get_user_permissions(user):
    """
    Получить все права пользователя
    """
    if not user or not user.is_authenticated:
        return set()
    
    # Если у пользователя есть метод для получения прав
    if hasattr(user, 'get_all_permissions'):
        return user.get_all_permissions()
    
    # Альтернативный вариант - получить через группы и права
    permissions = set()
    
    # Права пользователя
    if hasattr(user, 'user_permissions'):
        for perm in user.user_permissions.all():
            permissions.add(f"{perm.content_type.app_label}.{perm.codename}")
    
    # Права через группы
    if hasattr(user, 'groups'):
        for group in user.groups.all():
            for perm in group.permissions.all():
                permissions.add(f"{perm.content_type.app_label}.{perm.codename}")
    
    return permissions

def get_user_role(user):
    """
    Получить роль пользователя
    """
    if not user or not user.is_authenticated:
        return None
    
    try:
        from .models import UserRole  # Импорт внутри функции чтобы избежать циклического импорта
        user_role = UserRole.objects.get(user=user)
        return user_role.role.name
    except UserRole.DoesNotExist:
        return None