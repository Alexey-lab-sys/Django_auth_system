"""
Mock-views бизнес-приложения для демонстрации системы прав доступа
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .decorators import permission_required
from .mock_models import MockDocument, MockReport, MockBilling, MockSettings, MockAudit

@api_view(['GET'])
@permission_required('documents', 'read')
def document_list(request):
    """
    Получение списка документов
    Требует права: documents:read
    """
    print("📄 DOCUMENT LIST CALLED")
    print(f"User: {request.user.email}")
    
    documents = MockDocument.get_all_documents()
    return Response({
        'message': 'Список документов',
        'count': len(documents),
        'documents': documents
    })

@api_view(['GET'])
@permission_required('documents', 'read')
def document_detail(request, doc_id):
    """
    Получение деталей документа
    Требует права: documents:read
    """
    print(f"📄 DOCUMENT DETAIL CALLED - ID: {doc_id}")
    print(f"User: {request.user.email}")
    
    document = MockDocument.get_document_by_id(doc_id)
    if not document:
        return Response(
            {'error': 'Документ не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    return Response({
        'message': f'Документ #{doc_id}',
        'document': document
    })

@api_view(['POST'])
@permission_required('documents', 'create')
def document_create(request):
    """
    Создание нового документа
    Требует права: documents:create
    """
    print("📄 DOCUMENT CREATE CALLED")
    print(f"User: {request.user.email}")
    print(f"Data: {request.data}")
    
    # Mock-создание документа
    new_doc = {
        'id': 999,
        'title': request.data.get('title', 'Новый документ'),
        'author': request.user.email,
        'content': request.data.get('content', ''),
        'created_at': '2024-03-31'
    }
    
    return Response({
        'message': 'Документ успешно создан',
        'document': new_doc
    }, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_required('reports', 'read')
def report_list(request):
    """
    Получение списка отчетов
    Требует права: reports:read
    """
    print("📊 REPORT LIST CALLED")
    print(f"User: {request.user.email}")
    
    reports = MockReport.get_all_reports()
    return Response({
        'message': 'Список отчетов',
        'count': len(reports),
        'reports': reports
    })

@api_view(['POST'])
@permission_required('reports', 'create')
def report_generate(request):
    """
    Генерация нового отчета
    Требует права: reports:create
    """
    print("📊 REPORT GENERATE CALLED")
    print(f"User: {request.user.email}")
    print(f"Report type: {request.data.get('type')}")
    
    # Mock-генерация отчета
    new_report = {
        'id': 999,
        'name': f'Отчет {request.data.get("type", "custom")}',
        'type': request.data.get('type', 'custom'),
        'data': 'Сгенерированные данные отчета...',
        'generated_by': request.user.email,
        'generated_at': '2024-03-31'
    }
    
    return Response({
        'message': 'Отчет успешно сгенерирован',
        'report': new_report
    }, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_required('billing', 'read')
def billing_info(request):
    """
    Получение информации о биллинге
    Требует права: billing:read
    """
    print("💰 BILLING INFO CALLED")
    print(f"User: {request.user.email}")
    
    billing_data = MockBilling.get_billing_info()
    return Response({
        'message': 'Информация о биллинге',
        'billing': billing_data
    })

@api_view(['POST'])
@permission_required('billing', 'create')
def billing_payment(request):
    """
    Создание платежа
    Требует права: billing:create
    """
    print("💰 BILLING PAYMENT CALLED")
    print(f"User: {request.user.email}")
    print(f"Payment amount: {request.data.get('amount')}")
    
    # Mock-платеж
    payment = {
        'id': 999,
        'amount': request.data.get('amount', 0),
        'status': 'completed',
        'transaction_id': 'txn_123456789',
        'date': '2024-03-31'
    }
    
    return Response({
        'message': 'Платеж успешно обработан',
        'payment': payment
    })

@api_view(['GET'])
@permission_required('settings', 'read')
def settings_list(request):
    """
    Получение настроек системы
    Требует права: settings:read
    """
    print("⚙️ SETTINGS LIST CALLED")
    print(f"User: {request.user.email}")
    
    settings_data = MockSettings.get_system_settings()
    return Response({
        'message': 'Настройки системы',
        'settings': settings_data
    })

@api_view(['PUT'])
@permission_required('settings', 'update')
def settings_update(request):
    """
    Обновление настроек системы
    Требует права: settings:update
    """
    print("⚙️ SETTINGS UPDATE CALLED")
    print(f"User: {request.user.email}")
    print(f"Update data: {request.data}")
    
    # Mock-обновление настроек
    key = request.data.get('key')
    value = request.data.get('value')
    
    if not key or not value:
        return Response(
            {'error': 'Ключ и значение обязательны'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    result = MockSettings.update_setting(key, value)
    
    return Response({
        'message': 'Настройка обновлена',
        'result': result
    })

@api_view(['GET'])
@permission_required('audit', 'read')
def audit_logs(request):
    """
    Получение логов аудита
    Требует права: audit:read
    """
    print("📋 AUDIT LOGS CALLED")
    print(f"User: {request.user.email}")
    
    logs = MockAudit.get_audit_logs()
    return Response({
        'message': 'Логи аудита',
        'count': len(logs),
        'logs': logs
    })

@api_view(['GET'])
@permission_required('admin_panel', 'read')
def admin_dashboard(request):
    """
    Административная панель
    Требует права: admin_panel:read
    """
    print("🏠 ADMIN DASHBOARD CALLED")
    print(f"User: {request.user.email}")
    
    dashboard_data = {
        'users_count': 150,
        'documents_count': 245,
        'reports_count': 32,
        'storage_used': '2.5 GB',
        'system_health': 'optimal',
        'recent_activity': [
            {'action': 'user_login', 'user': 'user1@example.com', 'time': '5 минут назад'},
            {'action': 'document_created', 'user': 'user2@example.com', 'time': '10 минут назад'},
            {'action': 'report_generated', 'user': 'manager@example.com', 'time': '15 минут назад'},
        ]
    }
    
    return Response({
        'message': 'Административная панель',
        'dashboard': dashboard_data
    })