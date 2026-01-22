import re

# Read the file
with open('custom_admin/templates/custom_admin/roles/user_list.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the button group section
old_pattern = r'<a href="{% url \'edit_user_role\' user\.pk %}" class="btn btn-sm btn-primary"\s+title="تعديل">\s+<i class="fas fa-edit"></i>\s+</a>'

new_part = '''<a href="{% url 'edit_user_role' user.pk %}" class="btn btn-sm btn-primary"
                                            title="تعديل">
                                            <i class="fas fa-edit"></i>
                                        </a>
                                        <a href="{% url 'reset_user_password' user.pk %}" class="btn btn-sm btn-info"
                                            title="إعادة تعيين كلمة المرور">
                                            <i class="fas fa-key"></i>
                                        </a>'''

content = re.sub(old_pattern, new_part, content, flags=re.DOTALL)

# Write back
with open('custom_admin/templates/custom_admin/roles/user_list.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("تم تحديث الملف بنجاح!")
