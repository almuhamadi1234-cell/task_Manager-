from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task, TaskAttachment, TaskStatusChangeRequest, TaskEditRequest
from .forms import TaskForm
from django.db.models import Q
from accounts.decorators import check_task_permission

@login_required
def dashboard(request):
    query = request.GET.get('q')
    status_filter = request.GET.get('status')
    # Determine which tasks to show:
    # - System admins see all tasks
    # - Team managers see tasks for their team (owned or assigned) plus their own
    # - Regular users see only tasks they created or are assigned to
    if request.user.is_system_admin():
        tasks = Task.objects.all()
    elif request.user.is_team_manager():
        tasks = Task.objects.filter(
            Q(user__team_manager=request.user) |
            Q(assigned_to__team_manager=request.user) |
            Q(user=request.user) |
            Q(assigned_to=request.user)
        ).distinct()
    else:
        tasks = Task.objects.filter(Q(user=request.user) | Q(assigned_to=request.user)).distinct()
    
    # keep a base queryset for counting so counts remain constant when applying filters
    base_tasks = tasks

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if status_filter and status_filter != 'all':
        tasks = tasks.filter(status=status_filter)

    tasks = tasks.order_by('due_date')

    context = {
        'tasks': tasks,
        # counts computed from `base_tasks` so they don't change when user filters
        'total_tasks': base_tasks.count(),
        'pending_tasks': base_tasks.filter(status='pending').count(),
        'in_progress_tasks': base_tasks.filter(status='in_progress').count(),
        'done_tasks': base_tasks.filter(status='done').count(),
        'selected_status': status_filter,
        'search_query': query,
        'is_all': status_filter == 'all',
        'is_pending': status_filter == 'pending',
        'is_in_progress': status_filter == 'in_progress',
        'is_done': status_filter == 'done',
        'is_system_admin': request.user.is_system_admin(),
        'is_team_manager': request.user.is_team_manager(),
        'pending_approvals_count': TaskStatusChangeRequest.objects.filter(status='PENDING').count(),
    }
    return render(request, 'dashboard.html', context)

@login_required
@check_task_permission('add')
def task_create(request):
    if request.method == 'POST':
        # Pass user to form
        form = TaskForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            # Assigned to is saved automatically from form cleaned_data if present
            # If not present (e.g. regular user), it defaults to None
            
            # If no assigned_to selected, default to creator
            if not task.assigned_to:
                task.assigned_to = request.user
                
            task.save()
            
            # Get files from cleaned data
            files = form.cleaned_data.get('attachments')
            if files:
                for f in files:
                    TaskAttachment.objects.create(task=task, file=f)
                
            return redirect('dashboard')
    else:
        # Pass user to form
        form = TaskForm(user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'إنشاء مهمة'})

@login_required
@check_task_permission('view')
def task_detail(request, pk):
    # Load task by PK (access control handled by decorator)
    task = get_object_or_404(Task, pk=pk)
    # Pass any pending edit requests to the template
    pending_edits = task.edit_requests.filter(status='PENDING')
    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'pending_edits': pending_edits,
        'is_system_admin': request.user.is_system_admin(),
        'is_team_manager': request.user.is_team_manager(),
    })

@login_required
@check_task_permission('edit')
def task_update(request, pk):
    # Load task by PK (access control handled by decorator)
    task = get_object_or_404(Task, pk=pk)
    
    if request.method == 'POST':
        form = TaskForm(request.POST, request.FILES, instance=task, user=request.user)
        if form.is_valid():
            # Prepare new task object but don't save yet
            old_status = task.status
            new_task = form.save(commit=False)

            # Determine whether user can directly apply edits.
            # Only system admins, team managers or users with explicit 'edit_task' permission can edit directly.
            can_direct_edit = request.user.has_permission('edit_task') or request.user.is_system_admin() or request.user.is_team_manager()

            # If user cannot directly edit, create an edit request that contains the changed fields
            if not can_direct_edit:
                # Build payload of changed fields
                changed = {}
                fields_to_check = ['title', 'description', 'assigned_to', 'status', 'priority', 'due_date']
                for f in fields_to_check:
                    old_val = getattr(task, f)
                    new_val = getattr(new_task, f)
                    if f == 'assigned_to':
                        old_v = old_val.id if old_val else None
                        new_v = new_val.id if new_val else None
                        if old_v != new_v:
                            changed[f] = {'old': old_v, 'new': new_v}
                    else:
                        # For datetimes and others, compare string repr to be safe
                        if old_val != new_val:
                            changed[f] = {'old': str(old_val) if old_val is not None else None, 'new': str(new_val) if new_val is not None else None}

                if not changed:
                    messages.info(request, 'لا توجد تغييرات ليتم إرسالها للموافقة.')
                    return redirect('task_detail', pk=task.pk)

                TaskEditRequest.objects.create(
                    task=task,
                    requested_by=request.user,
                    payload=changed,
                    request_message=f'طلب تعديل المهمة من المستخدم {request.user.get_full_name() or request.user.email}'
                )
                messages.success(request, 'تم إرسال طلب تعديل المهمة إلى مدير الفريق للموافقة.')
                return redirect('task_detail', pk=task.pk)

            # If user can directly edit, save as before
            new_task.save()
            # Get files from cleaned data
            files = form.cleaned_data.get('attachments')
            if files:
                for f in files:
                    TaskAttachment.objects.create(task=task, file=f)
            
            messages.success(request, 'تم تحديث المهمة بنجاح')
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm(instance=task, user=request.user)
    
    context = {
        'form': form,
        'title': 'تحديث المهمة',
        'task': task,
        'can_edit_status': request.user.is_system_admin() or request.user.is_team_manager() or request.user.has_permission('edit_task') or request.user == task.user or request.user == task.assigned_to
    }
    return render(request, 'tasks/task_form.html', context)

@login_required
@check_task_permission('delete')
def task_delete(request, pk):
    # Load task by PK (access control handled by decorator)
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        task.delete()
        return redirect('dashboard')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})
