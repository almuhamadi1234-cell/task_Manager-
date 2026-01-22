from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from accounts.decorators import require_system_admin
from accounts.permissions import Team

User = get_user_model()


@login_required
def team_list(request):
    """List all teams (or manager's team)"""
    # Check permissions
    if request.user.role == 'SYSTEM_ADMIN' or request.user.is_superuser:
        teams = Team.objects.all().select_related('manager').prefetch_related('members')
    elif request.user.role == 'TEAM_MANAGER':
        teams = Team.objects.filter(manager=request.user).select_related('manager').prefetch_related('members')
    else:
        # Regular users shouldn't be here usually, but just in case
        return render(request, '403_forbidden.html', status=403)
        
    context = {
        'teams': teams,
        'total_teams': teams.count(),
        'is_team_manager': request.user.role == 'TEAM_MANAGER'
    }
    return render(request, 'custom_admin/teams/team_list.html', context)


@require_system_admin
def team_create(request):
    """Create a new team"""
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        manager_id = request.POST.get('manager')
        
        if name and manager_id:
            try:
                manager = User.objects.get(pk=manager_id, is_active=True)
                
                # Update user role to TEAM_MANAGER if not already
                if manager.role != 'TEAM_MANAGER':
                    manager.role = 'TEAM_MANAGER'
                    manager.save()
                
                team = Team.objects.create(
                    name=name,
                    description=description,
                    manager=manager
                )
                messages.success(request, f'تم إنشاء فريق {team.name} بنجاح وتم تعيين {manager.get_full_name()} كمدير')
                return redirect('team_detail', team_id=team.pk)
            except User.DoesNotExist:
                messages.error(request, 'المدير المحدد غير موجود أو غير نشط')
        else:
            messages.error(request, 'يرجى ملء جميع الحقول المطلوبة')
    
    # Get all active users
    all_users = User.objects.filter(is_active=True).order_by('first_name', 'last_name')
    context = {
        'all_users': all_users,
        'is_create': True
    }
    return render(request, 'custom_admin/teams/team_form.html', context)


@login_required
def team_detail(request, team_id):
    """View team details"""
    team = get_object_or_404(Team, pk=team_id)
    
    # Permission Check
    if request.user.role == 'TEAM_MANAGER' and team.manager != request.user:
        return render(request, '403_forbidden.html', status=403)
    if not (request.user.role == 'SYSTEM_ADMIN' or request.user.role == 'TEAM_MANAGER' or request.user.is_superuser):
         return render(request, '403_forbidden.html', status=403)

    context = {
        'team': team,
        'members': team.members.all(),
        'is_team_manager': request.user.role == 'TEAM_MANAGER'
    }
    return render(request, 'custom_admin/teams/team_detail.html', context)


@require_system_admin
def team_edit(request, team_id):
    """Edit team"""
    team = get_object_or_404(Team, pk=team_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        manager_id = request.POST.get('manager')
        
        if name and manager_id:
            try:
                manager = User.objects.get(pk=manager_id, is_active=True)
                
                # Update user role to TEAM_MANAGER if not already
                if manager.role != 'TEAM_MANAGER':
                    manager.role = 'TEAM_MANAGER'
                    manager.save()
                
                team.name = name
                team.description = description
                team.manager = manager
                team.save()
                messages.success(request, f'تم تحديث فريق {team.name} بنجاح')
                return redirect('team_detail', team_id=team.pk)
            except User.DoesNotExist:
                messages.error(request, 'المدير المحدد غير موجود أو غير نشط')
        else:
            messages.error(request, 'يرجى ملء جميع الحقول المطلوبة')
    
    # Get all active users
    all_users = User.objects.filter(is_active=True).order_by('first_name', 'last_name')
    context = {
        'team': team,
        'all_users': all_users,
        'is_create': False
    }
    return render(request, 'custom_admin/teams/team_form.html', context)


@require_system_admin
def team_delete(request, team_id):
    """Delete a team"""
    team = get_object_or_404(Team, pk=team_id)
    
    if request.method == 'POST':
        team_name = team.name
        team.delete()
        messages.success(request, f'تم حذف فريق {team_name}')
        return redirect('team_list')
    
    return render(request, 'custom_admin/teams/team_confirm_delete.html', {'team': team})


@login_required
def assign_team_members(request, team_id):
    """Assign members to a team"""
    team = get_object_or_404(Team, pk=team_id)
    
    # Permission Check
    if request.user.role == 'TEAM_MANAGER' and team.manager != request.user:
        return render(request, '403_forbidden.html', status=403)
    if not (request.user.role == 'SYSTEM_ADMIN' or request.user.role == 'TEAM_MANAGER' or request.user.is_superuser):
         return render(request, '403_forbidden.html', status=403)
    
    if request.method == 'POST':
        member_ids = request.POST.getlist('members')
        
        # Clear existing members
        team.members.clear()
        
        # Add selected members
        for member_id in member_ids:
            try:
                user = User.objects.get(pk=member_id, role='REGULAR_USER')
                team.members.add(user)
                # Also update the user's team_manager field
                user.team_manager = team.manager
                user.save()
            except User.DoesNotExist:
                continue
        
        messages.success(request, f'تم تحديث أعضاء فريق {team.name}')
        return redirect('team_detail', team_id=team.pk)
    
    # Get all regular users
    all_regular_users = User.objects.filter(role='REGULAR_USER')
    current_members = team.members.all()
    
    context = {
        'team': team,
        'all_users': all_regular_users,
        'current_members': current_members
    }
    return render(request, 'custom_admin/teams/assign_members.html', context)
