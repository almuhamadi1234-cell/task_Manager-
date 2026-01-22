from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from tasks.models import Task, TaskAttachment
from accounts.permissions import Team
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
import csv
from datetime import datetime

User = get_user_model()

@login_required
def admin_dashboard(request):
    # Check if user is System Admin or Team Manager
    if not (request.user.role == 'SYSTEM_ADMIN' or request.user.role == 'TEAM_MANAGER' or request.user.is_staff):
        return render(request, '403_forbidden.html', status=403)
        
    context = {}
    
    if request.user.role == 'TEAM_MANAGER':
        # Team Manager Stats
        try:
            # Get the team managed by this user (assuming one team per manager for now)
            team = Team.objects.filter(manager=request.user).first()
            if team:
                members_ids = team.members.values_list('id', flat=True)
                
                # Stats for team members
                context['total_users'] = team.members.count()
                
                # Tasks assigned to team members
                team_tasks = Task.objects.filter(assigned_to__in=members_ids)
                context['total_tasks'] = team_tasks.count()
                context['pending_tasks'] = team_tasks.filter(status='pending').count()
                context['in_progress_tasks'] = team_tasks.filter(status='in_progress').count()
                context['done_tasks'] = team_tasks.filter(status='done').count()
                
                # Active members (with tasks)
                context['active_members'] = team_tasks.values('assigned_to').distinct().count()
                
                context['is_team_manager'] = True
                context['team_name'] = team.name
            else:
                 context['total_users'] = 0
                 context['total_tasks'] = 0
                 context['pending_tasks'] = 0
                 context['in_progress_tasks'] = 0
                 context['done_tasks'] = 0
                 context['is_team_manager'] = True
                 context['team_error'] = "لا يوجد فريق معين لك حالياً"

        except Exception as e:
            # Fallback
            pass
            
    else:
        # System Admin Stats (Existing Logic)
        context['total_users'] = User.objects.count()
        context['total_tasks'] = Task.objects.count()
        context['total_attachments'] = TaskAttachment.objects.count()
        
        # Task Status Counts
        context['pending_tasks'] = Task.objects.filter(status='pending').count()
        context['in_progress_tasks'] = Task.objects.filter(status='in_progress').count()
        context['done_tasks'] = Task.objects.filter(status='done').count()
        
        # Recent Activity (Last 30 days)
        last_month = timezone.now() - timedelta(days=30)
        context['new_tasks_month'] = Task.objects.filter(created_at__gte=last_month).count()
        
        # Pending User Approvals
        context['unapproved_users_count'] = User.objects.filter(is_approved=False).count()
        context['unapproved_users'] = User.objects.filter(is_approved=False).order_by('-date_joined')[:5]
        
        context['is_system_admin'] = True

    return render(request, 'custom_admin/home_fixed.html', context)


@login_required
def quick_report(request):
    # simple permission check
    if not (request.user.role == 'SYSTEM_ADMIN' or request.user.role == 'TEAM_MANAGER' or request.user.is_staff):
        return render(request, '403_forbidden.html', status=403)

    # collect stats (similar to admin_dashboard)
    data = {}
    if request.user.role == 'TEAM_MANAGER':
        team = Team.objects.filter(manager=request.user).first()
        if team:
            members_ids = team.members.values_list('id', flat=True)
            team_tasks = Task.objects.filter(assigned_to__in=members_ids)
            data['total_users'] = team.members.count()
            data['total_tasks'] = team_tasks.count()
            data['pending_tasks'] = team_tasks.filter(status='pending').count()
            data['in_progress_tasks'] = team_tasks.filter(status='in_progress').count()
            data['done_tasks'] = team_tasks.filter(status='done').count()
        else:
            data['total_users'] = 0
            data['total_tasks'] = 0
            data['pending_tasks'] = 0
            data['in_progress_tasks'] = 0
            data['done_tasks'] = 0
    else:
        data['total_users'] = get_user_model().objects.count()
        data['total_tasks'] = Task.objects.count()
        data['total_attachments'] = TaskAttachment.objects.count()
        data['pending_tasks'] = Task.objects.filter(status='pending').count()
        data['in_progress_tasks'] = Task.objects.filter(status='in_progress').count()
        data['done_tasks'] = Task.objects.filter(status='done').count()
        last_month = timezone.now() - timedelta(days=30)
        data['new_tasks_month'] = Task.objects.filter(created_at__gte=last_month).count()
        data['unapproved_users_count'] = get_user_model().objects.filter(is_approved=False).count()

    # build CSV response
    filename = f"quick_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['metric', 'value'])
    for k, v in data.items():
        writer.writerow([k, v])

    return response
