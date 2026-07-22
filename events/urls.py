from django.urls import path
from . import views

urlpatterns = [

    # ==========================
    # Home
    # ==========================
    path(
        "",
        views.home,
        name="home"
    ),

    # ==========================
    # Authentication
    # ==========================
    path(
        "register/",
        views.register,
        name="register"
    ),

    path(
        "login/",
        views.user_login,
        name="login"
    ),

    path(
        "logout/",
        views.user_logout,
        name="logout"
    ),

    # ==========================
    # Student Dashboard
    # ==========================
    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),

    # ==========================
    # Admin Dashboard
    # ==========================
    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),

    # ==========================
    # Events
    # ==========================
    path(
        "events/",
        views.event_list,
        name="events"
    ),

    path(
        "event/<int:id>/",
        views.event_detail,
        name="event_detail"
    ),

    path(
        "create-event/",
        views.create_event,
        name="create_event"
    ),

    # ==========================
    # Event Registration
    # ==========================
    path(
        "event/<int:id>/register/",
        views.register_event,
        name="register_event"
    ),
    
    path(
    "certificate/<int:event_id>/",
    views.download_certificate,
    name="download_certificate"
    ),

    # ==========================
    # Attendance
    # ==========================
    path(
        "attendance/",
        views.attendance_scanner,
        name="attendance"
    ),

    path(
        "mark-attendance/",
        views.mark_attendance,
        name="mark_attendance"
    ),
    
    path(
    "attendance-report/",
    views.attendance_report,
    name="attendance_report"
    ),
    
    path(
    "attendance-report/excel/",
    views.export_attendance_excel,
    name="export_attendance_excel"
    ),
    
    path(
    "attendance-report/pdf/",
    views.export_attendance_pdf,
    name="export_attendance_pdf"
    ),
]