from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    max_units = models.IntegerField(default=20)
    student_id = models.CharField(max_length=15, default="11")
    national_id = models.CharField(max_length=10, default="سس")
    first_name = models.CharField(max_length=50, default="نام نامشخص")
    last_name = models.CharField(max_length=50, default="نام خانوادگی نامشخص")
    address = models.TextField(default="آدرس نامشخص")
    phone_number = models.CharField(max_length=15, default="شماره تماس نامشخص")
    fixed_fee = models.DecimalField(max_digits=10, decimal_places=2, default=500000)  # شهریه ثابت دانشجو
    reshteh = models.CharField(max_length=50, default='  ')
    father = models.CharField(max_length=50, default=' ')

    def __str__(self):
        return self.first_name + " " + self.last_name

    def calculate_total_debt(self):
        """محاسبه کل بدهی دانشجو (شهریه ثابت + مجموع شهریه متغیر دروس ثبت‌نام شده)"""
        enrolled_courses_fees = Enrollment.objects.filter(student=self).aggregate(
            total=models.Sum('course__fees')
        )['total'] or Decimal('0')

        print(f"شهریه متغیر کل دروس انتخاب‌شده: {enrolled_courses_fees}")  # برای دیباگ

        return self.fixed_fee + enrolled_courses_fees


class Course(models.Model):
    code = models.CharField(max_length=10, default="بدون کد درس")
    name = models.CharField(max_length=100, default="نام درس نامشخص")
    units = models.IntegerField(default=3)
    day = models.CharField(max_length=10, default="Saturday")
    start_time = models.TimeField(default="09:00:00")
    end_time = models.TimeField(default="10:30:00")
    prerequisites = models.ManyToManyField('self', symmetrical=False, blank=True)
    schedule = models.CharField(max_length=100, default="نامشخص")
    location = models.CharField(max_length=100, default="نامشخص")
    professor = models.CharField(max_length=100, default="نامشخص")
    fees = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)  # فقط شهریه متغیر
    zarfiat = models.IntegerField(default=50)

    def __str__(self):
        return f"{self.code} - {self.name}"

class Enrollment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    course_code = models.CharField(max_length=10, blank=True)  # ← اسم دیگه
    is_finalized = models.BooleanField(default=False)
    grade = models.FloatField(null=True, blank=True)

    def save(self, *args, **kwargs):
        # خودکار از course پر کن
        if not self.course_code and self.course:
            self.course_code = self.course.code
        super().save(*args, **kwargs)

class Payment(models.Model):
        student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
        amount = models.DecimalField(max_digits=10, decimal_places=2)
        payment_date = models.DateTimeField(auto_now_add=True)
        tracking_code = models.CharField(max_length=20, unique=True)
        is_successful = models.BooleanField(default=False)

        def save(self, *args, **kwargs):
            if not self.tracking_code:
                self.tracking_code = f"PAY-{self.student.student_id}-{timezone.now().strftime('%Y%m%d%H%M%S')}"
            super().save(*args, **kwargs)

        def __str__(self):
            return f"{self.student} - {self.amount} - {self.tracking_code}"