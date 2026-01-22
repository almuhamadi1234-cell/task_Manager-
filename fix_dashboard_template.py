
import os

file_path = r"e:\Taskmanger_pro\backend\templates\dashboard.html"

content = """{% extends 'base.html' %}

{% block content %}
<div class="row g-3 my-2">
    <div class="col-md-3">
        <div class="p-3 bg-white shadow-sm d-flex justify-content-around align-items-center rounded">
            <div>
                <h3 class="fs-2">{{ total_tasks }}</h3>
                <p class="fs-5">إجمالي المهام</p>
            </div>
            <i class="fas fa-clipboard-list fs-1 primary-text border rounded-full secondary-bg p-3"></i>
        </div>
    </div>

    <div class="col-md-3">
        <div class="p-3 bg-white shadow-sm d-flex justify-content-around align-items-center rounded">
            <div>
                <h3 class="fs-2">{{ pending_tasks }}</h3>
                <p class="fs-5">قيد الانتظار</p>
            </div>
            <i class="fas fa-clock fs-1 text-warning border rounded-full secondary-bg p-3"></i>
        </div>
    </div>

    <div class="col-md-3">
        <div class="p-3 bg-white shadow-sm d-flex justify-content-around align-items-center rounded">
            <div>
                <h3 class="fs-2">{{ in_progress_tasks }}</h3>
                <p class="fs-5">جاري التنفيذ</p>
            </div>
            <i class="fas fa-spinner fs-1 text-info border rounded-full secondary-bg p-3"></i>
        </div>
    </div>

    <div class="col-md-3">
        <div class="p-3 bg-white shadow-sm d-flex justify-content-around align-items-center rounded">
            <div>
                <h3 class="fs-2">{{ done_tasks }}</h3>
                <p class="fs-5">مكتملة</p>
            </div>
            <i class="fas fa-check-circle fs-1 text-success border rounded-full secondary-bg p-3"></i>
        </div>
    </div>
</div>

<!-- Admin Panel Quick Access for System Admins and Team Managers -->
{% if is_system_admin or is_team_manager %}
<div class="row my-4">
    <div class="col-12">
        <div class="card shadow-sm border-primary">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">
                    <i class="fas fa-user-shield me-2"></i>
                    {% if is_system_admin %}
                    لوحة تحكم مدير النظام
                    {% else %}
                    لوحة تحكم مدير الفريق
                    {% endif %}
                </h5>
            </div>
            <div class="card-body">
                <div class="row g-3">
                    {% if is_system_admin %}
                    <!-- System Admin Links -->
                    <div class="col-md-3">
                        <a href="{% url 'admin_dashboard' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-tachometer-alt fs-1 text-primary mb-2"></i>
                                <h6>لوحة التحكم الرئيسية</h6>
                                <small class="text-muted">إحصائيات النظام</small>
                            </div>
                        </a>
                    </div>
                    <div class="col-md-3">
                        <a href="{% url 'user_list' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-users fs-1 text-success mb-2"></i>
                                <h6>إدارة المستخدمين</h6>
                                <small class="text-muted">الأدوار والمستخدمين</small>
                            </div>
                        </a>
                    </div>
                    <div class="col-md-3">
                        <a href="{% url 'manage_permissions' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-user-lock fs-1 text-warning mb-2"></i>
                                <h6>إدارة الصلاحيات</h6>
                                <small class="text-muted">صلاحيات المستخدمين</small>
                            </div>
                        </a>
                    </div>
                    <div class="col-md-3">
                        <a href="{% url 'team_list' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-users-cog fs-1 text-info mb-2"></i>
                                <h6>إدارة الفرق</h6>
                                <small class="text-muted">الفرق والأعضاء</small>
                            </div>
                        </a>
                    </div>
                    {% endif %}

                    {% if is_team_manager %}
                    <!-- Team Manager Links -->
                    <div class="col-md-4">
                        <a href="{% url 'pending_approvals' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow position-relative">
                                <i class="fas fa-clipboard-check fs-1 text-warning mb-2"></i>
                                <h6>الطلبات المعلقة</h6>
                                <small class="text-muted">طلبات تغيير الحالة</small>
                                {% if pending_approvals_count > 0 %}
                                <span
                                    class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger">
                                    {{ pending_approvals_count }}
                                </span>
                                {% endif %}
                            </div>
                        </a>
                    </div>
                    <div class="col-md-4">
                        <a href="{% url 'admin_dashboard' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-tachometer-alt fs-1 text-primary mb-2"></i>
                                <h6>لوحة التحكم</h6>
                                <small class="text-muted">إحصائيات الفريق</small>
                            </div>
                        </a>
                    </div>
                    <div class="col-md-4">
                        <a href="{% url 'team_list' %}" class="text-decoration-none">
                            <div class="p-3 bg-light rounded text-center hover-shadow">
                                <i class="fas fa-users fs-1 text-info mb-2"></i>
                                <h6>فريقي</h6>
                                <small class="text-muted">أعضاء الفريق</small>
                            </div>
                        </a>
                    </div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endif %}

<div class="row my-5">
    <h3 class="fs-4 mb-3">المهام</h3>
    <div class="col">
        <div class="d-flex justify-content-between mb-3">
            <form class="d-flex" method="get">
                <input class="form-control me-2" type="search" placeholder="بحث في المهام..." name="q"
                    value="{{ request.GET.q|default:'' }}">
                <select class="form-select me-2" name="status" onchange="this.form.submit()">
                    <option value="all" {% if request.GET.status == 'all' %}selected{% endif %}>كل الحالات</option>
                    <option value="pending" {% if request.GET.status == 'pending' %}selected{% endif %}>قيد الانتظار
                    </option>
                    <option value="in_progress" {% if request.GET.status == 'in_progress' %}selected{% endif %}>جاري
                        التنفيذ</option>
                    <option value="done" {% if request.GET.status == 'done' %}selected{% endif %}>مكتملة</option>
                </select>
                <button class="btn btn-outline-primary" type="submit">بحث</button>
            </form>
            {% if user_permissions.can_add %}
            <a href="{% url 'task_create' %}" class="btn btn-primary">إضافة مهمة جديدة</a>
            {% endif %}
        </div>

        <div class="row">
            {% for task in tasks %}
            <div class="col-md-6 col-lg-4 mb-4">
                <div class="card task-card h-100">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="status-badge status-{{ task.status }}">{{ task.get_status_display }}</span>
                            <span class="badge bg-secondary">{{ task.get_priority_display }}</span>
                        </div>
                        <h5 class="card-title">{{ task.title }}</h5>
                        <p class="card-text text-muted">{{ task.description|truncatewords:20 }}</p>
                        {% if task.assigned_to %}
                        <p class="card-text mb-1"><small class="text-primary"><i class="fas fa-user me-1"></i> مسند إلى:
                                {{ task.assigned_to.get_full_name }}</small></p>
                        {% endif %}
                        <p class="card-text"><small class="text-muted"><i class="fas fa-calendar"></i> {{
                                task.due_date|date:"d M Y, H:i" }}</small></p>
                    </div>
                    <div class="card-footer bg-transparent border-top-0">
                        <div class="d-flex justify-content-end">
                            {% if user_permissions.can_view %}
                            <a href="{% url 'task_detail' task.pk %}" class="btn btn-sm btn-info me-2 text-white"
                                title="عرض">
                                <i class="fas fa-eye"></i>
                            </a>
                            {% endif %}
                            {% if user_permissions.can_edit %}
                            <a href="{% url 'task_update' task.pk %}" class="btn btn-sm btn-warning me-2 text-white"
                                title="تعديل">
                                <i class="fas fa-edit"></i>
                            </a>
                            {% endif %}
                            {% if user_permissions.can_delete %}
                            <a href="{% url 'task_delete' task.pk %}" class="btn btn-sm btn-danger text-white"
                                title="حذف">
                                <i class="fas fa-trash"></i>
                            </a>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>
            {% empty %}
            <div class="col-12 text-center">
                <p>لا توجد مهام.</p>
            </div>
            {% endfor %}
        </div>
    </div>
</div>
{% endblock %}
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Successfully wrote to {file_path}")
