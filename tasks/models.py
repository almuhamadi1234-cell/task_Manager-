from django.db import models
from django.conf import settings
import os

class Task(models.Model):
    STATUS_CHOICES = (
        ('pending', 'قيد الانتظار'),
        ('in_progress', 'جاري التنفيذ'),
        ('done', 'مكتملة'),
    )
    
    PRIORITY_CHOICES = (
        ('low', 'منخفضة'),
        ('medium', 'متوسطة'),
        ('high', 'عالية'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_tasks', verbose_name='أنشأ بواسطة')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks', verbose_name='مسند إلى')
    title = models.CharField(max_length=200, verbose_name='العنوان')
    description = models.TextField(blank=True, verbose_name='الوصف')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='الحالة')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium', verbose_name='الأولوية')
    due_date = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ الاستحقاق')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    def __str__(self):
        return self.title

    def has_pending_status_change_request(self):
        return self.status_change_requests.filter(status='PENDING').exists()

class TaskAttachment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='attachments/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment for {self.task.title}"
    
    @property
    def filename(self):
        return os.path.basename(self.file.name)
    
    @property
    def file_type(self):
        name, extension = os.path.splitext(self.file.name)
        return extension


class TaskStatusChangeRequest(models.Model):
    """Model for task status change approval workflow"""
    STATUS_CHOICES = (
        ('PENDING', 'قيد الانتظار'),
        ('APPROVED', 'موافق عليه'),
        ('REJECTED', 'مرفوض'),
    )
    
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='status_change_requests', verbose_name='المهمة')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                                     related_name='requested_status_changes', verbose_name='طلب من')
    old_status = models.CharField(max_length=20, verbose_name='الحالة القديمة')
    new_status = models.CharField(max_length=20, verbose_name='الحالة الجديدة')
    request_message = models.TextField(verbose_name='رسالة الطلب')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name='حالة الطلب')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='reviewed_status_changes', verbose_name='راجع من')
    review_message = models.TextField(blank=True, verbose_name='رسالة المراجعة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ المراجعة')
    
    class Meta:
        verbose_name = 'طلب تغيير حالة المهمة'
        verbose_name_plural = 'طلبات تغيير حالة المهام'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.task.title} - {self.old_status} → {self.new_status} ({self.get_status_display()})"

    def get_old_status_display(self):
        return dict(Task.STATUS_CHOICES).get(self.old_status, self.old_status)

    def get_new_status_display(self):
        return dict(Task.STATUS_CHOICES).get(self.new_status, self.new_status)

class TaskEditRequest(models.Model):
    """Model for task edit approval workflow (store requested changes as JSON)."""
    STATUS_CHOICES = (
        ('PENDING', 'قيد الانتظار'),
        ('APPROVED', 'موافق عليه'),
        ('REJECTED', 'مرفوض'),
    )

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='edit_requests', verbose_name='المهمة')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                     related_name='requested_task_edits', verbose_name='طلب من')
    # payload stores a mapping of changed fields -> {old: ..., new: ...}
    payload = models.JSONField(verbose_name='البيانات المطلوبة للتغيير')
    request_message = models.TextField(blank=True, verbose_name='رسالة الطلب')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name='حالة الطلب')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='reviewed_task_edits', verbose_name='راجع من')
    review_message = models.TextField(blank=True, verbose_name='رسالة المراجعة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ المراجعة')

    class Meta:
        verbose_name = 'طلب تعديل المهمة'
        verbose_name_plural = 'طلبات تعديل المهام'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.task.title} - تعديل ({self.get_status_display()})"

