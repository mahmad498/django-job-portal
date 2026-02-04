"""
URL configuration for Mid project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path , include
from job.views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    
   
    path('admin/', admin.site.urls),
    path('', index, name="index"),
    path('admin_login', admin_login, name="admin_login"),
    path('user_login/', user_login, name="user_login"),
    path('recruiter_login', recruiter_login, name="recruiter_login"),
    path('user_signup', user_signup, name="user_signup"),
    path('user_home', user_home, name="user_home"),
    path('Logout', Logout, name='Logout'),
    path('recruiter_signup', recruiter_signup, name="recruiter_signup"),
    path('admin_home', admin_home, name="admin_home"),
    path('view_user/', view_user, name="view_user"),
    path('delete_user/<int:pid>', delete_user, name="delete_user"),
    path('recruiter_pending/', recruiter_pending, name="recruiter_pending"),
    path('change_status/<int:pid>', change_status, name="change_status"),
    path('recruiter_accepted/', recruiter_accepted, name="recruiter_accepted"),
    path('recruiter_rejected/', recruiter_rejected, name="recruiter_rejected"),
    path('recruiter_all/', recruiter_all, name="recruiter_all"),
    path('delete_recruiter/<int:pid>', delete_recruiter, name="delete_recruiter"),
    path('change_adminpwd/', change_adminpwd, name="change_adminpwd"),
    path('change_userpwd/', change_userpwd, name="change_userpwd"),
    path('change_recruiterpwd/', change_recruiterpwd, name="change_recruiterpwd"),
    path('recruiter_home', recruiter_home, name="recruiter_home"),
    path('add_job/', add_job, name="add_job"),
    path('job_list/', job_list, name="job_list"),
    path('edit_job/<int:pid>', edit_job, name="edit_job"),
    path('delete_job/<int:pid>/', delete_job, name='delete_job'),
    path('latest_jobs/', latest_jobs, name='latest_jobs'),
    path('apply/<int:job_id>/', apply_job, name='apply_job'),
    path('candidates_applied/', candidates_applied, name='candidates_applied'),
    path('view_applicants/<int:job_id>/', view_applicants, name='view_applicants'),
    path('my_applications/', my_applications, name='my_applications'),
    path('create_test/<int:job_id>/', create_test, name='create_test'),
    path('add_questions/<int:test_id>/', add_questions, name='add_questions'),
    path('take-test/<int:application_id>/', take_test, name='take_test'),
    path('test-result/<int:application_id>/', test_result, name='test_result'),
    path('schedule-interview/<int:application_id>/', schedule_interview, name='schedule_interview'),
    path('contact/', contact_view, name='contact'),
    path('tested-candidates/', candidates_tested_view, name='candidates_tested_view'),
    path('shortlist/<int:test_app_id>/', toggle_shortlist, name='toggle_shortlist'),
    path('test-results/<int:test_application_id>/', view_test_results, name='view_test_results'),
    path('reject/<int:test_app_id>/', reject_candidate, name='reject_candidate'),
    path('blog/', blog_list, name='blog_list'),
    path('blog/<slug:slug>/', blog_detail, name='blog_detail'),
    path('resume_bank/', resume_bank, name='resume_bank'),
    path('recruiter/<int:recruiter_id>/', recruiter_profile, name='recruiter_profile'),
    path('recruiter/messages/', recruiter_inbox, name='recruiter_inbox'),
    path('recruiter/reply/<int:student_id>/', reply_to_student, name='reply_to_student'),
    path('student/inbox/', student_inbox, name='student_inbox'),
    path('student/reply/<int:recruiter_id>/', student_reply_to_recruiter, name='student_reply_to_recruiter'),
    path('recruiter/activities/', all_activities_view, name='all_activities'),




   
  
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# ✅ Add this for static files (CSS, JS, Bootstrap) in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)