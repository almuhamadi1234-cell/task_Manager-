from django.urls import path
from . import views, approval_views

urlpatterns = [
    path('create/', views.task_create, name='task_create'),
    path('<int:pk>/', views.task_detail, name='task_detail'),
    path('<int:pk>/update/', views.task_update, name='task_update'),
    path('<int:pk>/delete/', views.task_delete, name='task_delete'),
    
    # Approval workflow URLs
    path('<int:pk>/request-status-change/', approval_views.create_status_change_request, name='create_status_change_request'),
    path('approvals/pending/', approval_views.pending_approvals, name='pending_approvals'),
    path('approvals/<int:pk>/', approval_views.approval_detail, name='approval_detail'),
    path('approvals/<int:pk>/approve/', approval_views.approve_status_change, name='approve_status_change'),
    path('approvals/<int:pk>/reject/', approval_views.reject_status_change, name='reject_status_change'),
    # Edit approvals
    path('approvals/edits/pending/', approval_views.pending_edit_approvals, name='pending_edit_approvals'),
    path('approvals/edits/<int:pk>/', approval_views.edit_approval_detail, name='edit_approval_detail'),
    path('approvals/edits/<int:pk>/approve/', approval_views.approve_edit_request, name='approve_edit_request'),
    path('approvals/edits/<int:pk>/reject/', approval_views.reject_edit_request, name='reject_edit_request'),
]

