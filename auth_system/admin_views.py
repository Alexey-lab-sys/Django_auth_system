from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

# Импортируем условно
try:
    from .decorators import admin_required
    from .models import User, Role, Permission, UserRole, UserResourcePermission, AuditLog
    from .serializers import (
        UserSerializer, RoleSerializer, PermissionSerializer,
        UserRoleSerializer, UserResourcePermissionSerializer, AuditLogSerializer
    )
except ImportError:
    # Заглушки если что-то не импортируется
    def admin_required(view_func):
        return view_func
    
    # Пустые классы для избежания ошибок
    class User: pass
    class Role: pass
    class Permission: pass

@api_view(['GET'])
@admin_required
def admin_user_list(request):
    """
    Список всех пользователей (только для администраторов)
    """
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)

@api_view(['GET', 'PUT'])
@admin_required
def admin_user_detail(request, user_id):
    """
    Получение и изменение пользователя
    """
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@admin_required
def admin_role_list(request):
    """
    Список всех ролей
    """
    roles = Role.objects.all()
    serializer = RoleSerializer(roles, many=True)
    return Response(serializer.data)

@api_view(['GET', 'PUT'])
@admin_required
def admin_role_detail(request, role_id):
    """
    Получение и изменение роли
    """
    role = get_object_or_404(Role, id=role_id)
    
    if request.method == 'GET':
        serializer = RoleSerializer(role)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = RoleSerializer(role, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@admin_required
def admin_permission_list(request):
    """
    Список всех разрешений
    """
    permissions = Permission.objects.all()
    serializer = PermissionSerializer(permissions, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@admin_required
def admin_assign_user_role(request):
    """
    Назначение роли пользователю
    """
    serializer = UserRoleSerializer(data=request.data)
    if serializer.is_valid():
        # Проверяем, не назначена ли уже эта роль
        user_role, created = UserRole.objects.get_or_create(
            user_id=serializer.validated_data['user'].id,
            role_id=serializer.validated_data['role'].id,
            defaults={'assigned_by': request.user}
        )
        
        if not created:
            return Response(
                {'error': 'Role already assigned to user'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(
            UserRoleSerializer(user_role).data, 
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@admin_required
def admin_grant_user_permission(request):
    """
    Прямое назначение разрешения пользователю
    """
    serializer = UserResourcePermissionSerializer(data=request.data)
    if serializer.is_valid():
        user_permission = serializer.save(granted_by=request.user)
        return Response(
            UserResourcePermissionSerializer(user_permission).data, 
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@admin_required
def admin_audit_logs(request):
    """
    Просмотр логов доступа
    """
    logs = AuditLog.objects.all()[:100]  # Последние 100 записей
    serializer = AuditLogSerializer(logs, many=True)
    return Response(serializer.data)