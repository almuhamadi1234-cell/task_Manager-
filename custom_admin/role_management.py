from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from accounts.decorators import require_system_admin
from accounts.permissions import UserPermission, Team

User = get_user_model()


@require_system_admin
def user_list(request):
    """List all users with their roles"""
    users = User.objects.all()
    
    # Search functionality
    search = request.GET.get('search', '')
    if search:
        from django.db.models import Q
        users = users.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )
    
    # Filter by role
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    elif status_filter == 'unapproved':
        users = users.filter(is_approved=False)
    
    # Sorting
    sort_by = request.GET.get('sort', '-date_joined')
    if sort_by == 'name':
        users = users.order_by('first_name', 'last_name')
    elif sort_by == '-name':
        users = users.order_by('-first_name', '-last_name')
    elif sort_by == 'date_joined':
        users = users.order_by('date_joined')
    elif sort_by == '-date_joined':
        users = users.order_by('-date_joined')
    else:
        users = users.order_by('-date_joined')
    
    context = {
        'users': users,
        'total_users': User.objects.count(),
        
        # Filter visibility flags
        'is_role_admin': role_filter == 'SYSTEM_ADMIN',
        'is_role_manager': role_filter == 'TEAM_MANAGER',
        'is_role_regular': role_filter == 'REGULAR_USER',
        
        'is_status_active': status_filter == 'active',
        'is_status_inactive': status_filter == 'inactive',
        'is_status_unapproved': status_filter == 'unapproved',
        
        'is_sort_name': sort_by == 'name',
        'is_sort_name_desc': sort_by == '-name',
        'is_sort_date': sort_by == 'date_joined',
        'is_sort_date_desc': sort_by == '-date_joined',
    }
    return render(request, 'custom_admin/roles/user_list.html', context)


@require_system_admin
def create_user(request):
    """Create a new user"""
    if request.method == 'POST':
        # Get form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        phone_number = request.POST.get('phone_number', '')
        role = request.POST.get('role', 'REGULAR_USER')
        team_manager_id = request.POST.get('team_manager')
        password = request.POST.get('password')
        
        # Validation
        if not all([first_name, last_name, email, username, password]):
            messages.error(request, 'جميع الحقول المطلوبة يجب أن تكون مملوءة')
            # Get team managers for dropdown
            team_managers = User.objects.filter(role='TEAM_MANAGER')
            return render(request, 'custom_admin/roles/user_create.html', {'team_managers': team_managers})
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'البريد الإلكتروني مستخدم بالفعل')
            team_managers = User.objects.filter(role='TEAM_MANAGER')
            return render(request, 'custom_admin/roles/user_create.html', {'team_managers': team_managers})
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'اسم المستخدم مستخدم بالفعل')
            team_managers = User.objects.filter(role='TEAM_MANAGER')
            return render(request, 'custom_admin/roles/user_create.html', {'team_managers': team_managers})
        
        # Create user
        try:
            user = User.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                username=username,
                phone_number=phone_number,
                profile_picture=None, # Explicitly setting defaults
                role=role,
                is_approved=True, # Users created by admin are auto-approved
                must_change_password=True  # User must change password on first login
            )
            
            # Set password
            user.set_password(password)
            
            # Assign team manager if regular user
            if role == 'REGULAR_USER' and team_manager_id:
                user.team_manager_id = team_manager_id
            
            user.save()
            
            messages.success(request, f'تم إنشاء المستخدم {user.get_full_name()} بنجاح. يجب على المستخدم تغيير كلمة المرور عند أول تسجيل دخول.')
            return redirect('user_list')
            
        except Exception as e:
            messages.error(request, f'حدث خطأ أثناء إنشاء المستخدم: {str(e)}')
    
    # GET request - show empty form
    team_managers = User.objects.filter(role='TEAM_MANAGER')
    context = {
        'team_managers': team_managers
    }
    return render(request, 'custom_admin/roles/user_create.html', context)


@require_system_admin
def user_detail(request, user_id):
    """Display detailed information about a user"""
    user = get_object_or_404(User, pk=user_id)
    
    # Get user's permissions
    try:
        user_permissions = user.user_permissions_set.first()
    except:
        user_permissions = None
    
    # Get team members if user is a team manager
    team_members = None
    if user.is_team_manager():
        team_members = User.objects.filter(team_manager=user)
    
    # Get tasks statistics if tasks app exists
    try:
        from tasks.models import Task
        assigned_tasks = Task.objects.filter(assigned_to=user).count()
        completed_tasks = Task.objects.filter(assigned_to=user, status='COMPLETED').count()
    except:
        assigned_tasks = 0
        completed_tasks = 0
    
    context = {
        'user': user,
        'user_permissions': user_permissions,
        'team_members': team_members,
        'assigned_tasks': assigned_tasks,
        'completed_tasks': completed_tasks,
    }
    return render(request, 'custom_admin/roles/user_detail.html', context)


@require_system_admin
def edit_user_role(request, user_id):
    """Edit user role and assign team manager"""
    user = get_object_or_404(User, pk=user_id)
    
    if request.method == 'POST':
        new_role = request.POST.get('role')
        team_manager_id = request.POST.get('team_manager')
        
        if new_role in ['SYSTEM_ADMIN', 'TEAM_MANAGER', 'REGULAR_USER']:
            user.role = new_role
            
            # If assigning as regular user, optionally assign a team manager
            if new_role == 'REGULAR_USER' and team_manager_id:
                user.team_manager_id = team_manager_id
            else:
                user.team_manager = None
            
            user.save()
            messages.success(request, f'تم تحديث دور المستخدم {user.get_full_name()} بنجاح')
            return redirect('user_list')
    
    # Get all team managers for dropdown
    team_managers = User.objects.filter(role='TEAM_MANAGER')
    
    context = {
        'user': user,
        'team_managers': team_managers
    }
    return render(request, 'custom_admin/roles/edit_user_role.html', context)


@require_system_admin
def toggle_user_status(request, user_id):
    """Activate or deactivate a user"""
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id)
        user.is_active = not user.is_active
        user.save()
        
        status = 'تم تفعيل' if user.is_active else 'تم تعطيل'
        messages.success(request, f'{status} المستخدم {user.get_full_name()}')
    
    return redirect('user_list')
        

@require_system_admin
def approve_user(request, user_id):
    """Approve a user's registration"""
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id)
        user.is_approved = True
        user.save()
        messages.success(request, f'تمت المصادقة على المستخدم {user.get_full_name()} بنجاح')
    
    return redirect('user_list')


@require_system_admin
def delete_user(request, user_id):
    """Delete a user"""
    if request.method == 'POST':
        user = get_object_or_404(User, pk=user_id)
        # Don't allow deleting yourself
        if user == request.user:
            messages.error(request, 'لا يمكنك حذف حسابك الخاص!')
        else:
            user_name = user.get_full_name()
            user.delete()
            messages.success(request, f'تم حذف المستخدم {user_name} بنجاح')
    
    return redirect('user_list')


@require_system_admin
def bulk_user_action(request):
    """Perform bulk actions on selected users"""
    if request.method == 'POST':
        user_ids = request.POST.getlist('user_ids')
        action = request.POST.get('action')
        
        if not user_ids:
            messages.error(request, 'الرجاء اختيار مستخدم واحد على الأقل')
            return redirect('user_list')
        
        users = User.objects.filter(pk__in=user_ids)
        
        # Prevent acting on yourself
        if request.user.pk in [int(uid) for uid in user_ids]:
            messages.error(request, 'لا يمكنك تطبيق إجراءات على حسابك الخاص!')
            return redirect('user_list')
        
        if action == 'activate':
            users.update(is_active=True)
            messages.success(request, f'تم تفعيل {users.count()} مستخدم بنجاح')
        
        elif action == 'deactivate':
            users.update(is_active=False)
            messages.success(request, f'تم تعطيل {users.count()} مستخدم بنجاح')
        
        elif action == 'delete':
            count = users.count()
            users.delete()
            messages.success(request, f'تم حذف {count} مستخدم بنجاح')
        
        else:
            messages.error(request, 'إجراء غير صالح')
    
    return redirect('user_list')


@require_system_admin
def reset_user_password(request, user_id):
    """Trigger password reset for user - user will set their own password on next login"""
    user = get_object_or_404(User, pk=user_id)
    
    if request.method == 'POST':
        # Set the must_change_password flag
        user.must_change_password = True
        # Set an unusable password so they can't login with old password
        # LOGIN LOGIC UPDATE: Custom login view allows empty password if this flag is set
        user.set_unusable_password()
        user.save()
        
        messages.success(
            request, 
            f'تم تفعيل إعادة تعيين كلمة المرور للمستخدم {user.get_full_name()}. '
            'يمكن للمستخدم الآن تسجيل الدخول بدون كلمة مرور (اترك الحقل فارغاً) لتعيين كلمة مرور جديدة.'
        )
        return redirect('user_detail', user_id=user.id)
    
    context = {
        'user': user
    }
    return render(request, 'custom_admin/roles/reset_password.html', context)
