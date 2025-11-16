from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from auth_system.models import Resource, Permission, Role, UserRole

User = get_user_model()

class Command(BaseCommand):
    help = 'Create test data for permission system with business resources'
    
    def handle(self, *args, **options):
        self.stdout.write('Creating test data with business resources...')
        
        # Создаем ресурсы для бизнес-функций
        business_resources = [
            ('documents', 'Documents', 'Document management system'),
            ('reports', 'Reports', 'Reporting system'),
            ('billing', 'Billing', 'Billing and payments'),
            ('settings', 'System Settings', 'System configuration'),
            ('audit', 'Audit Logs', 'Audit and logging system'),
            ('admin_panel', 'Admin Panel', 'Administrative functions'),
        ]
        
        for resource_type, name, description in business_resources:
            Resource.objects.get_or_create(
                resource_type=resource_type,
                defaults={'name': name, 'description': description}
            )
        
        # Создаем разрешения для каждого ресурса
        resources = Resource.objects.all()
        actions = ['read', 'create', 'update', 'delete', 'manage']
        
        for resource in resources:
            for action in actions:
                Permission.objects.get_or_create(
                    resource=resource,
                    action=action,
                    defaults={
                        'name': f'{resource.name} {action}',
                        'description': f'Permission to {action} {resource.name}'
                    }
                )
        
        # Обновляем роли с бизнес-разрешениями
        roles_data = [
            ('super_admin', 'Super Administrator', 100, False, [':']),  # Все разрешения
            
            ('admin', 'Administrator', 90, False, [
                'admin_panel:', 'reports:', 'settings:', 'audit:', 'documents:manage'
            ]),
            
            ('manager', 'Manager', 80, False, [
                'documents:', 'reports:read', 'reports:create', 'audit:read'
            ]),
            
            ('user', 'Regular User', 50, True, [
                'documents:read', 'documents:create', 'billing:read'
            ]),
            
            ('guest', 'Guest', 10, False, ['documents:read']),
            
            ('accountant', 'Accountant', 70, False, [
                'billing:', 'reports:read', 'reports:create'
            ]),
        ]
        
        for role_name, description, level, is_default, permissions_patterns in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={
                    'description': description,
                    'level': level,
                    'is_default': is_default
                }
            )
            
            if created or role_name in ['manager', 'accountant']:  # Обновляем или создаем новые роли
                # Очищаем старые разрешения
                role.permissions.clear()
                
                # Назначаем новые разрешения
                permissions_to_add = []
                for pattern in permissions_patterns:
                    if pattern == ':':  # Все разрешения
                        permissions_to_add.extend(Permission.objects.all())
                    else:
                        resource_pattern, action_pattern = pattern.split(':')
                        if resource_pattern and action_pattern:
                            perms = Permission.objects.filter(
                                resource__resource_type__startswith=resource_pattern,
                                action__startswith=action_pattern
                            )
                            permissions_to_add.extend(perms)
                
                role.permissions.add(*set(permissions_to_add))
                self.stdout.write(
                    self.style.SUCCESS(f'Role {role_name} configured with {len(permissions_to_add)} permissions')
                )
        
        # Создаем тестовых пользователей с разными ролями
        users_data = [
            ('super@example.com', 'Super', 'Admin', 'super123', 'super_admin'),
            ('admin@example.com', 'Admin', 'User', 'admin123', 'admin'),
            ('manager@example.com', 'Manager', 'User', 'manager123', 'manager'),
            ('accountant@example.com', 'Accountant', 'User', 'accountant123', 'accountant'),
            ('user@example.com', 'Regular', 'User', 'user123', 'user'),
            ('guest@example.com', 'Guest', 'User', 'guest123', 'guest'),
        ]
        
        for email, first_name, last_name, password, role_name in users_data:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name
                }
            )
            
            if created:
                user.set_password(password)
                user.save()
                
                # Назначаем роль
                role = Role.objects.get(name=role_name)
                UserRole.objects.create(user=user, role=role)
                
                self.stdout.write(
                    self.style.SUCCESS(f'Created user: {email} with role: {role_name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created business test data!')
        )