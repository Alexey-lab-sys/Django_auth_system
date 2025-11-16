"""
Mock-модели для демонстрации бизнес-функций
"""

class MockDocument:
    @staticmethod
    def get_all_documents():
        return [
            {'id': 1, 'title': 'Техническая документация', 'author': 'admin@example.com', 'created_at': '2024-03-30'},
            {'id': 2, 'title': 'Финансовый отчет Q1', 'author': 'manager@example.com', 'created_at': '2024-03-29'},
            {'id': 3, 'title': 'Пользовательское соглашение', 'author': 'super@example.com', 'created_at': '2024-03-28'},
        ]
    
    @staticmethod
    def get_document_by_id(doc_id):
        documents = MockDocument.get_all_documents()
        for doc in documents:
            if doc['id'] == doc_id:
                return doc
        return None

class MockReport:
    @staticmethod
    def get_all_reports():
        return [
            {'id': 1, 'name': 'Ежедневный отчет', 'type': 'daily', 'created_at': '2024-03-31'},
            {'id': 2, 'name': 'Анализ пользователей', 'type': 'analytics', 'created_at': '2024-03-30'},
            {'id': 3, 'name': 'Финансовый обзор', 'type': 'financial', 'created_at': '2024-03-29'},
        ]

class MockBilling:
    @staticmethod
    def get_billing_info():
        return {
            'balance': 1500.50,
            'last_payment': 200.00,
            'next_billing_date': '2024-04-15',
            'plan': 'premium',
            'status': 'active'
        }

class MockSettings:
    _settings = {
        'theme': 'dark',
        'language': 'ru',
        'notifications': True,
        'timezone': 'Europe/Moscow'
    }
    
    @staticmethod
    def get_system_settings():
        return MockSettings._settings.copy()
    
    @staticmethod
    def update_setting(key, value):
        if key in MockSettings._settings:
            MockSettings._settings[key] = value
            return {'key': key, 'value': value, 'status': 'updated'}
        return {'key': key, 'value': value, 'status': 'created'}

class MockAudit:
    @staticmethod
    def get_audit_logs():
        return [
            {'id': 1, 'action': 'user_login', 'user': 'user@example.com', 'timestamp': '2024-03-31 10:30:00'},
            {'id': 2, 'action': 'document_view', 'user': 'admin@example.com', 'timestamp': '2024-03-31 10:25:00'},
            {'id': 3, 'action': 'report_generate', 'user': 'super@example.com', 'timestamp': '2024-03-31 10:20:00'},
        ]