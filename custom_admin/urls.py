from django.urls import path
from . import views, role_management, permission_management, team_management, rbac_management

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('quick-report/', views.quick_report, name='quick_report'),
    
    # Role Management
    path('users/', role_management.user_list, name='user_list'),
    path('users/create/', role_management.create_user, name='create_user'),
    path('users/<int:user_id>/', role_management.user_detail, name='user_detail'),
    path('users/<int:user_id>/edit-role/', role_management.edit_user_role, name='edit_user_role'),
    path('users/<int:user_id>/toggle-status/', role_management.toggle_user_status, name='toggle_user_status'),
    path('users/<int:user_id>/delete/', role_management.delete_user, name='delete_user'),
    path('users/<int:user_id>/approve/', role_management.approve_user, name='approve_user'),
    path('users/<int:user_id>/reset-password/', role_management.reset_user_password, name='reset_user_password'),
    path('users/bulk-action/', role_management.bulk_user_action, name='bulk_user_action'),
    
    # Permission Management
    path('permissions/', permission_management.manage_permissions, name='manage_permissions'),
    path('permissions/<int:user_id>/edit/', permission_management.edit_user_permissions, name='edit_user_permissions'),
    path('permissions/bulk/', permission_management.bulk_permissions, name='bulk_permissions'),
    
    # Team Management
    path('teams/', team_management.team_list, name='team_list'),
    path('teams/create/', team_management.team_create, name='team_create'),
    path('teams/<int:team_id>/', team_management.team_detail, name='team_detail'),
    path('teams/<int:team_id>/edit/', team_management.team_edit, name='team_edit'),
    path('teams/<int:team_id>/delete/', team_management.team_delete, name='team_delete'),
    path('teams/<int:team_id>/assign-members/', team_management.assign_team_members, name='assign_team_members'),
    # RBAC Management (Real RBAC)
    path('rbac/roles/', rbac_management.role_list, name='role_list'),
    path('rbac/roles/create/', rbac_management.role_create, name='role_create'),
    path('rbac/roles/<int:role_id>/edit/', rbac_management.role_edit, name='role_edit'),
    path('rbac/users/<int:user_id>/roles/', rbac_management.user_roles_edit, name='user_roles_edit'),
]

