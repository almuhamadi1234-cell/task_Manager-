from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Task, TaskStatusChangeRequest, TaskEditRequest
from .forms import TaskStatusChangeRequestForm, ApprovalReviewForm
from accounts.decorators import check_task_permission
from django.contrib.auth import get_user_model
User = get_user_model()
from accounts.decorators import require_team_manager


from django.db.models import Q

@login_required
@login_required
@check_task_permission('view')
def create_status_change_request(request, pk):
    """Create a request to change task status (for users who can view the task)"""
    task = get_object_or_404(Task, pk=pk)

    # Only regular users should create status-change requests; managers/admins approve them
    if request.user.is_system_admin() or request.user.is_team_manager():
        messages.error(request, 'فقط المستخدمين العاديين يمكنهم طلب تغيير الحالة.');
        return redirect('task_detail', pk=task.pk)
    
    # Check if there's already a pending request
    existing_request = TaskStatusChangeRequest.objects.filter(
        task=task,
        status='PENDING'
    ).first()
    
    if existing_request:
        messages.warning(request, 'يوجد بالفعل طلب قيد الانتظار لهذه المهمة')
        return redirect('task_detail', pk=task.pk)
    
    if request.method == 'POST':
        form = TaskStatusChangeRequestForm(request.POST)
        if form.is_valid():
            status_request = form.save(commit=False)
            status_request.task = task
            status_request.requested_by = request.user
            status_request.old_status = task.status
            status_request.save()
            
            messages.success(request, 'تم إرسال طلب تغيير الحالة إلى مدير الفريق')
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskStatusChangeRequestForm(initial={'old_status': task.status})
    
    context = {
        'form': form,
        'task': task,
        'current_status': task.get_status_display()
    }
    return render(request, 'tasks/task_approval_request_form.html', context)


@login_required
@require_team_manager
def pending_approvals(request):
    """List all pending status change requests for team manager"""
    # If system admin, show all pending requests; otherwise show requests for this manager's team
    if request.user.is_system_admin():
        requests = TaskStatusChangeRequest.objects.filter(status='PENDING').select_related('task', 'requested_by', 'task__user')
    else:
        requests = TaskStatusChangeRequest.objects.filter(
            status='PENDING'
        ).filter(
            Q(task__user__team_manager=request.user) | 
            Q(requested_by__team_manager=request.user)
        ).distinct().select_related('task', 'requested_by', 'task__user')
    
    context = {
        'requests': requests,
        'total_pending': requests.count()
    }
    return render(request, 'tasks/pending_approvals.html', context)


@login_required
@require_team_manager
def pending_edit_approvals(request):
    """List all pending edit requests for team manager"""
    if request.user.is_system_admin():
        requests = TaskEditRequest.objects.filter(status='PENDING').select_related('task', 'requested_by', 'task__user')
    else:
        requests = TaskEditRequest.objects.filter(
            status='PENDING'
        ).filter(
            Q(task__user__team_manager=request.user) |
            Q(requested_by__team_manager=request.user)
        ).distinct().select_related('task', 'requested_by', 'task__user')

    context = {
        'requests': requests,
        'total_pending': requests.count()
    }
    return render(request, 'tasks/pending_edit_approvals.html', context)


@login_required
@require_team_manager
def approval_detail(request, pk):
    """View and review a specific status change request"""
    # Allow system admin to view any request; team managers only their team's requests
    if request.user.is_system_admin():
        status_request = get_object_or_404(TaskStatusChangeRequest, pk=pk)
    else:
        status_request = get_object_or_404(
            TaskStatusChangeRequest, 
            Q(pk=pk) & 
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user))
        )
    
    if status_request.status != 'PENDING':
        messages.info(request, 'تم مراجعة هذا الطلب بالفعل')
        return redirect('pending_approvals')
    
    context = {
        'status_request': status_request,
        'form': ApprovalReviewForm()
    }
    return render(request, 'tasks/approval_detail.html', context)


@login_required
@require_team_manager
def edit_approval_detail(request, pk):
    """View and review a specific edit request"""
    if request.user.is_system_admin():
        edit_request = get_object_or_404(TaskEditRequest, pk=pk)
    else:
        edit_request = get_object_or_404(
            TaskEditRequest,
            Q(pk=pk) &
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user))
        )

    if edit_request.status != 'PENDING':
        messages.info(request, 'تم مراجعة هذا الطلب بالفعل')
        return redirect('pending_approvals')

    context = {
        'edit_request': edit_request,
        'form': ApprovalReviewForm()
    }
    return render(request, 'tasks/edit_approval_detail.html', context)


@login_required
@require_team_manager
def approve_status_change(request, pk):
    """Approve a status change request"""
    if request.method != 'POST':
        return redirect('pending_approvals')
    
    if request.user.is_system_admin():
        status_request = get_object_or_404(TaskStatusChangeRequest, pk=pk, status='PENDING')
    else:
        status_request = get_object_or_404(
            TaskStatusChangeRequest, 
            Q(pk=pk) & 
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user)),
            status='PENDING'
        )
    
    form = ApprovalReviewForm(request.POST)
    if form.is_valid():
        # Update the task status
        task = status_request.task
        task.status = status_request.new_status
        task.save()
        
        # Update the request
        status_request.status = 'APPROVED'
        status_request.reviewed_by = request.user
        status_request.review_message = form.cleaned_data.get('review_message', '')
        status_request.reviewed_at = timezone.now()
        status_request.save()
        
        messages.success(request, f'تم الموافقة على الطلب وتحديث حالة المهمة إلى "{task.get_status_display()}"')
        return redirect('task_detail', pk=task.pk)

    return redirect('pending_approvals')


@login_required
@require_team_manager
def approve_edit_request(request, pk):
    if request.method != 'POST':
        return redirect('pending_approvals')

    if request.user.is_system_admin():
        edit_request = get_object_or_404(TaskEditRequest, pk=pk, status='PENDING')
    else:
        edit_request = get_object_or_404(
            TaskEditRequest,
            Q(pk=pk) &
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user)),
            status='PENDING'
        )

    form = ApprovalReviewForm(request.POST)
    if form.is_valid():
        task = edit_request.task
        payload = edit_request.payload or {}

        # Apply payload changes
        for field, vals in payload.items():
            if field == 'assigned_to':
                new_id = vals.get('new')
                task.assigned_to = User.objects.filter(id=new_id).first() if new_id else None
            elif field == 'due_date':
                # due_date stored as string; let Django parse when possible or set None
                from django.utils.dateparse import parse_datetime
                new_val = vals.get('new')
                task.due_date = parse_datetime(new_val) if new_val else None
            else:
                # Other fields can be assigned directly
                setattr(task, field, vals.get('new'))

        task.save()

        edit_request.status = 'APPROVED'
        edit_request.reviewed_by = request.user
        edit_request.review_message = form.cleaned_data.get('review_message', '')
        edit_request.reviewed_at = timezone.now()
        edit_request.save()

        messages.success(request, 'تم الموافقة على تعديل المهمة وتطبيق التغييرات')
        return redirect('task_detail', pk=task.pk)

    return redirect('pending_approvals')


@login_required
@require_team_manager
def reject_status_change(request, pk):
    """Reject a status change request"""
    if request.method != 'POST':
        return redirect('pending_approvals')
    
    if request.user.is_system_admin():
        status_request = get_object_or_404(TaskStatusChangeRequest, pk=pk, status='PENDING')
    else:
        status_request = get_object_or_404(
            TaskStatusChangeRequest, 
            Q(pk=pk) & 
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user)),
            status='PENDING'
        )
    
    form = ApprovalReviewForm(request.POST)
    if form.is_valid():
        status_request.status = 'REJECTED'
        status_request.reviewed_by = request.user
        status_request.review_message = form.cleaned_data.get('review_message', '')
        status_request.reviewed_at = timezone.now()
        status_request.save()
        
        messages.info(request, 'تم رفض الطلب')
    
    return redirect('pending_approvals')


@login_required
@require_team_manager
def reject_edit_request(request, pk):
    if request.method != 'POST':
        return redirect('pending_approvals')

    if request.user.is_system_admin():
        edit_request = get_object_or_404(TaskEditRequest, pk=pk, status='PENDING')
    else:
        edit_request = get_object_or_404(
            TaskEditRequest,
            Q(pk=pk) &
            (Q(task__user__team_manager=request.user) | Q(requested_by__team_manager=request.user)),
            status='PENDING'
        )

    form = ApprovalReviewForm(request.POST)
    if form.is_valid():
        edit_request.status = 'REJECTED'
        edit_request.reviewed_by = request.user
        edit_request.review_message = form.cleaned_data.get('review_message', '')
        edit_request.reviewed_at = timezone.now()
        edit_request.save()

        messages.info(request, 'تم رفض طلب تعديل المهمة')

    return redirect('pending_approvals')
