# Система Разграничения Прав Доступа

## Архитектура системы

### Модели данных:

1. **User** - Пользователь системы
2. **Resource** - Ресурс (объект доступа)
3. **Permission** - Разрешение (действие + ресурс)
4. **Role** - Роль (набор разрешений)
5. **UserRole** - Связь пользователь-роль
6. **UserResourcePermission** - Прямые разрешения пользователя на ресурсы

### Иерархия доступа:

User → UserRole → Role → Permissions
↘ UserResourcePermission → Resource

### Технологии
- **Backend**: Django 4.2+, Django REST Framework
- **База данных**: PostgreSQL / SQLite
- **Аутентификация**: JWT токены
- **Кеширование**: Redis (для перформанса проверок прав)
- **API документация**: Swagger/OpenAPI

### Типы ресурсов:
- `user_profile` - Профиль пользователя
- `admin_panel` - Административная панель  
- `reports` - Отчеты
- `settings` - Настройки системы
- `documents` - Документы
- `billing` - Биллинг и платежи
- `audit_log` - Логи безопасности
- `api_keys` - Ключи API

### Действия (CRUD+):
- `read` - Просмотр
- `create` - Создание
- `update` - Изменение
- `delete` - Удаление
- `manage` - Полное управление
- `export` - Экспорт данных
- `import` - Импорт данных

### Роли по умолчанию:

1. **super_admin** - Полный доступ ко всем ресурсам
2. **admin** - Доступ к админке, отчетам, настройкам
3. **manager** - Управление пользователями, документами
4. **user** - Базовый доступ к профилю
5. **guest** - Только чтение публичных данных

### Правила проверки доступа:

1. Суперпользователь имеет доступ ко всему
2. Проверка прямых разрешений пользователя на ресурс
3. Проверка разрешений через роли пользователя
4. Если доступ не найден - возвращается 403 Forbidden

### API endpoints для администратора:

- `GET /api/auth/admin/users/` - Список пользователей
- `GET/PUT /api/auth/admin/users/{id}/` - Управление пользователем
- `GET /api/auth/admin/roles/` - Список ролей
- `GET/PUT /api/auth/admin/roles/{id}/` - Управление ролью
- `GET /api/auth/admin/permissions/` - Список разрешений
- `POST /api/auth/admin/user-permissions/` - Назначение прав пользователю
- `POST /api/auth/admin/user-roles/` - Назначение ролей пользователю
- `GET /api/auth/admin/audit-logs/` - Логи доступа

### Публичные endpoints:

- `POST /api/auth/register/` - Регистрация пользователя
- `POST /api/auth/login/` - Аутентификация
- `POST /api/auth/check-permission/` - Проверка доступа
- `GET /api/auth/user-permissions/` - Получение прав пользователя

### Настройка окружения

# Установка зависимостей
`pip install -r requirements.txt`

# Применение миграций
`python manage.py migrate`

# Создание стандартных ролей
`python manage.py create_default_roles`
`
# Создание суперпользователя
`python manage.py createsuperuser`

# Запуск сервера
`python manage.py runserver`