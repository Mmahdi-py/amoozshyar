from .views import select_courses, admin_panel, add_course
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('select_courses/', views.select_courses, name='select_courses'),
    path('change-password/', views.change_password, name='change_password'),
    path('delete_enrollment/<int:enrollment_id>/', views.delete_enrollment, name='delete_enrollment'),
    path('search/', views.search_course, name='search_course'),
    path('finalize_selection/', views.finalize_selection, name='finalize_selection'),
    path('admin-panel/', admin_panel, name='admin_panel'),
    path('payment/', views.payment_page, name='payment_page'),
    path('payment/process/', views.process_payment, name='process_payment'),
    path('add-course/', add_course, name='add_course'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('manage-students/', views.manage_students, name='manage_students'),
    path('create_user/', views.create_user, name='create_user'),
    path('home/',views.student_dashboard,name='sd'),
    path('karname/',views.transcript , name='karname'),
    path('managment/',views.course_management, name='managment')
    # مسیر مدیریت اطلاعات کاربران

]