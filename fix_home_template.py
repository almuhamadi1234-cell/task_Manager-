
import os

file_path = r'e:\Taskmanger_pro\backend\custom_admin\templates\custom_admin\home.html'

content = """{% extends 'custom_admin/base_admin.html' %}

{% block title %}الرئيسية{% endblock %}

{% block content %}
<div class="container-fluid">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="h3 text-gray-800">
            {% if is_team_manager %}
            لوحة تحكم مشرف الفريق - {{ team_name }}
            {% else %}
            نظرة عامة على النظام
            {% endif %}
        </h2>
        <button class="btn btn-primary"><i class="fas fa-download me-2"></i> تقرير سريع</button>
    </div>

    <!-- Quick Stats Row -->
    <div class="row g-4 mb-4">
        <!-- Users Card -->
        <div class="col-xl-3 col-md-6">
            <div class="card card-stat bg-primary text-white h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center">
                        <div class="me-3">
                            <div class="text-white-50 small text-uppercase fw-bold">
                                {% if is_team_manager %}أعضاء الفريق{% else %}المستخدمين{% endif %}
                            </div>
                            <div class="Display-6 fw-bold">{{ total_users }}</div>
                            <small class="text-white-50">
                                {% if is_team_manager %}عضو في الفريق{% else %}مسجلين في النظام{% endif %}
                            </small>
                        </div>
                        <i class="fas fa-users icon-box"></i>
                    </div>
                </div>
            </div>
        </div>

        <!-- Total Tasks Card -->
        <div class="col-xl-3 col-md-6">
            <div class="card card-stat bg-success text-white h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center">
                        <div class="me-3">
                            <div class="text-white-50 small text-uppercase fw-bold">
                                {% if is_team_manager %}مهام الفريق{% else %}إجمالي المهام{% endif %}
                            </div>
                            <div class="Display-6 fw-bold">{{ total_tasks }}</div>
                            <small class="text-white-50">
                                {% if is_team_manager %}مسندة للأعضاء{% else %}+{{ new_tasks_month }} هذا الشهر{% endif %}
                            </small>
                        </div>
                        <i class="fas fa-clipboard-list icon-box"></i>
                    </div>
                </div>
            </div>
        </div>

        <!-- Pending Tasks Card -->
        <div class="col-xl-3 col-md-6">
            <div class="card card-stat bg-warning text-dark h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center">
                        <div class="me-3">
                            <div class="text-black-50 small text-uppercase fw-bold">قيد الانتظار</div>
                            <div class="Display-6 fw-bold">{{ pending_tasks }}</div>
                            <small class="text-black-50">تحتاج متابعة</small>
                        </div>
                        <i class="fas fa-clock icon-box"></i>
                    </div>
                </div>
            </div>
        </div>

        <!-- Attachments Card -->
        <div class="col-xl-3 col-md-6">
            <div class="card card-stat bg-info text-white h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-center">
                        <div class="me-3">
                            <div class="text-white-50 small text-uppercase fw-bold">
                                {% if is_team_manager %}الأعضاء النشطين{% else %}المرفقات{% endif %}
                            </div>
                            <div class="Display-6 fw-bold">
                                {% if is_team_manager %}{{ active_members }}{% else %}{{ total_attachments }}{% endif %}
                            </div>
                            <small class="text-white-50">
                                {% if is_team_manager %}لديهم مهام{% else %}ملف مرفوع{% endif %}
                            </small>
                        </div>
                        <i class="fas fa-file-upload icon-box"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Detailed Breakdown Row -->
    <div class="row g-4">
        <div class="col-lg-8">
            <div class="card shadow mb-4">
                <div class="card-header py-3">
                    <h6 class="m-0 fw-bold text-primary">إحصائيات المهام</h6>
                </div>
                <div class="card-body">
                    <div class="row text-center">
                        <div class="col-4 border-end">
                            <h4 class="text-warning">{{ pending_tasks }}</h4>
                            <p class="text-muted">بالانتظار</p>
                        </div>
                        <div class="col-4 border-end">
                            <h4 class="text-info">{{ in_progress_tasks }}</h4>
                            <p class="text-muted">جاري التنفيذ</p>
                        </div>
                        <div class="col-4">
                            <h4 class="text-success">{{ done_tasks }}</h4>
                            <p class="text-muted">مكتملة</p>
                        </div>
                    </div>
                    <!-- Placeholder for Chart -->
                    <div class="mt-4 p-5 bg-light text-center rounded text-muted">
                        <i class="fas fa-chart-area fa-3x mb-3"></i>
                        <p>مساحة للرسم البياني (المرحلة 4)</p>
                    </div>
                </div>
            </div>
        </div>

        <div class="col-lg-4">
            <div class="card shadow mb-4">
                <div class="card-header py-3">
                    <h6 class="m-0 fw-bold text-primary">تنبيهات النظام</h6>
                </div>
                <div class="card-body">
                    <ul class="list-group list-group-flush">
                        <li class="list-group-item d-flex justify-content-between align-items-center">
                            حسابات جديدة
                            <span class="badge bg-danger rounded-pill">0</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between align-items-center">
                            مهام متأخرة
                            <span class="badge bg-warning text-dark rounded-pill">3</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between align-items-center">
                            بلاغات
                            <span class="badge bg-secondary rounded-pill">0</span>
                        </li>
                    </ul>
                </div>
            </div>
        </div>
    </div>

</div>
{% endblock %}"""

try:
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Successfully wrote to {file_path}")
except Exception as e:
    print(f"Error writing file: {e}")
