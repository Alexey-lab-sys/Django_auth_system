from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Token, Role, Permission, Resource, UserRole, UserResourcePermission, AuditLog
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer,
    UserSerializer, RoleSerializer, PermissionSerializer, ResourceSerializer,
    UserRoleSerializer, UserResourcePermissionSerializer, AuditLogSerializer
)
from .decorators import permission_required
from .utils import get_client_ip, user_can_manage_users, user_can_manage_roles, get_user_permissions, get_user_role
import json

User = get_user_model()

print("🚀 auth_system/views.py LOADED!")

@api_view(['GET'])
@permission_classes([AllowAny])
def api_info(request):
    """
    API information endpoint
    """
    return Response({
        'name': 'Auth System API',
        'version': '1.0.0',
        'description': 'Django REST Framework Authentication System with Role-Based Permissions'
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def user_login(request):
    """
    User login endpoint
    """
    print("🔑 LOGIN ENDPOINT CALLED")
    print(f"Request data: {request.data}")
    
    serializer = UserLoginSerializer(data=request.data)
    
    if serializer.is_valid():
        print("✅ Login serializer validation PASSED")
        user = serializer.validated_data['user']
        
        # Get user role
        try:
            user_role = UserRole.objects.get(user=user)
            role_name = user_role.role.name
        except UserRole.DoesNotExist:
            role_name = 'Unknown'
        
        print(f"User: {user.email}, Role: {role_name}")
        
        # Get or create token
        token, created = Token.objects.get_or_create(user=user)
        
        # Log the login action
        AuditLog.objects.create(
            user=user,
            action='login',
            resource_type='auth',
            description=f'User logged in from {get_client_ip(request)}'
        )
        
        return Response({
            'token': token.key,
            'user_id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': role_name,
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)
    
    else:
        print("❌ Login serializer validation FAILED")
        print(f"Login validation errors: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def user_logout(request):
    """
    User logout endpoint
    """
    print("🚪 LOGOUT ENDPOINT CALLED")
    
    if request.user.is_authenticated:
        # Delete the token
        Token.objects.filter(user=request.user).delete()
        
        # Log the logout action
        AuditLog.objects.create(
            user=request.user,
            action='logout',
            resource_type='auth',
            description=f'User logged out from {get_client_ip(request)}'
        )
    
    return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    User registration endpoint
    """
    print("🎯 REGISTER ENDPOINT CALLED")
    print(f"Method: {request.method}")
    print(f"Content-Type: {request.content_type}")
    print(f"Request data type: {type(request.data)}")
    print(f"Request data: {request.data}")
    print("=" * 50)
    
    serializer = UserRegistrationSerializer(data=request.data)
    
    if serializer.is_valid():
        print("✅ Serializer validation PASSED")
        user = serializer.save()
        
        # Log the registration action
        AuditLog.objects.create(
            user=user,
            action='register', 
            resource_type='auth',
            description=f'User registered from {get_client_ip(request)}'
        )
        
        return Response({
            'message': 'User registered successfully',
            'user_id': user.id,
            'email': user.email
        }, status=status.HTTP_201_CREATED)
    
    else:
        print("❌ Serializer validation FAILED")
        print(f"Validation errors: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """
    Get or update user profile
    """
    if request.method == 'GET':
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Profile updated successfully'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_permissions(request):
    """
    Get current user permissions
    """
    permissions = get_user_permissions(request.user)
    return Response({
        'permissions': list(permissions),
        'role': get_user_role(request.user)
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def delete_account(request):
    """
    Delete user account
    """
    user = request.user
    user_email = user.email
    
    # Log the account deletion
    AuditLog.objects.create(
        user=user,
        action='delete_account',
        resource_type='auth',
        description=f'User deleted account from {get_client_ip(request)}'
    )
    
    # Delete the user
    user.delete()
    
    return Response({
        'message': f'Account {user_email} deleted successfully'
    }, status=status.HTTP_200_OK)

# Web views for template rendering
def delete_account_web(request):
    """
    Web page for account deletion
    """
    from django.shortcuts import render
    return render(request, 'auth_system/delete_account.html')
