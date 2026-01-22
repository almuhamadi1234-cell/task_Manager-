from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps
from django.http import HttpResponseForbidden


def require_system_admin(view_func):
    """Decorator to require system admin role"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        if not request.user.is_system_admin():
            messages.error(request, 'هذه الصفحة متاحة فقط لمديري النظام')
            return redirect('dashboard')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def require_team_manager(view_func):
    """Decorator to require team manager role"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        if not (request.user.is_team_manager() or request.user.is_system_admin()):
            messages.error(request, 'هذه الصفحة متاحة فقط لمديري الفرق ومديري النظام')
            return redirect('dashboard')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def require_permission(permission_type):
    """Decorator to check specific permission"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            if not request.user.has_permission(permission_type):
                messages.error(request, f'ليس لديك صلاحية {permission_type}')
                return redirect('dashboard')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def check_task_permission(permission_type):
    """Decorator to check task-specific permissions"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            # System admins and team managers always have access
            if request.user.is_system_admin() or request.user.is_team_manager():
                return view_func(request, *args, **kwargs)
            
            # Check regular user permissions
            # Map short permission types to codename used by `has_permission`
            legacy_to_codename = {
                'add': 'add_task',
                'view': 'view_task',
                'edit': 'edit_task',
                'delete': 'delete_task',
            }
            codename = legacy_to_codename.get(permission_type, permission_type)

            # Allow owners or assignees to access view/edit/delete even if they lack explicit permission
            if permission_type in ('view', 'edit', 'delete'):
                # attempt to get task pk from kwargs or args
                pk = kwargs.get('pk') if 'pk' in kwargs else (args[0] if len(args) > 0 else None)
                if pk is not None:
                    try:
                        from tasks.models import Task
                        task = Task.objects.filter(pk=pk).first()
                        if task and (task.user == request.user or task.assigned_to == request.user):
                            return view_func(request, *args, **kwargs)
                    except Exception:
                        # ignore and continue to permission check
                        pass

            if not request.user.has_permission(codename):
                permission_names = {
                    'add': 'الإضافة',
                    'view': 'العرض',
                    'edit': 'التعديل',
                    'delete': 'الحذف'
                }
                messages.error(request, f'ليس لديك صلاحية {permission_names.get(permission_type, permission_type)}')
                return redirect('dashboard')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
