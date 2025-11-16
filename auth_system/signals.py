from django.db.models.signals import post_migrate
from django.dispatch import receiver
from .models import Resource, Permission, Role

@receiver(post_migrate)
def create_initial_data(sender, **kwargs):
    if sender.name == 'auth_system':
        # Создаем базовые ресурсы
        resources_data = [
            ('user_profile', 'User Profile', 'User profile management'),
            ('admin_panel', 'Admin Panel', 'Administrative functions'),
            ('reports', 'Reports', 'Reporting system'),
            ('settings', 'Settings', 'System settings'),
        ]
        
        for resource_type, name, description in resources_data:
            Resource.objects.get_or_create(
                resource_type=resource_type,
                defaults={'name': name, 'description': description}
            )
        
        # Создаем базовые разрешения
        resources = Resource.objects.all()
        actions = ['read', 'write', 'update', 'delete']
        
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
        
        # Создаем роли по умолчанию
        roles_data = [
            ('user', 'Regular user', True, ['user_profile:read', 'user_profile:update']),
            ('admin', 'Administrator', False, ['user_profile:', 'reports:', 'settings:']),
            ('super_admin', 'Super Administrator', False, [':']),  # Все разрешения
        ]
        
        for role_name, description, is_default, permissions_patterns in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={'description': description, 'is_default': is_default}
            )
            
            if created:
                # Назначаем разрешения на основе паттернов
                for pattern in permissions_patterns:
                    if pattern == ':':  # Все разрешения
                        permissions = Permission.objects.all()
                    else:
                        resource_pattern, action_pattern = pattern.split(':')
                        if resource_pattern and action_pattern:
                            permissions = Permission.objects.filter(
                                resource__resource_type__startswith=resource_pattern,
                                action__startswith=action_pattern
                            )
                        elif resource_pattern:
                            permissions = Permission.objects.filter(
                                resource__resource_type__startswith=resource_pattern
                            )
                        else:
                            permissions = Permission.objects.filter(
                                action__startswith=action_pattern
                            )
                    
                    role.permissions.add(*permissions)