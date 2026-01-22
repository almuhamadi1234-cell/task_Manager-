from django import forms
import os
from .models import Task, TaskStatusChangeRequest

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True
    
    def value_from_datadict(self, data, files, name):
        """Handle multiple file uploads, return None if no files selected"""
        upload = files.getlist(name)
        if not upload:
            return None
        return upload

class MultipleFileField(forms.FileField):
    """Custom FileField that handles multiple files and doesn't error on empty uploads"""
    
    def to_python(self, data):
        """Override to handle None/empty data without validation errors"""
        if data in (None, '', [], ()):
            return None
        # For single file, convert to list
        if not isinstance(data, list):
            data = [data]
        return data
    
    def validate(self, value):
        """Override validation to allow empty values when not required"""
        if not value and not self.required:
            return
        if value:
            # Validate each file if present
            for file in value if isinstance(value, list) else [value]:
                super(forms.FileField, self).validate(file)

class TaskForm(forms.ModelForm):
    attachments = MultipleFileField(
        widget=MultipleFileInput(attrs={
            'multiple': True,
            'accept': 'image/*,.pdf,.doc,.docx'
        }), 
        required=False,
        label='المرفقات'
    )

    def clean_attachments(self):
        files = self.cleaned_data.get('attachments')
        
        # If no files uploaded, return None (valid since field is not required)
        if not files or files is None:
            return None
            
        # Ensure files is a list
        if not isinstance(files, list):
            files = [files]
            
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx']
        
        for file in files:
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError(f"نوع الملف غير مدعوم: {file.name}. المسموح: صور، PDF، Word.")
        return files

    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'status', 'priority', 'due_date']
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'assigned_to': forms.Select(attrs={'class': 'form-select select2'}),
        }
        labels = {
            'assigned_to': 'إسناد إلى (اختياري)',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(TaskForm, self).__init__(*args, **kwargs)
        
        if user:
            # If user is a Team Manager, show their assigned team members + themselves
            if user.is_team_manager():
                from django.contrib.auth import get_user_model
                User = get_user_model()
                # Get members where this user is the team manager
                team_members = User.objects.filter(team_manager=user)
                # Combine with self
                self.fields['assigned_to'].queryset = User.objects.filter(
                    id__in=list(team_members.values_list('id', flat=True)) + [user.id]
                )
            # If regular user, they can only assign to themselves (or disable field)
            elif not user.is_system_admin():
                self.fields['assigned_to'].widget = forms.HiddenInput()
                self.fields['assigned_to'].required = False


class TaskStatusChangeRequestForm(forms.ModelForm):
    """Form for requesting task status change"""
    class Meta:
        model = TaskStatusChangeRequest
        fields = ['new_status', 'request_message']
        widgets = {
            'new_status': forms.Select(choices=Task.STATUS_CHOICES),
            'request_message': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'اشرح سبب طلب تغيير الحالة...'
            }),
        }
        labels = {
            'new_status': 'الحالة الجديدة',
            'request_message': 'رسالة الطلب'
        }


class ApprovalReviewForm(forms.Form):
    """Form for team manager to review status change request"""
    review_message = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'أضف ملاحظات (اختياري)...'
        }),
        required=False,
        label='ملاحظات المراجعة'
    )

