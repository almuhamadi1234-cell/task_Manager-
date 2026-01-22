from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def user_permissions_context(request):
    """Add user permissions to template context"""
    context = {}
    
    if request.user.is_authenticated:
        user = request.user
        context['user_role'] = user.role # Keep for now
        context['is_system_admin'] = user.is_system_admin()
        context['is_team_manager'] = user.is_team_manager()
        context['is_regular_user'] = user.is_regular_user()
        
        # New RBAC Permissions for templates
        context['perms'] = {
            'tasks': {
                'view': user.has_permission('view_task'),
                'add': user.has_permission('add_task'),
                'edit': user.has_permission('edit_task'),
                'delete': user.has_permission('delete_task'),
                'approve': user.has_permission('approve_task_status'),
            },
            'users': {
                'view': user.has_permission('view_user'),
                'add': user.has_permission('add_user'),
                'edit': user.has_permission('edit_user'),
                'toggle': user.has_permission('toggle_user_status'),
                'approve': user.has_permission('approve_user_registration'),
            },
            'teams': {
                'view': user.has_permission('view_team'),
                'manage': user.has_permission('manage_team'),
            },
            'system': {
                'manage_roles': user.has_permission('manage_roles'),
            }
        }
        
        # Legacy user_permissions compatibility
        context['user_permissions'] = {
            'can_add': context['perms']['tasks']['add'],
            'can_view': context['perms']['tasks']['view'],
            'can_edit': context['perms']['tasks']['edit'],
            'can_delete': context['perms']['tasks']['delete'],
        }
        
        # Count pending approvals for anyone who can approve them
        if context['perms']['tasks']['approve']:
            from tasks.models import TaskStatusChangeRequest
            if user.is_system_admin():
                context['pending_approvals_count'] = TaskStatusChangeRequest.objects.filter(status='PENDING').count()
            else:
                context['pending_approvals_count'] = TaskStatusChangeRequest.objects.filter(
                    status='PENDING',
                    task__user__team_manager=user
                ).count()
        else:
            context['pending_approvals_count'] = 0
    
    return context
