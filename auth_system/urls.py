from django.urls import path
from . import views
from . import admin_views
from . import business_views 

app_name = 'auth_system'

urlpatterns = [
    path('', views.api_info, name='api-info'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.user_profile, name='profile'),
    path('delete-account/', views.delete_account, name='delete-account'),
    path('permissions/', views.user_permissions, name='user-permissions'),
    
    
    # Административные endpoints
    path('admin/users/', admin_views.admin_user_list, name='admin-user-list'),
    path('admin/users/<int:user_id>/', admin_views.admin_user_detail, name='admin-user-detail'),
    path('admin/roles/', admin_views.admin_role_list, name='admin-role-list'),
    path('admin/roles/<int:role_id>/', admin_views.admin_role_detail, name='admin-role-detail'),
    path('admin/permissions/', admin_views.admin_permission_list, name='admin-permission-list'),
    path('admin/assign-role/', admin_views.admin_assign_user_role, name='admin-assign-role'),
    path('admin/grant-permission/', admin_views.admin_grant_user_permission, name='admin-grant-permission'),
    path('admin/audit-logs/', admin_views.admin_audit_logs, name='admin-audit-logs'),

    path('documents/', business_views.document_list, name='document-list'),
    path('documents/<int:doc_id>/', business_views.document_detail, name='document-detail'),
    path('documents/create/', business_views.document_create, name='document-create'),
    path('reports/', business_views.report_list, name='report-list'),
    path('reports/generate/', business_views.report_generate, name='report-generate'),
    path('billing/', business_views.billing_info, name='billing-info'),
    path('billing/payment/', business_views.billing_payment, name='billing-payment'),
    path('settings/', business_views.settings_list, name='settings-list'),
    path('settings/update/', business_views.settings_update, name='settings-update'),
    path('audit/', business_views.audit_logs, name='audit-logs'),
    path('admin/dashboard/', business_views.admin_dashboard, name='admin-dashboard'),
]