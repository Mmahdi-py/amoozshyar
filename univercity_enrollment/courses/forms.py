from django import forms
from .models import Course, Enrollment,StudentProfile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
class RegisterForm(UserCreationForm):
    student_id = forms.CharField(required=True)
    national_id = forms.CharField(required=True)

    class Meta:
        model = User
        fields = ["username", "password1", "password2"]

    def clean(self):
        cleaned_data = super().clean()
        student_id = cleaned_data.get("student_id")
        national_id = cleaned_data.get("national_id")

        if not student_id or not national_id:
            raise forms.ValidationError("کد ملی و کد دانشجویی الزامی هستند.")

        try:
            student_profile = StudentProfile.objects.get(student_id=student_id, national_id=national_id, user=None)
        except StudentProfile.DoesNotExist:
            raise forms.ValidationError("کد ملی یا کد دانشجویی در سیستم یافت نشد.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        student_id = self.cleaned_data.get('student_id')
        national_id = self.cleaned_data.get('national_id')

        try:
            student_profile = StudentProfile.objects.get(student_id=student_id, national_id=national_id)
            student_profile.user = user
            if commit:
                user.save()
                student_profile.save()
        except StudentProfile.DoesNotExist:
            raise ValueError("پروفایل دانشجویی پیدا نشد.")

        return user
class CourseSelectionForm(forms.Form):
    course_code = forms.CharField(label='کد درس', max_length=10)

    def __init__(self, *args, **kwargs):  # دو تا ** قبل از kwargs
        self.student_profile = kwargs.pop('student_profile', None)
        super(CourseSelectionForm, self).__init__(*args, **kwargs)


    def clean(self):
        cleaned_data = super().clean()
        course_code = cleaned_data.get("course_code")

        if not self.student_profile:
            raise forms.ValidationError("پروفایل دانشجو یافت نشد.")

        try:
            course = Course.objects.get(code=course_code)
        except Course.DoesNotExist:
            raise forms.ValidationError("درس با این کد وجود ندارد.")

        if Enrollment.objects.filter(student=self.student_profile, course=course).exists():
            raise forms.ValidationError("این درس قبلاً انتخاب شده.")

        # پیش‌نیاز
        for prereq in course.prerequisites.all():
            if not Enrollment.objects.filter(student=self.student_profile, course=prereq).exists():
                raise forms.ValidationError(f"پیش‌نیاز {prereq.name} رعایت نشده.")

        # تداخل زمانی
        for enrollment in Enrollment.objects.filter(student=self.student_profile):
            other = enrollment.course
            if course.day == other.day and not (course.end_time <= other.start_time or course.start_time >= other.end_time):
                raise forms.ValidationError(f"با درس {other.name} تداخل زمانی دارد.")

        # بررسی سقف واحد
        total_units = sum(e.course.units for e in Enrollment.objects.filter(student=self.student_profile))
        if total_units + course.units > self.student_profile.max_units:
            raise forms.ValidationError("با این درس، سقف واحد مجاز شما رد می‌شود.")

        return cleaned_data