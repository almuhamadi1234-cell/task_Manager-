from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from accounts.decorators import require_system_admin
from accounts.permissions import UserPermission

User = get_user_model()


@require_system_admin
def manage_permissions(request):
    """List all users and their permissions"""
    users = User.objects.filter(role='REGULAR_USER')
    
    # Get or create permissions for each regular user
    users_with_permissions = []
    for user in users:
        perm, created = UserPermission.objects.get_or_create(user=user)
        users_with_permissions.append({
            'user': user,
            'permission': perm
        })
    
    context = {
        'users_with_permissions': users_with_permissions
    }
    return render(request, 'custom_admin/permissions/manage_permissions.html', context)


@require_system_admin
def edit_user_permissions(request, user_id):
    """Edit specific user permissions"""
    user = get_object_or_404(User, pk=user_id, role='REGULAR_USER')
    permission, created = UserPermission.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        permission.can_add = request.POST.get('can_add') == 'on'
        permission.can_view = request.POST.get('can_view') == 'on'
        permission.can_edit = request.POST.get('can_edit') == 'on'
        permission.can_delete = request.POST.get('can_delete') == 'on'
        permission.save()
        
        messages.success(request, f'تم تحديث صلاحيات {user.get_full_name()} بنجاح')
        return redirect('manage_permissions')
    
    context = {
        'user': user,
        'permission': permission
    }
    return render(request, 'custom_admin/permissions/edit_user_permissions.html', context)


@require_system_admin
def bulk_permissions(request):
    """Apply permissions to multiple users at once"""
    if request.method == 'POST':
        user_ids = request.POST.getlist('user_ids')
        can_add = request.POST.get('can_add') == 'on'
        can_view = request.POST.get('can_view') == 'on'
        can_edit = request.POST.get('can_edit') == 'on'
        can_delete = request.POST.get('can_delete') == 'on'
        
        updated_count = 0
        for user_id in user_ids:
            try:
                user = User.objects.get(pk=user_id, role='REGULAR_USER')
                permission, created = UserPermission.objects.get_or_create(user=user)
                permission.can_add = can_add
                permission.can_view = can_view
                permission.can_edit = can_edit
                permission.can_delete = can_delete
                permission.save()
                updated_count += 1
            except User.DoesNotExist:
                continue
        
        messages.success(request, f'تم تحديث صلاحيات {updated_count} مستخدم')
        return redirect('manage_permissions')
    
    users = User.objects.filter(role='REGULAR_USER')
    return render(request, 'custom_admin/permissions/bulk_permissions.html', {'users': users})
