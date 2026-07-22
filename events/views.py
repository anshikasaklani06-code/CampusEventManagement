import os

from django.conf import settings

from reportlab.platypus import Image

from reportlab.graphics.shapes import Drawing, Rect

from reportlab.lib.colors import navy
from reportlab.platypus import Image
from reportlab.lib.colors import navy
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph

from openpyxl import Workbook
from django.http import HttpResponse
import json
import qrcode

from io import BytesIO

from django.core.files import File
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm

from .models import (
    Event,
    StudentProfile,
    Registration,
    Attendance,
)
from django.db.models import Q

from .forms import StudentRegistrationForm, EventForm


# ======================================================
# Home Page
# ======================================================

def home(request):
    return render(request, "home.html")


# ======================================================
# Student Registration
# ======================================================

def register(request):

    if request.method == "POST":

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            user.first_name = form.cleaned_data["first_name"]
            user.last_name = form.cleaned_data["last_name"]
            user.email = form.cleaned_data["email"]

            user.save()

            StudentProfile.objects.create(
                user=user,
                roll_number=form.cleaned_data["roll_number"],
                department=form.cleaned_data["department"],
                year=form.cleaned_data["year"],
            )

            login(request, user)

            return redirect("home")

    else:

        form = StudentRegistrationForm()

    return render(
        request,
        "register.html",
        {
            "form": form
        }
    )


# ======================================================
# Login
# ======================================================

def user_login(request):

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            login(request, form.get_user())

            return redirect("home")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "login.html",
        {
            "form": form
        }
    )


# ======================================================
# Logout
# ======================================================

def user_logout(request):

    logout(request)

    return redirect("home")


# ======================================================
# Event List
# ======================================================

def event_list(request):

    events = Event.objects.all().order_by("date")

    return render(
        request,
        "events/event_list.html",
        {
            "events": events
        }
    )


# ======================================================
# Event Detail
# ======================================================

def event_detail(request, id):

    event = get_object_or_404(Event, id=id)

    return render(
        request,
        "events/event_detail.html",
        {
            "event": event
        }
    )


# ======================================================
# Create Event
# ======================================================

@login_required
def create_event(request):

    if not request.user.is_staff:
        return redirect("home")

    if request.method == "POST":

        form = EventForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            event = form.save(commit=False)

            event.created_by = request.user

            event.save()

            return redirect("events")

    else:

        form = EventForm()

    return render(
        request,
        "events/create_event.html",
        {
            "form": form
        }
    )


# ======================================================
# Register For Event
# ======================================================

@login_required
def register_event(request, id):

    event = get_object_or_404(Event, id=id)

    registration, created = Registration.objects.get_or_create(
        student=request.user,
        event=event
    )

    if created:

        # JSON QR Data
        qr_data = json.dumps({
            "username": request.user.username,
            "event_id": event.id
        })

        qr = qrcode.make(qr_data)

        buffer = BytesIO()

        qr.save(buffer, format="PNG")

        filename = f"{request.user.username}_{event.id}.png"

        registration.qr_code.save(
            filename,
            File(buffer),
            save=True
        )

        message = "Successfully registered!"

    else:

        message = "You are already registered."

    return render(
        request,
        "events/register_success.html",
        {
            "event": event,
            "registration": registration,
            "message": message,
        },
    )


# ======================================================
# Attendance API
# ======================================================

@login_required
def mark_attendance(request):

    if not request.user.is_staff:

        return JsonResponse({
            "status": "error",
            "message": "Permission Denied"
        })

    if request.method == "POST":

        data = json.loads(request.body)

        username = data["username"]
        event_id = data["event_id"]

        student = User.objects.get(
            username=username
        )

        event = Event.objects.get(
            id=event_id
        )

        attendance, created = Attendance.objects.get_or_create(
            student=student,
            event=event
        )

        attendance.attended = True

        attendance.save()

        return JsonResponse({
            "status": "success",
            "message": "Attendance Marked Successfully"
        })

    return JsonResponse({
        "status": "error"
    })


# ======================================================
# Attendance Scanner
# ======================================================

@login_required
def attendance_scanner(request):

    if not request.user.is_staff:
        return redirect("home")

    events = Event.objects.all().order_by("date")

    return render(
        request,
        "events/attendance.html",
        {
            "events": events
        }
    )
    
# ======================================================
# Student Dashboard
# ======================================================

@login_required
def dashboard(request):

    registrations = Registration.objects.filter(
        student=request.user
    ).select_related("event")

    attendances = Attendance.objects.filter(
        student=request.user,
        attended=True
    )

    context = {
        "registrations": registrations,
        "attendances": attendances,
    }

    return render(
        request,
        "events/dashboard.html",
        context
    )
    
# ======================================================
# Admin Dashboard
# ======================================================

@login_required
def admin_dashboard(request):

    if not request.user.is_staff:
        return redirect("home")

    total_students = StudentProfile.objects.count()

    total_events = Event.objects.count()

    total_registrations = Registration.objects.count()

    total_attendance = Attendance.objects.filter(
        attended=True
    ).count()

    recent_events = Event.objects.order_by("-date")[:5]

    recent_registrations = Registration.objects.select_related(
        "student",
        "event"
    ).order_by("-registration_date")[:5]

    context = {
    "total_students": total_students,
    "total_events": total_events,
    "total_registrations": total_registrations,
    "total_attendance": total_attendance,
    "recent_events": recent_events,
    "recent_registrations": recent_registrations,

    # Data for Charts
    "pending_attendance": total_registrations - total_attendance,
    }

    return render(
        request,
        "events/admin_dashboard.html",
        context
    )
    
# ======================================================
# Attendance Report
# ======================================================

@login_required
def attendance_report(request):

    if not request.user.is_staff:
        return redirect("home")

    attendance_list = Attendance.objects.select_related(
        "student",
        "event"
    ).order_by("-scanned_at")

    search = request.GET.get("search")

    if search:

        attendance_list = attendance_list.filter(

            Q(student__username__icontains=search) |
            Q(student__first_name__icontains=search) |
            Q(event__title__icontains=search)

        )

    event_id = request.GET.get("event")

    if event_id:

        attendance_list = attendance_list.filter(
            event_id=event_id
        )

    events = Event.objects.all()

    context = {

        "attendance_list": attendance_list,
        "events": events,
        "selected_event": event_id,
        "search": search,

    }

    return render(
        request,
        "events/attendance_report.html",
        context
    )

# ======================================================
# Export Attendance to Excel
# ======================================================

@login_required
def export_attendance_excel(request):

    if not request.user.is_staff:
        return redirect("home")

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance Report"

    # Header Row
    sheet.append([
        "Student",
        "Event",
        "Status",
        "Scanned At"
    ])

    attendance_list = Attendance.objects.select_related(
        "student",
        "event"
    ).order_by("-scanned_at")

    for attendance in attendance_list:

        student_name = (
            attendance.student.get_full_name()
            or attendance.student.username
        )

        status = "Present" if attendance.attended else "Absent"

        sheet.append([
            student_name,
            attendance.event.title,
            status,
            attendance.scanned_at.strftime("%d-%m-%Y %H:%M:%S")
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response["Content-Disposition"] = (
        'attachment; filename="attendance_report.xlsx"'
    )

    workbook.save(response)

    return response

# ======================================================
# Export Attendance to PDF
# ======================================================

@login_required
def export_attendance_pdf(request):

    if not request.user.is_staff:
        return redirect("home")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="attendance_report.pdf"'

    document = SimpleDocTemplate(response)

    elements = []

    styles = getSampleStyleSheet()

    title = Paragraph("<b>Campus Event Management</b><br/>Attendance Report", styles["Title"])

    elements.append(title)

    attendance_list = Attendance.objects.select_related(
        "student",
        "event"
    ).order_by("-scanned_at")

    data = [

        ["Student", "Event", "Status", "Scanned At"]

    ]

    for attendance in attendance_list:

        student = attendance.student.get_full_name() or attendance.student.username

        status = "Present" if attendance.attended else "Absent"

        data.append([

            student,

            attendance.event.title,

            status,

            attendance.scanned_at.strftime("%d-%m-%Y %H:%M")

        ])

    table = Table(data)

    table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), colors.darkblue),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, colors.black),

        ("BACKGROUND", (0,1), (-1,-1), colors.beige),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

        ("BOTTOMPADDING", (0,0), (-1,0), 10),

    ]))

    elements.append(table)

    document.build(elements)

    return response

# ======================================================
# Download Certificate
# ======================================================
@login_required
def download_certificate(request, event_id):

    import os
    from django.conf import settings
    from django.http import HttpResponse
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader

    event = get_object_or_404(Event, id=event_id)

    attendance = Attendance.objects.filter(
        student=request.user,
        event=event,
        attended=True
    ).first()

    if not attendance:
        return HttpResponse(
            "Certificate is available only after attendance is marked."
        )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="certificate_{event.id}.pdf"'
    )

    p = canvas.Canvas(response, pagesize=landscape(A4))

    width, height = landscape(A4)

    # =====================================================
    # BORDER
    # =====================================================

    border_color = HexColor("#0B3D91")

    p.setStrokeColor(border_color)
    p.setLineWidth(5)

    margin = 30

    p.rect(
        margin,
        margin,
        width - (2 * margin),
        height - (2 * margin)
    )

    # =====================================================
    # IMAGE PATHS
    # =====================================================

    logo = os.path.join(
        settings.BASE_DIR,
        "static",
        "images",
        "logo.png"
    )

    seal = os.path.join(
        settings.BASE_DIR,
        "static",
        "images",
        "gold_seal.png"
    )

    principal = os.path.join(
        settings.BASE_DIR,
        "static",
        "images",
        "principle_sign.png"
    )

    coordinator = os.path.join(
        settings.BASE_DIR,
        "static",
        "images",
        "coordinator_sign.png"
    )

    # =====================================================
    # LOGO
    # =====================================================

    if os.path.exists(logo):
        p.drawImage(
            ImageReader(logo),
            width / 2 - 35,
            height - 95,
            width=70,
            height=70,
            preserveAspectRatio=True,
            mask="auto"
        )

    # =====================================================
    # TITLE
    # =====================================================

    p.setFillColor(border_color)
    p.setFont("Helvetica-Bold", 28)

    p.drawCentredString(
        width / 2,
        height - 125,
        "CERTIFICATE OF PARTICIPATION"
    )

    # =====================================================
    # PRESENTED TO
    # =====================================================

    p.setFillColorRGB(0, 0, 0)

    p.setFont("Helvetica", 18)

    p.drawCentredString(
        width / 2,
        height - 160,
        "This Certificate is Proudly Presented To"
    )

    # =====================================================
    # STUDENT NAME
    # =====================================================

    student_name = request.user.get_full_name() or request.user.username

    p.setFont("Helvetica-Bold", 24)

    p.drawCentredString(
        width / 2,
        height - 200,
        student_name
    )

    # =====================================================
    # DESCRIPTION
    # =====================================================

    p.setFont("Helvetica", 18)

    p.drawCentredString(
        width / 2,
        height - 235,
        "For Successfully Participating In"
    )

    # =====================================================
    # EVENT NAME
    # =====================================================

    p.setFillColor(border_color)

    p.setFont("Helvetica-Bold", 25)

    p.drawCentredString(
        width / 2,
        height - 275,
        event.title
    )

    p.setFillColorRGB(0, 0, 0)

    # =====================================================
    # EVENT DATE
    # =====================================================

    p.setFont("Helvetica", 16)

    p.drawCentredString(
        width / 2,
        height - 305,
        f"Event Date : {event.date}"
    )

    # =====================================================
    # CERTIFICATE ID
    # =====================================================

    certificate_id = f"CERT-{event.id}-{request.user.id}"

    p.drawCentredString(
        width / 2,
        height - 330,
        f"Certificate ID : {certificate_id}"
    )

    # =====================================================
    # GOLD SEAL
    # =====================================================

    if os.path.exists(seal):
        p.drawImage(
            ImageReader(seal),
            width / 2 - 30,
            85,
            width=60,
            height=60,
            preserveAspectRatio=True,
            mask="auto"
        )

    # =====================================================
    # PRINCIPAL SIGNATURE
    # =====================================================

    if os.path.exists(principal):
        p.drawImage(
            ImageReader(principal),
            120,
            80,
            width=100,
            height=40,
            preserveAspectRatio=True,
            mask="auto"
        )

    p.line(
        95,
        70,
        245,
        70
    )

    p.setFont("Helvetica-Bold", 13)

    p.drawCentredString(
        170,
        52,
        "Principal"
    )

    # =====================================================
    # COORDINATOR SIGNATURE
    # =====================================================

    if os.path.exists(coordinator):
        p.drawImage(
            ImageReader(coordinator),
            width - 220,
            80,
            width=100,
            height=40,
            preserveAspectRatio=True,
            mask="auto"
        )

    p.line(
        width - 245,
        70,
        width - 95,
        70
    )

    p.drawCentredString(
        width - 170,
        52,
        "Event Coordinator"
    )

    # =====================================================
    # FOOTER
    # =====================================================

    p.setFont("Helvetica-Bold", 16)

    p.drawCentredString(
        width / 2,
        30,
        "Campus Event Management System"
    )

    # =====================================================
    # FINISH
    # =====================================================

    p.showPage()
    p.save()

    return response