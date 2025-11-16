from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from datetime import timedelta
import secrets
from django.conf import settings

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    middle_name = models.CharField(max_length=30, blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name='auth_system_user_set',
        related_query_name='auth_system_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='auth_system_user_set',
        related_query_name='auth_system_user',
    )
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        return self.first_name
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser
    
    def soft_delete(self):
        """Мягкое удаление пользователя"""
        print(f"🔍 SOFT DELETE CALLED for: {self.email}")
        print(f"Before: is_active = {self.is_active}")
        
        self.is_active = False
        self.save()
        
        print(f"After: is_active = {self.is_active}")
        print(f"✅ User {self.email} soft deleted")
    
    def has_access(self, resource_type, action):
        """Проверка доступа пользователя к ресурсу"""
        if self.is_superuser:
            return True
        
        # Проверка прямых разрешений пользователя
        direct_access = UserResourcePermission.objects.filter(
            user=self,
            permission__resource__resource_type=resource_type,
            permission__action=action,
            is_active=True
        ).exists()
        
        if direct_access:
            return True
        
        # Проверка доступа через роли
        role_access = UserRole.objects.filter(
            user=self,
            role__permissions__resource__resource_type=resource_type,
            role__permissions__action=action
        ).exists()
        
        return role_access

class Resource(models.Model):
    RESOURCE_TYPES = [
        ('user_profile', 'User Profile'),
        ('admin_panel', 'Admin Panel'),
        ('reports', 'Reports'),
        ('settings', 'System Settings'),
        ('documents', 'Documents'),
        ('billing', 'Billing'),
        ('audit', 'Audit Logs'),
    ]
    
    name = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.resource_type})"

class Permission(models.Model):
    ACTIONS = [
        ('read', 'Read'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('manage', 'Manage'),
    ]
    
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    action = models.CharField(max_length=10, choices=ACTIONS)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['resource', 'action']
    
    def __str__(self):
        return f"{self.resource.name} - {self.action}"

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, blank=True)
    is_default = models.BooleanField(default=False)
    level = models.IntegerField(default=0)  # Уровень роли (для иерархии)
    
    class Meta:
        ordering = ['-level']
    
    def __str__(self):
        return self.name

class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_roles')
    
    class Meta:
        unique_together = ['user', 'role']

class UserResourcePermission(models.Model):
    """Прямые разрешения пользователя на конкретные ресурсы"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='granted_permissions')
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['user', 'permission']
    
    def is_valid(self):
        if not self.is_active:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True

class Token(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    expires = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        if not self.key:
            self.key = self.generate_key()
        if not self.expires:
            self.expires = timezone.now() + timedelta(days=getattr(settings, 'TOKEN_EXPIRY_DAYS', 30))
        super().save(*args, **kwargs)
    
    def generate_key(self):
        return secrets.token_hex(32)
    
    def is_expired(self):
        return timezone.now() > self.expires
    
    def __str__(self):
        return f"{self.user.email} - {self.key[:10]}..."

class AuditLog(models.Model):
    ACTION_TYPES = [
        ('login', 'User Login'),
        ('logout', 'User Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('access_granted', 'Access Granted'),
        ('access_denied', 'Access Denied'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    resource_type = models.CharField(max_length=20, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.email if self.user else 'System'} - {self.action} - {self.timestamp}"