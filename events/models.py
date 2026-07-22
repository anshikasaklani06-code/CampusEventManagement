from django.db import models
from django.contrib.auth.models import User


# ==========================================
# Student Profile
# ==========================================

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    roll_number = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    year = models.PositiveIntegerField()

    def __str__(self):
        return self.user.get_full_name() or self.user.username


# ==========================================
# Event
# ==========================================

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    venue = models.CharField(max_length=200)

    date = models.DateField()
    time = models.TimeField()

    capacity = models.PositiveIntegerField()

    poster = models.ImageField(
        upload_to="posters/",
        blank=True,
        null=True
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.title


# ==========================================
# Registration
# ==========================================

class Registration(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    registration_date = models.DateTimeField(
        auto_now_add=True
    )

    qr_code = models.ImageField(
        upload_to="qrcodes/",
        blank=True,
        null=True
    )

    checked_in = models.BooleanField(
        default=False
    )

    class Meta:
        unique_together = ("student", "event")

    def __str__(self):
        return f"{self.student.username} - {self.event.title}"

# ==========================================
# Attendance
# ==========================================

class Attendance(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    attended = models.BooleanField(
        default=False
    )

    scanned_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = ("student", "event")

    def __str__(self):
        return f"{self.student.username} - {self.event.title}"


# ==========================================
# Feedback
# ==========================================

class Feedback(models.Model):
    registration = models.OneToOneField(
        Registration,
        on_delete=models.CASCADE
    )

    rating = models.IntegerField()

    comments = models.TextField()

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.registration.student.username
    
# ==========================================
# Certificate
# ==========================================

class Certificate(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    certificate_id = models.CharField(
        max_length=50,
        unique=True
    )

    generated_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.certificate_id