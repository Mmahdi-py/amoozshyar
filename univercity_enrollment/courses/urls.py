from .views import select_courses, admin_panel, add_course
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView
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
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('manage-students/', views.manage_students, name='manage_students'),
    path('create_user/', views.create_user, name='create_user'),
    path('home/',views.student_dashboard,name='dashboard'),
    path('karname',views.transcript , name='karname'),
    path('logout/', views.logout_view, name='logout'),
    # مسیر مدیریت اطلاعات کاربران

]