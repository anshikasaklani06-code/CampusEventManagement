from django.contrib import admin
from .models import *

admin.site.register(StudentProfile)
admin.site.register(Event)
admin.site.register(Registration)
admin.site.register(Attendance)
admin.site.register(Feedback)