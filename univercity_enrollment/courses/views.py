from .models import StudentProfile
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.shortcuts import redirect
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import Course, Enrollment, StudentProfile
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
import re
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentProfile, Payment
import random
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import render
from .models import StudentProfile
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CourseSelectionForm, RegisterForm
from .models import StudentProfile, Course, Enrollment
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentProfile, Course, Enrollment
from .forms import CourseSelectionForm, RegisterForm
from django.contrib.auth import login, authenticate
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Enrollment, StudentProfile
import logging
logger = logging.getLogger(__name__)

from django.http import JsonResponse
from django.contrib import messages
import logging


from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Enrollment, StudentProfile

from django.shortcuts import render

import json

import json
from django.views.decorators.csrf import csrf_exempt

import json
from django.http import JsonResponse
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json


@login_required
def select_courses(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        return JsonResponse({"success": False, "error": "پروفایل دانشجویی یافت نشد."}, status=404)

    if request.method == 'POST':
        try:
            # دریافت داده‌های JSON از درخواست
            body = json.loads(request.body.decode('utf-8'))
            course_id = body.get('course_id', None)  # دریافت شناسه درس انتخاب شده توسط دانشجو
        except json.JSONDecodeError:
            return JsonResponse({"success": False, "error": "فرمت داده‌های ارسال‌شده نامعتبر است."}, status=400)

        if not course_id:
            return JsonResponse({"success": False, "error": "شناسه درس ارسال نشده است."}, status=400)

        print(f"Received course ID: {course_id}")  # برای دیباگ

        try:
            # دریافت درس انتخاب‌شده بر اساس شناسه
            course = Course.objects.get(id=course_id)

            # بررسی ظرفیت درس
            if course.zarfiat <= 0:
                return JsonResponse({"success": False, "error": f"ظرفیت درس '{course.name}' تکمیل است."}, status=400)

            # بررسی اینکه آیا دانشجو قبلاً این درس را انتخاب کرده است
            if Enrollment.objects.filter(student=student_profile, course=course).exists():
                return JsonResponse({"success": False, "error": f"درس '{course.name}' قبلاً انتخاب شده است."},
                                    status=400)

            # بررسی پیش‌نیازها
            prerequisites = course.prerequisites.all()
            missing_prerequisites = []
            for prereq in prerequisites:
                previous_enrollment = Enrollment.objects.filter(student=student_profile, course=prereq).first()
                if not previous_enrollment or previous_enrollment.grade < 10:  # بررسی نمره حداقل
                    missing_prerequisites.append(prereq.name)

            if missing_prerequisites:
                return JsonResponse({
                    "success": False,
                    "error": f"پیش‌نیازهای رعایت نشده: {', '.join(missing_prerequisites)} برای درس '{course.name}'."
                }, status=400)

            # ثبت درس و کاهش ظرفیت
            Enrollment.objects.create(student=student_profile, course=course)
            course.zarfiat -= 1
            course.save()

            # محاسبه بدهی جدید
            new_debt = student_profile.calculate_total_debt()

            return JsonResponse({
                "success": True,
                "message": f"درس '{course.name}' با موفقیت ثبت شد.",
                "course": {
                    "id": course.id,
                    "name": course.name,
                    "code": course.code,
                    "units": course.units,
                    "zarfiat_baqimandeh": course.zarfiat
                },
                "new_debt": str(new_debt)  # اضافه کردن بدهی جدید به پاسخ
            })

        except Course.DoesNotExist:
            return JsonResponse({"success": False, "error": "درس با این شناسه پیدا نشد."}, status=404)

    # نمایش لیست دروس انتخاب‌شده
    enrollments = Enrollment.objects.filter(student=student_profile)
    total_debt = student_profile.calculate_total_debt()

    return render(request, 'courses/select_courses.html', {
        'enrollments': enrollments,
        'student_id': student_profile.student_id,
        'total_units': sum(e.course.units for e in enrollments),
        'total_fees': total_debt,  # استفاده از متد calculate_total_debt برای محاسبه کل بدهی
        'fixed_fee': student_profile.fixed_fee,  # شهریه ثابت
        'variable_fees': sum(e.course.fees for e in enrollments),  # جمع شهریه متغیر دروس
    })


@login_required
def delete_enrollment(request, enrollment_id):
    try:
        enrollment = Enrollment.objects.get(id=enrollment_id)
        course = enrollment.course

        enrollment.delete()

        # افزایش ظرفیت درس
        course.zarfiat += 1
        course.save()

        messages.success(request, f"درس '{course.name}' با موفقیت حذف شد.")
    except Enrollment.DoesNotExist:
        messages.error(request, "مشکلی در حذف درس رخ داد.")
    return redirect('select_courses')



@login_required
def search_course(request):
    if request.method == 'GET':
        course_code = request.GET.get('code', '').strip()

        if not course_code:
            return JsonResponse({"error": "کد درس را وارد کنید."}, status=400)

        courses = Course.objects.filter(code__icontains=course_code)

        if not courses.exists():
            return JsonResponse({"error": "درسی با این کد یافت نشد."}, status=404)

        course_data = [
            {
                "id": course.id,  # این خط را اضافه کنید
                "code": course.code,
                "name": course.name,
                "schedule": course.schedule,
                "location": course.location,
                "professor": course.professor,
                "zarfiat": course.zarfiat,
                "units": course.units,
                "fees": float(course.fees),
            }
            for course in courses
        ]
        return JsonResponse({"courses": course_data})
@login_required
def finalize_selection(request):
    student_profile = StudentProfile.objects.get(user=request.user)
    enrollments = Enrollment.objects.filter(student=student_profile)
    errors = []

    if request.method == 'POST':
        total_units = sum(e.course.units for e in enrollments)
        if total_units < 12:
            errors.append("مجموع واحدهای انتخاب‌شده از سقف مجاز کمتر است.")

        for enrollment in enrollments:
            course = enrollment.course
            for prereq in course.prerequisites.all():
                if not Enrollment.objects.filter(student=student_profile, course=prereq).exists():
                    errors.append(f"پیش‌نیاز '{prereq.name}' برای درس '{course.name}' رعایت نشده است.")

            for other in enrollments:
                if course != other.course and course.day == other.course.day:
                    if not (course.end_time <= other.course.start_time or course.start_time >= other.course.end_time):
                        errors.append(f"درس '{course.name}' با درس '{other.course.name}' تداخل زمانی دارد.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return redirect('select_courses')

        messages.success(request, 'ثبت نهایی انجام شد!')
        return redirect('select_courses')
#     ##############################################################################################





#    بخش ادمین
@staff_member_required
def admin_panel(request):
    students = StudentProfile.objects.all()  # لیست تمام دانشجویان
    selected_student = None
    student_enrollments = []

    if request.method == 'POST':
        # حذف درس از لیست دروس (جدول Course)
        if 'delete_admin_course' in request.POST:
            course_id = request.POST.get('course_id')
            try:
                course = Course.objects.get(id=course_id)
                course.delete()
                messages.success(request, f"درس '{course.name}' با موفقیت حذف شد.")
            except Course.DoesNotExist:
                messages.error(request, "درس پیدا نشد.")

    # جستجوی دانشجو بر اساس شماره دانشجویی
    if 'student_id' in request.GET:
        try:
            selected_student = StudentProfile.objects.get(student_id=request.GET['student_id'])
            student_enrollments = Enrollment.objects.filter(student=selected_student)
        except StudentProfile.DoesNotExist:
            messages.error(request, "دانشجویی با این شماره پیدا نشد.")

    courses = Course.objects.all()

    if request.method == 'POST':
        # افزودن درس به دانشجو
        if 'add_course' in request.POST:
            course_id = request.POST.get('course_id')
            try:
                course = Course.objects.get(id=course_id)
                if not Enrollment.objects.filter(student=selected_student, course=course).exists():
                    Enrollment.objects.create(student=selected_student, course=course)
                    messages.success(request, f"درس '{course.name}' با موفقیت اضافه شد.")
                else:
                    messages.error(request, "این درس قبلاً برای این دانشجو ثبت شده است.")
            except Course.DoesNotExist:
                messages.error(request, "درس پیدا نشد.")

        # حذف درس از دانشجو
        elif 'delete_enrollment' in request.POST:
            enrollment_id = request.POST.get('enrollment_id')
            try:
                enrollment = Enrollment.objects.get(id=enrollment_id)
                enrollment.delete()
                messages.success(request, f"درس '{enrollment.course.name}' با موفقیت حذف شد.")
            except Enrollment.DoesNotExist:
                messages.error(request, "مشکلی در حذف درس رخ داد.")

        # ثبت یا به‌روزرسانی نمره برای درس
        elif 'update_grade' in request.POST:
            enrollment_id = request.POST.get('enrollment_id')
            grade = request.POST.get('grade')
            try:
                enrollment = Enrollment.objects.get(id=enrollment_id)
                enrollment.grade = grade
                enrollment.save()
                messages.success(request, f"نمره برای درس '{enrollment.course.name}' به‌روزرسانی شد.")
            except Enrollment.DoesNotExist:
                messages.error(request, "این درس یافت نشد.")

    return render(request, 'admin/admin_panel.html', {
        'students': students,
        'selected_student': selected_student,
        'enrollments': student_enrollments,
        'courses': courses,
    })
@staff_member_required
def add_course(request):
    if request.method == 'POST':
        code = request.POST['code']
        name = request.POST['name']
        units = int(request.POST['units'])
        day = request.POST['day']
        start_time = request.POST['start_time']
        end_time = request.POST['end_time']
        schedule = request.POST['schedule']
        location = request.POST['location']
        professor = request.POST['professor']
        fees = float(request.POST['fees'])
        prerequisite_codes = request.POST.getlist('prerequisites')  # دریافت کدهای درس‌های پیش‌نیاز
        zarfiat=int(request.POST['zarfiat'])

        course = Course.objects.create(
            code=code,
            name=name,
            units=units,
            day=day,
            start_time=start_time,
            end_time=end_time,
            schedule=schedule,
            location=location,
            professor=professor,
            fees=fees,
            zarfiat=zarfiat
        )

        # اضافه کردن پیش‌نیازها
        prerequisites = Course.objects.filter(code__in=prerequisite_codes)
        course.prerequisites.set(prerequisites)

        messages.success(request, 'درس جدید با موفقیت اضافه شد!')

    return redirect('admin_panel') ####################################################################################


from django.db.models import Sum

from django.db.models import Sum

@staff_member_required
def manage_students(request):
    students = StudentProfile.objects.all()
    selected_student = None
    student_enrollments = Enrollment.objects.none()  # مقدار اولیه به عنوان QuerySet خالی

    if 'student_id' in request.GET:
        try:
            selected_student = StudentProfile.objects.get(student_id=request.GET['student_id'])
            student_enrollments = Enrollment.objects.filter(student=selected_student).select_related('course')
        except StudentProfile.DoesNotExist:
            messages.error(request, "دانشجویی با این شماره پیدا نشد.")

    if request.method == 'POST':
        # افزودن درس به دانشجو با کد درس
        if 'add_course' in request.POST:
            course_code = request.POST.get('course_code')
            try:
                course = Course.objects.get(code=course_code)
                if not Enrollment.objects.filter(student=selected_student, course=course).exists():
                    Enrollment.objects.create(student=selected_student, course=course)
                    messages.success(request, f"درس '{course.name}' با موفقیت اضافه شد.")
                else:
                    messages.error(request, "این درس قبلاً برای این دانشجو ثبت شده است.")
            except Course.DoesNotExist:
                messages.error(request, "درس با این کد پیدا نشد.")

        # ثبت نمره
        elif 'update_grade' in request.POST:
            enrollment_id = request.POST.get('enrollment_id')
            grade = request.POST.get('grade')
            try:
                enrollment = Enrollment.objects.get(id=enrollment_id)
                enrollment.grade = grade
                enrollment.save()
                messages.success(request, f"نمره برای درس '{enrollment.course.name}' به‌روزرسانی شد.")
            except Enrollment.DoesNotExist:
                messages.error(request, "این درس یافت نشد.")

    # محاسبه معدل
    total_grade_points = 0
    total_units = 0

    for enrollment in student_enrollments.exclude(grade__isnull=True):
        total_grade_points += enrollment.grade * enrollment.course.units
        total_units += enrollment.course.units

    gpa = total_grade_points / total_units if total_units > 0 else 0

    return render(request, 'admin/manage_sudents.html', {
        'students': students,
        'selected_student': selected_student,
        'enrollments': student_enrollments,
        'gpa': gpa,
    })
# بخش ورود و ثبت نام
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_staff:  # بررسی اینکه کاربر مدیر است
                    return redirect('admin_panel')  # هدایت مدیر به پنل مدیریت
                else:
                    return redirect('sd')  # هدایت دانشجو به پرتال دانشجویی
        messages.error(request, "نام کاربری یا رمز عبور اشتباه است.")
    else:
        form = AuthenticationForm()
    return render(request, 'login/login_signup.html', {'form': form, 'page': 'login'})

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)  # فرض بر این است که کلاس فرم را با اصلاحات موردنظر استفاده می‌کنید.
        if form.is_valid():
            try:
                user = form.save()  # ذخیره کاربر
                messages.success(request, "ثبت نام با موفقیت انجام شد! اکنون وارد شوید.")
                return redirect('login')  # هدایت به صفحه لاگین
            except ValueError as e:
                messages.error(request, str(e))  # نمایش پیام خطا در صورت بروز مشکل در ذخیره پروفایل
        else:
            for field in form.errors:
                for error in form.errors[field]:
                    messages.error(request, f"{field}: {error}")
            messages.error(request, "مشکلی در ثبت نام وجود دارد.")
    else:
        form = RegisterForm()  # فرم را خالی نمایش می‌دهید.

    return render(request, 'login/login_signup.html', {'form': form, 'page': 'register'})  # در صورت خطا کاربر در همان صفحه باقی می‌ماند.

# بخش مدیریت کاربران






# بخش ایجاد کاربر توسط ادمین
from django.contrib.auth.models import User


@staff_member_required
def create_user(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        fixed_fee = request.POST.get('fixed_fee')
        national_id = request.POST.get('national_id')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        address = request.POST.get('address')
        phone_number = request.POST.get('phone_number')
        reshteh = request.POST.get('reshteh')  # فیلد رشته
        father = request.POST.get('father')  # فیلد نام پدر

        # اعتبارسنجی شماره دانشجویی، کد ملی و شماره تماس (فقط عدد)
        if not student_id or not student_id.isdigit():
            messages.error(request, "شماره دانشجویی باید فقط شامل اعداد باشد.")
        elif not national_id or not national_id.isdigit() or len(national_id) != 10:
            messages.error(request, "کد ملی باید فقط شامل 10 رقم باشد.")
        elif not phone_number or not phone_number.isdigit():
            messages.error(request, "شماره تماس باید فقط شامل اعداد باشد.")

        # اعتبارسنجی نام، نام خانوادگی و رشته (فقط حروف فارسی)
        elif not first_name or not re.match(r'^[\u0600-\u06FF\s]+$', first_name):
            messages.error(request, "نام باید فقط شامل حروف فارسی باشد.")
        elif not last_name or not re.match(r'^[\u0600-\u06FF\s]+$', last_name):
            messages.error(request, "نام خانوادگی باید فقط شامل حروف فارسی باشد.")
        elif not reshteh or not re.match(r'^[\u0600-\u06FF\s]+$', reshteh):
            messages.error(request, "رشته باید فقط شامل حروف فارسی باشد.")

        # اعتبارسنجی آدرس (زبان فارسی)
        elif not address or not re.search(r'[\u0600-\u06FF]', address):
            messages.error(request, "آدرس باید به زبان فارسی باشد.")

        # بررسی وجود کاربر با همان کد ملی یا کد دانشجویی
        elif StudentProfile.objects.filter(student_id=student_id).exists():
            messages.error(request, "کد دانشجویی قبلاً ثبت شده است.")
        elif StudentProfile.objects.filter(national_id=national_id).exists():
            messages.error(request, "کد ملی قبلاً ثبت شده است.")
        else:
            # ایجاد کاربر جدید در مدل User
            user = User.objects.create_user(username=student_id, first_name=first_name, last_name=last_name)

            # ایجاد پروفایل دانشجو
            StudentProfile.objects.create(
                user=user,
                student_id=student_id,
                national_id=national_id,
                first_name=first_name,
                last_name=last_name,
                address=address,
                phone_number=phone_number,
                reshteh=reshteh,
                father=father,
                fixed_fee=fixed_fee,
            )
            messages.success(request, f"کاربر با نام {first_name} {last_name} با موفقیت ایجاد شد.")
            return redirect('manage_students')  # بازگشت به صفحه مدیریت دانشجویان

    return render(request, 'admin/cu.html')
# ########################################################





# پنل دانشجو
@login_required
def student_dashboard(request):
    student_profile = request.user.studentprofile
    # سایر کدها
    return render(request, 'dashbord/sd.html',{'student' :student_profile})
# ####################################################################################





# بخش پرداخت
@login_required
def payment_page(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, "پروفایل دانشجویی یافت نشد")
        return redirect('sd')

    # دریافت 5 پرداخت آخر دانشجو
    payment_history = Payment.objects.filter(
        student=student_profile
    ).order_by('-payment_date')[:5]

    return render(request, 'pay/payment_page.html', {
        'student_profile': student_profile,
        'payment_history': payment_history,
    })
@login_required
def process_payment(request):
    if request.method != 'POST':
        return redirect('payment_page')

    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, "پروفایل دانشجویی یافت نشد")
        return redirect('sd')

    try:
        # تبدیل مقدار به Decimal
        amount = Decimal(request.POST.get('amount', '0'))

        # اعتبارسنجی مبلغ
        if amount <= Decimal('0'):
            messages.error(request, "مبلغ پرداختی باید بزرگتر از صفر باشد")
            return redirect('payment_page')

        total_debt = student_profile.calculate_total_debt()

        if amount > total_debt:
            messages.error(request, "مبلغ پرداختی نمی‌تواند بیشتر از بدهی شما باشد")
            return redirect('payment_page')

        # ایجاد رکورد پرداخت
        payment = Payment.objects.create(
            student=student_profile,
            amount=amount,
            is_successful=True
        )

        # کاهش بدهی از شهریه ثابت یا شهریه متغیر دروس
        remaining_amount = amount

        # ابتدا از شهریه متغیر کم کنیم
        enrolled_courses = Enrollment.objects.filter(student=student_profile, course__fees__gt=0).order_by('-course__fees')
        for enrollment in enrolled_courses:
            if remaining_amount <= 0:
                break
            course_fee = enrollment.course.fees
            amount_to_deduct = min(course_fee, remaining_amount)
            enrollment.course.fees -= amount_to_deduct
            enrollment.course.save()
            remaining_amount -= amount_to_deduct

        # اگر مبلغ باقی‌مانده هنوز وجود دارد، از شهریه ثابت کم کنیم
        if remaining_amount > 0:
            student_profile.fixed_fee = max(Decimal('0'), student_profile.fixed_fee - remaining_amount)
            student_profile.save()

        messages.success(
            request,
            f"پرداخت مبلغ {amount:,} تومان با موفقیت انجام شد. کد پیگیری: {payment.tracking_code}"
        )
        return redirect('payment_page')

    except (ValueError, InvalidOperation):
        messages.error(request, "مبلغ پرداختی نامعتبر است")
        return redirect('payment_page')
    except Exception as e:
        messages.error(request, f"خطا در پردازش پرداخت: {str(e)}")
        return redirect('payment_page')
        ###############################################################################




# بخش کارنامه
from django.db.models import Sum
@login_required
def transcript(request):
    student_profile = request.user.studentprofile
    enrollments = Enrollment.objects.filter(
        student=student_profile
    ).select_related('course')

    # محاسبه واحدهای گذرانده (نمره >= 10)
    passed_courses = enrollments.filter(grade__gte=10)
    total_passed_units = passed_courses.aggregate(
        total=Sum('course__units')
    )['total'] or 0

    # محاسبه معدل
    total_grade_points = 0
    total_units = 0

    for enrollment in enrollments.exclude(grade__isnull=True):
        total_grade_points += enrollment.grade * enrollment.course.units
        total_units += enrollment.course.units

    gpa = total_grade_points / total_units if total_units > 0 else 0

    context = {
        'enrollments': enrollments,
        'student': student_profile,
        'total_passed_units': total_passed_units,
        'gpa': gpa,
    }
    return render(request, 'karname/karname.html', context)
# #################################################################################



@login_required
def change_password(request):
    student_profile = request.user.studentprofile  # فرض بر این است که هر کاربر یک StudentProfile مرتبط دارد
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)
            return redirect('profile')  # مسیر دلخواه برای انتقال پس از تغییر رمز
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'login/changpass.html', {'form': form, 'student_profile': student_profile})


##########################################


@staff_member_required
def course_management(request):
    # بخش جستجوی درس
    course_code = request.GET.get('course_code', '')
    selected_course_id = request.GET.get('selected_course', '')
    students = None
    selected_course = None

    # جستجوی دروس بر اساس کد درس
    if course_code:
        courses = Course.objects.filter(
            Q(code__icontains=course_code) | Q(name__icontains=course_code))
    else:
        courses = Course.objects.none()

    # اگر درس خاصی انتخاب شده باشد
    if selected_course_id:
        selected_course = get_object_or_404(Course, id=selected_course_id)
        students = Enrollment.objects.filter(course=selected_course).select_related('student')

    # حذف دانشجو از درس
    if request.method == 'POST' and 'delete_student' in request.POST:
        enrollment_id = request.POST.get('enrollment_id')

        # بررسی مقداردهی `enrollment_id`
        if enrollment_id:
            enrollment = get_object_or_404(Enrollment, id=enrollment_id)
            student_name = f"{enrollment.student.first_name} {enrollment.student.last_name}"
            enrollment.delete()
            messages.success(request, f'دانشجو {student_name} با موفقیت از درس حذف شد.')
            return redirect(f'{request.path}?selected_course={selected_course_id}')
        else:
            messages.error(request, "شناسه‌ی دانشجو ارسال نشده است.")

    context = {
        'course_code': course_code,
        'courses': courses,
        'selected_course': selected_course,
        'students': students,
    }
    return render(request, 'admin/courses.html', context)