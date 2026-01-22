from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from accounts.rbac_models import Role, Permission
from accounts.models import CustomUser

def admin_required(user):
    return user.is_authenticated and user.has_permission('manage_roles')

@login_required
@user_passes_test(admin_required)
def role_list(request):
    roles = Role.objects.all()
    return render(request, 'custom_admin/rbac/role_list.html', {'roles': roles})

@login_required
@user_passes_test(admin_required)
def role_create(request):
    permissions = Permission.objects.all().order_by('category')
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        selected_perms = request.POST.getlist('permissions')
        
        if not name:
            messages.error(request, "يجب إدخال اسم الدور")
        elif Role.objects.filter(name=name).exists():
            messages.error(request, "هذا الاسم موجود مسبقاً")
        else:
            role = Role.objects.create(name=name, description=description)
            role.permissions.set(selected_perms)
            messages.success(request, f'تم إنشاء الدور {name} بنجاح')
            return redirect('role_list')
        
    return render(request, 'custom_admin/rbac/role_form.html', {
        'permissions': permissions,
        'title': 'إضافة دور جديد'
    })

@login_required
@user_passes_test(admin_required)
def role_edit(request, role_id):
    role = get_object_or_404(Role, id=role_id)
    permissions = Permission.objects.all().order_by('category')
    
    if request.method == 'POST':
        new_name = request.POST.get('name')
        if not role.is_system_role:
            if not new_name:
                messages.error(request, "يجب إدخال اسم الدور")
                return render(request, 'custom_admin/rbac/role_form.html', {'role': role, 'permissions': permissions, 'title': f'تعديل الدور: {role.name}'})
            role.name = new_name
            
        role.description = request.POST.get('description')
        selected_perms = request.POST.getlist('permissions')
        
        role.permissions.set(selected_perms)
        role.save()
        
        messages.success(request, f'تم تحديث الدور {role.name} بنجاح')
        return redirect('role_list')
        
    return render(request, 'custom_admin/rbac/role_form.html', {
        'role': role,
        'permissions': permissions,
        'title': f'تعديل الدور: {role.name}'
    })

@login_required
@user_passes_test(admin_required)
def user_roles_edit(request, user_id):
    user_to_edit = get_object_or_404(CustomUser, id=user_id)
    roles = Role.objects.all()
    permissions = Permission.objects.all().order_by('category')
    
    if request.method == 'POST':
        selected_roles = request.POST.getlist('roles')
        selected_perms = request.POST.getlist('permissions')
        
        user_to_edit.roles.set(selected_roles)
        user_to_edit.user_permissions.set(selected_perms)
        
        messages.success(request, f'تم تحديث صلاحيات {user_to_edit.email} بنجاح')
        return redirect('user_list')
        
    return render(request, 'custom_admin/rbac/user_roles.html', {
        'user_to_edit': user_to_edit,
        'roles': roles,
        'permissions': permissions
    })
