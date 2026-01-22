from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomUserChangeForm, CustomLoginForm

from django.contrib.auth import logout as auth_logout
from django.views.decorators.csrf import csrf_protect
from django.conf import settings

def custom_login(request):
    """Custom login view that checks for password reset requirement"""
    if request.method == 'POST':
        email = request.POST.get('username')  # Django auth uses 'username' field
        password = request.POST.get('password')
        
        # Check if user exists and needs password change
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        try:
            user = User.objects.get(email=email)
            
            # Check if account is active
            if not user.is_active:
                messages.error(request, 'عذراً، هذا الحساب موقوف حالياً. يرجى مراجعة مدير النظام.')
                return render(request, 'registration/login.html', {'form': CustomLoginForm()})
            
            # If user must change password and password is empty, redirect to change password
            if user.must_change_password and not password:
                # Manually authenticate the user without password check
                from django.contrib.auth import login as auth_login
                user.backend = 'django.contrib.auth.backends.ModelBackend'
                auth_login(request, user)
                return redirect('change_password_required')
            
        except User.DoesNotExist:
            pass
        
        # Normal authentication
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            # Check if account is approved
            if not user.is_approved:
                # Allow auto-approval in development when setting enabled
                if getattr(settings, 'AUTO_APPROVE_USERS', False):
                    user.is_approved = True
                    user.save()
                else:
                    messages.error(request, 'عذراً، حسابك لم يتم تصديقه بعد من قبل مدير النظام.')
                    return render(request, 'registration/login.html', {'form': CustomLoginForm()})
            
            # Check if user must change password
            if user.must_change_password:
                login(request, user)
                return redirect('change_password_required')
            
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'البريد الإلكتروني أو كلمة المرور غير صحيحة')
    
    # Create empty form for GET request
    form = CustomLoginForm()
    return render(request, 'registration/login.html', {'form': form})


@login_required
def change_password_required(request):
    """Force user to change password after admin reset"""
    user = request.user
    
    # If user doesn't need to change password, redirect to dashboard
    if not user.must_change_password:
        return redirect('dashboard')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validate passwords
        if not new_password or not confirm_password:
            messages.error(request, 'الرجاء إدخال كلمة المرور وتأكيدها')
        elif new_password != confirm_password:
            messages.error(request, 'كلمتا المرور غير متطابقتين')
        elif len(new_password) < 8:
            messages.error(request, 'كلمة المرور يجب أن تحتوي على 8 أحرف على الأقل')
        else:
            # Set the new password
            user.set_password(new_password)
            user.must_change_password = False
            user.save()
            
            # Re-authenticate the user with new password
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            
            messages.success(request, 'تم تغيير كلمة المرور بنجاح!')
            return redirect('dashboard')
    
    return render(request, 'accounts/change_password_required.html')


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'مرحباً {user.username} تم إنشاء حسابك بنجاح! يرجى الانتظار حتى يقوم مدير النظام بالمصادقة على طلبك قبل تسجيل الدخول.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الملف الشخصي بنجاح ")
            return redirect('profile')
    else:
        form = CustomUserChangeForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@csrf_protect
def logout_view(request):
    """Custom logout view that renders a logged-out template."""
    # Allow both GET and POST to log out, but prefer POST for forms
    if request.method in ('POST', 'GET'):
        auth_logout(request)
        messages.success(request, " تم تسجيل الخروج بنجاح !")
    return render(request, 'accounts/logged_out.html')

