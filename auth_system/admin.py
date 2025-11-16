from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Resource, Permission, Role, UserRole, Token

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('email', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'middle_name')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'resource_type', 'description')
    list_filter = ('resource_type',)
    search_fields = ('name', 'description')

@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'resource', 'action', 'description')
    list_filter = ('resource', 'action')
    search_fields = ('name', 'description')

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'is_default')
    list_filter = ('is_default',)
    filter_horizontal = ('permissions',)
    search_fields = ('name', 'description')

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'assigned_at')
    list_filter = ('role', 'assigned_at')
    search_fields = ('user__email', 'role__name')

@admin.register(Token)
class TokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'key_short', 'created', 'expires', 'is_active')
    list_filter = ('is_active', 'created', 'expires')
    search_fields = ('user__email', 'key')
    readonly_fields = ('key', 'created')
    
    def key_short(self, obj):
        return f"{obj.key[:15]}..." if obj.key else "None"
    key_short.short_description = 'Token Key'