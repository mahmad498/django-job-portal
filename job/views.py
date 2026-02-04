
from django.shortcuts import render, redirect
from .models import StudentUser, Recruiter,Interview
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404
from datetime import date
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.timezone import now

def index(request):
    return render(request, 'index.html')


def admin_login(request):
    error = ""
    if request.method == 'POST':
        u = request.POST['uname']
        pwd = request.POST['password']
        user = authenticate(username=u, password=pwd)
        try:
            if user.is_staff:  
                login(request, user)
                error = "no"
            else:
                error = "yes"
        except:
            error = "yes" 
    d = {'error': error}
    return render(request, 'admin_login.html', d)

from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render
from django.contrib import messages
from .models import StudentUser

def user_login(request):
    if request.user.is_authenticated:
        return redirect('user_home')
    
    error = ""
    next_url = request.GET.get('next', '')
    

    if next_url:
        from urllib.parse import urlparse
        parsed = urlparse(next_url)
        if parsed.netloc and parsed.netloc != request.get_host():
            next_url = ''
    
    if request.method == "POST":
        u = request.POST.get('uname')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)

        if user:
            try:
                user1 = StudentUser.objects.get(user=user)
                if user1.type.lower() == "student":
                    login(request, user)
                    return redirect(next_url if next_url else 'user_home')
                else:
                    error = "yes"
            except StudentUser.DoesNotExist:
                error = "yes"
        else:
            error = "yes"
    
    context = {'error': error, 'next': next_url}
    return render(request, 'user_login.html', context)
from django.contrib import messages 

def recruiter_login(request):
    error = ""
    if request.method == "POST":
        u = request.POST.get('uname')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user:
            try:
                user1 = Recruiter.objects.get(user=user)
                status = user1.status.lower().strip()
                if user1.type.lower().strip() == "recruiter":
                    if status == "accepted":
                        login(request, user)
                        error = "no"
                    elif status == "pending":
                        messages.error(request, "Your account approval is still pending.")
                        error = "pending"
                    elif status == "rejected":
                        messages.error(request, "Your account has been rejected. You cannot log in.")
                        error = "rejected"
                    else:
                        messages.error(request, f"Your status '{user1.status}' is not allowed to log in.")
                        error = "invalid_status"
                else:
                    messages.error(request, "You are not authorized as a recruiter.")
                    error = "notrecruiter"
            except Recruiter.DoesNotExist:
                messages.error(request, "Recruiter profile not found.")
                error = "notfound"
        else:
            messages.error(request, "Invalid email or password.")
            error = "invalid"

    return render(request, 'recruiter_login.html', {'error': error})

def recruiter_signup(request):
    error = ""
    if request.method == 'POST':
        f = request.POST.get('first_name')
        ls = request.POST.get('last_name')
        e = request.POST.get('email')
        c = request.POST.get('contact')
        g = request.POST.get('gender')
        pwd = request.POST.get('password')
        img = request.FILES.get('profile_picture')
        com = request.POST.get('company')

        try:
            if User.objects.filter(username=e).exists():
                error = "userexists"
            else:
                user = User.objects.create_user(
                    first_name=f,
                    last_name=ls,
                    username=e,
                    email=e,
                    password=pwd
                )
                Recruiter.objects.create(
                    user=user,
                    mobile=c,
                    gender=g,
                    image=img,
                    company=com,    
                    type="recruiter",
                    status="Pending"
                )
                error = "no"
        except Exception as ex:
            print("Error during signup:", ex)
            error = "yes"

    d = {'error': error}
    return render(request, 'recruiter_signup.html', d)  


def user_signup(request):
    error = ""
    if request.method == 'POST':
        f = request.POST.get('first_name')
        ls = request.POST.get('last_name')
        e = request.POST.get('email')
        c = request.POST.get('contact')
        g = request.POST.get('gender')
        pwd = request.POST.get('password')
        img = request.FILES.get('profile_picture')

        try:
            if User.objects.filter(username=e).exists():
                error = "userexists"
            else:
                user = User.objects.create_user(
                    first_name=f,
                    last_name=ls,
                    username=e,
                    email=e,
                    password=pwd
                )
                StudentUser.objects.create(
                    user=user,
                    mobile=c,
                    gender=g,
                    image=img,
                    type="Student"
                )
                error = "no"
        except Exception as ex:
            print("Error during signup:", ex)
            error = "yes"

    d = {'error': error}
    return render(request, 'user_signup.html', d)

def Logout(request):
    logout(request)
    return redirect('index')



from django.db.models import Count
from datetime import date
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import job, Apply, Recruiter

@login_required(login_url='/recruiter_login/')
def recruiter_home(request):
    recruiter = Recruiter.objects.get(user=request.user)

    total_jobs = job.objects.filter(recruiter=recruiter).count()

    active_jobs = job.objects.filter(
        recruiter=recruiter,
        end_date__gte=date.today()
    ).count()

    
    recent_jobs = job.objects.filter(recruiter=recruiter).annotate(
        applicant_count=Count('apply')
    ).order_by('-creationdate')[:5]

    
    recent_applicants = Apply.objects.filter(job__recruiter=recruiter).order_by('-applydate')[:5]

    total_candidates = Apply.objects.filter(job__recruiter=recruiter).count()

    
    start_week = date.today() - timedelta(days=date.today().weekday())
    end_week = start_week + timedelta(days=6)
    interviews_this_week = Interview.objects.filter(
        application__job__recruiter=recruiter,
        scheduled_time__date__range=(start_week, end_week)
    ).count()

   
    recent_activities = []

    for j in recent_jobs[:3]:
        recent_activities.append({
            'title': 'Job Posted',
            'description': f'You posted the job: "{j.title}".',
            'time': j.creationdate.strftime('%b %d, %Y'),
            'icon': 'briefcase',
            'color': 'primary'
        })

    for app in recent_applicants[:3]:
        recent_activities.append({
            'title': 'New Applicant',
            'description': f'{app.name} applied for "{app.job.title}".',
            'time': app.applydate.strftime('%b %d, %Y'),
            'icon': 'user-check',
            'color': 'success'
        })

    recent_interviews = Interview.objects.filter(application__job__recruiter=recruiter).order_by('-scheduled_time')[:2]
    for interview in recent_interviews:
        recent_activities.append({
            'title': 'Interview Scheduled',
            'description': f'Interview for "{interview.application.job.title}" with {interview.application.name}.',
            'time': interview.scheduled_time.strftime('%b %d, %Y'),
            'icon': 'calendar-check',
            'color': 'warning'
        })

    recent_messages = RecruiterMessage.objects.filter(recruiter=recruiter).order_by('-sent_at')[:2]
    for msg in recent_messages:
        recent_activities.append({
            'title': 'Message Received',
            'description': f'Message from {msg.student.user.get_full_name()}: {msg.subject}',
            'time': msg.sent_at.strftime('%b %d, %Y'),
            'icon': 'envelope',
            'color': 'info'
        })

    
    from datetime import datetime
    recent_activities.sort(key=lambda x: datetime.strptime(x['time'], '%b %d, %Y'), reverse=True)

    return render(request, 'recruiter_home.html', {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'recent_jobs': recent_jobs,
        'recent_applicants': recent_applicants,
        'total_candidates': total_candidates,
        'interviews_this_week': interviews_this_week,
        'recent_activities': recent_activities,
    })



from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from .models import (
    Recruiter, 
    job, 
    Apply,
    StudentUser,
    TestApplication,
    Interview,
    Notification
)

def is_admin(user):
    return user.is_authenticated and user.is_superuser

from datetime import timedelta
from django.shortcuts import render
from django.contrib.auth.models import User
from django.utils import timezone
from job.models import job, Apply, StudentUser, Recruiter, Interview, TestApplication, Notification

def admin_home(request):
    try:
       
        total_users = StudentUser.objects.count()
        student_count = total_users  # optional, if you want to display separately
        recruiter_count = Recruiter.objects.count()

        
        pending_recruiters = Recruiter.objects.filter(status='Pending').count()
        active_recruiters = Recruiter.objects.filter(status='Active').count()
        inactive_recruiters = Recruiter.objects.filter(status='Inactive').count()

        
        active_jobs = job.objects.filter(status='Open').count()
        closed_jobs = job.objects.filter(status='Close').count()
        active_jobs_list = job.objects.filter(status='Open')

       
        total_applications = Apply.objects.count()
        new_applications = Apply.objects.filter(
            applydate__gte=timezone.now() - timedelta(days=7)
        ).count()

        
        recent_users = User.objects.filter(is_superuser=False).order_by('-date_joined')[:10]
        recent_jobs = job.objects.order_by('-creationdate')[:5]

       
        unread_notifications = Notification.objects.filter(is_read=False).count()
        scheduled_interviews = Interview.objects.filter(status='Scheduled').count()
        pending_test_results = TestApplication.objects.filter(
            completed_at__isnull=False, shortlisted__isnull=True
        ).count()

        context = {
            
            'total_users': total_users,
            'student_count': student_count,
            'recruiter_count': recruiter_count,
            'pending_recruiters': pending_recruiters,
            'active_recruiters': active_recruiters,
            'inactive_recruiters': inactive_recruiters,

            
            'active_jobs': active_jobs,
            'closed_jobs': closed_jobs,
            'total_applications': total_applications,
            'new_applications': new_applications,
            'active_jobs_list': active_jobs_list,

            'recent_users': recent_users,
            'recent_jobs': recent_jobs,

       
            'unread_notifications': unread_notifications,
            'scheduled_interviews': scheduled_interviews,
            'pending_test_results': pending_test_results,

       
            'storage_usage': "3.7 GB / 10 GB",
            'last_backup': timezone.now().strftime("%b %d, %Y"),
        }

        return render(request, 'admin_home.html', context)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return render(request, 'error.html', {
            'error': True,
            'message': "Dashboard load failed. Try again later."
        }, status=500)


    except Exception as e:
        import traceback
        traceback.print_exc()
        return render(request, 'admin_home.html', {
            'error': True,
            'message': "Could not load dashboard data. Please try again later."
        }, status=500)


def view_user(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = StudentUser.objects.all()
    d = {'data':data}
    return render(request, 'view_user.html',d)

def delete_user(request, pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')

    student = get_object_or_404(StudentUser, user__id=pid)

    student.user.delete()

    student.delete()

    return redirect('view_user')

def recruiter_pending(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status='Pending')
    d = {'data':data}
    return render(request, 'recruiter_pending.html',d)

from django.shortcuts import render, redirect, get_object_or_404
from job.models import Recruiter

def change_status(request, pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')

    error = ""
    recruiter =  Recruiter.objects.get(id=pid)

    if request.method == "POST":
        s = request.POST.get("status")
        recruiter.status = s
        try:
            recruiter.save()
            error = "no"
        except:
            error = "yes"

    return render(request, 'change_status.html', {'recruiter': recruiter, 'error': error})

def recruiter_accepted(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status='Accepted')
    d = {'data':data}
    return render(request, 'recruiter_accepted.html',d)

def recruiter_rejected(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status='Rejected')
    d = {'data':data}
    return render(request, 'recruiter_rejected.html',d)

def recruiter_all(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.all()
    d = {'data':data}
    return render(request, 'recruiter_all.html',d)

def delete_recruiter(request, pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')


    recruiter = get_object_or_404(Recruiter, user__id=pid)
    recruiter.user.delete()


    recruiter.delete()

    return redirect('recruiter_all')

from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth import update_session_auth_hash

def change_adminpwd(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')

    error = ""

    if request.method == "POST":
        current = request.POST.get("currentpassword")
        new = request.POST.get("newpassword")

        try:
            user = User.objects.get(id=request.user.id)
            if user.check_password(current):
                user.set_password(new)
                user.save()
                update_session_auth_hash(request, user)  
                error = "no"
            else:
                error = "not"  
        except:
            error = "yes"  

    return render(request, 'change_adminpwd.html', {'error': error})

def change_userpwd(request):
    if not request.user.is_authenticated:
        return redirect('user_login')

    error = ""

    if request.method == "POST":
        current = request.POST.get("currentpassword")
        new = request.POST.get("newpassword")

        try:
            user = User.objects.get(id=request.user.id)
            if user.check_password(current):
                user.set_password(new)
                user.save()
                update_session_auth_hash(request, user)  
                error = "no"
            else:
                error = "not"  
        except:
            error = "yes"  

    return render(request, 'change_userpwd.html', {'error': error})

def change_recruiterpwd(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')

    error = ""

    if request.method == "POST":
        current = request.POST.get("currentpassword")
        new = request.POST.get("newpassword")

        try:
            user = User.objects.get(id=request.user.id)
            if user.check_password(current):
                user.set_password(new)
                user.save()
                update_session_auth_hash(request, user)  
                error = "no"
            else:
                error = "not"  
        except:
            error = "yes"  

    return render(request, 'change_recruiterpwd.html', {'error': error})

from datetime import datetime, date
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import job, Recruiter, Notification

@login_required(login_url='recruiter_login')

def add_job(request):
    error = ""
    if request.method == "POST":
        title = request.POST['title']
        sal = request.POST['salary']
        sd = request.POST['start_date']
        ed = request.POST['end_date']
        exp = request.POST['experience']
        loc = request.POST['location']
        sk = request.POST['skills']
        description = request.POST['description']
        img = request.FILES.get('image')

        recruiter = Recruiter.objects.get(user=request.user)

        try:
            start_date = datetime.strptime(sd, '%Y-%m-%d').date()
            end_date = datetime.strptime(ed, '%Y-%m-%d').date()

            new_job = job.objects.create(
                recruiter=recruiter,
                start_date=start_date,
                end_date=end_date,
                title=title,
                salary=sal,
                image=img,
                location=loc,
                experience=exp,
                skills=sk,
                description=description,
                creationdate=date.today()
            )

          
            student_users = User.objects.filter(studentuser__isnull=False)
            for student in student_users:
                Notification.objects.create(
                    user=student,
                    message=f"New job posted: {new_job.title} at {recruiter.company}"  # adjust recruiter.company if needed
                )

            return redirect('create_test', job_id=new_job.id)

        except ValueError as e:
            print("Error with date conversion:", e)
            error = "yes"
        except Exception as e:
            print("Job creation failed:", e)
            error = "yes"

    return render(request, 'add_job.html', {'error': error})

from .models import job, Recruiter

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import job, Recruiter

@login_required(login_url='recruiter_login')
def job_list(request):
    try:
        recruiter = Recruiter.objects.get(user=request.user)
        jobs = job.objects.filter(recruiter=recruiter)
        return render(request, 'job_list.html', {'jobs': jobs})
    except Recruiter.DoesNotExist:
        return redirect('latest_jobs')


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from .models import JobSeekerProfile, Interview, StudentUser, Apply, job, Notification

@login_required(login_url='user_login')
def user_home(request):
   
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)

    
    upcoming_interviews = []
    try:
        student = StudentUser.objects.get(user=request.user)
        applications = Apply.objects.filter(student=student)
        upcoming_interviews = Interview.objects.filter(
            application__in=applications,
            scheduled_time__gte=timezone.now(),
            scheduled_time__lte=timezone.now() + timezone.timedelta(days=7),
            status='Scheduled'
        ).order_by('scheduled_time')
    except StudentUser.DoesNotExist:
        pass

   
    recent_applications = Apply.objects.filter(
        student__user=request.user
    ).select_related('job', 'job__recruiter').order_by('-applydate')[:5]

   
    recommended_jobs = []
    if profile.skills:
        first_skill = profile.skills.split(',')[0].strip()
        recommended_jobs = job.objects.filter(
            skills__icontains=first_skill,
            end_date__gte=timezone.now().date(),
            status='Open'
        ).exclude(
            id__in=[app.job.id for app in recent_applications]
        )[:3]

    
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')

    
    if request.method == 'POST':
        if 'resume' in request.FILES:
            profile.resume = request.FILES['resume']
            profile.save()
            messages.success(request, "Resume updated successfully!")
            return redirect('user_home')

        if 'update_profile' in request.POST:
            profile.skills = request.POST.get('skills', '')
            profile.bio = request.POST.get('bio', '')
            profile.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('user_home')

        if 'mark_notifications_read' in request.POST:
            notifications.update(is_read=True)
            return redirect('user_home')

    context = {
        'profile': profile,
        'upcoming_interviews': upcoming_interviews,
        'recent_applications': recent_applications,
        'recommended_jobs': recommended_jobs,
        'notifications': notifications,
        'now': timezone.now(),
    }
    return render(request, 'user_home.html', context)


from datetime import datetime
from django.shortcuts import render, get_object_or_404
from .models import job

def edit_job(request, pid):
    error = ""


    job_instance = get_object_or_404(job, id=pid)

    if request.method == "POST":
        title = request.POST.get('title')
        sal = request.POST.get('salary')
        sd = request.POST.get('start_date')
        ed = request.POST.get('end_date')
        exp = request.POST.get('experience')
        loc = request.POST.get('location')
        sk = request.POST.get('skills')
        description = request.POST.get('description')
        img = request.FILES.get('image')

        try:
            start_date = datetime.strptime(sd, '%Y-%m-%d').date()
            end_date = datetime.strptime(ed, '%Y-%m-%d').date()

    
            job_instance.title = title
            job_instance.salary = sal
            job_instance.start_date = start_date
            job_instance.end_date = end_date
            job_instance.experience = exp
            job_instance.location = loc
            job_instance.skills = sk
            job_instance.description = description

        
            if img:
                job_instance.image = img

            job_instance.save()
            error = "no"  # Success

        except ValueError as e:
           
            print("Date parsing error:", e)
            error = "yes"
        except Exception as e:
            print("Job update failed:", e)
            error = "yes"

    return render(request, 'edit_job.html', {'error': error, 'job': job_instance})

from django.shortcuts import render, redirect, get_object_or_404
from .models import job

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import job

@login_required(login_url='recruiter_login')
def delete_job(request, pid):

    job_instance = get_object_or_404(job, id=pid)

    if job_instance.recruiter.user != request.user:
        return redirect('job_list')  

    try:
        job_instance.delete()
        return redirect('job_list')  
    except Exception as e:
        print("Error deleting job:", e)
        return render(request, 'error.html', {'message': 'Error deleting job'})
    

from datetime import date
from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import job, Apply, StudentUser

from datetime import date, timedelta

def latest_jobs(request):
    today = date.today()
    jobs = job.objects.filter(end_date__gte=today, status='Open').order_by('-creationdate')

    
    query = request.GET.get('q', '').strip()
    location = request.GET.get('location', '').strip()
    experience = request.GET.get('experience', '').strip()
    skill = request.GET.get('skill', '').strip()
    last_month = request.GET.get('last_month') == 'on'  
   
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query)
        )
    
    if location:
        jobs = jobs.filter(location__icontains=location)
    
    if experience:
        jobs = jobs.filter(experience__icontains=experience)
    
    if skill:
        jobs = jobs.filter(
            Q(skills_required__icontains=skill) |  
            Q(description__icontains=skill)
        )
    
    if last_month:
        last_month_date = today - timedelta(days=30)
        jobs = jobs.filter(creationdate__gte=last_month_date)

   
    applied_job_ids = []
    if request.user.is_authenticated:
        try:
            student = StudentUser.objects.get(user=request.user)
            applied_job_ids = Apply.objects.filter(
                student=student
            ).values_list('job_id', flat=True)
        except StudentUser.DoesNotExist:
            pass

   
    paginator = Paginator(jobs, 10) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'latest_jobs.html', {
        'jobs': page_obj,
        'applied_job_ids': applied_job_ids,
        'query': query,
        'location': location,
        'experience': experience,
        'skill': skill,
        'last_month': last_month,
    })


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import job, Apply, StudentUser, Recruiter

@login_required(login_url='/user_login/')
def apply_job(request, job_id):
    job_obj = get_object_or_404(job, id=job_id)
    
    try:
        student = StudentUser.objects.get(user=request.user)
    except StudentUser.DoesNotExist:
        messages.error(request, "Only student users can apply for jobs.")
        return redirect('latest_jobs')

    if Apply.objects.filter(job=job_obj, student=student).exists():
        messages.warning(request, "You've already applied for this job.")
        return redirect('latest_jobs')

    if request.method == 'POST':
        try:
            application = Apply.objects.create(
                job=job_obj,
                student=student,
                name=request.POST.get('name').strip(),
                education=request.POST.get('education').strip(),
                email=request.POST.get('email').strip(),
                address=request.POST.get('address').strip(),
                skills=request.POST.get('skills').strip(),
                resume=request.FILES['resume'],
                status='Pending'
            )
            
           
            if hasattr(job_obj, 'test'):
                TestApplication.objects.create(
                    application=application,
                    test=job_obj.test
                )
            
            messages.success(request, "Application submitted successfully!")
            return redirect('my_applications')
            
        except Exception as e:
            messages.error(request, f"Error submitting application: {str(e)}")
    
    return render(request, 'apply_job.html', {
        'job': job_obj,
        'default_name': request.user.get_full_name(),
        'default_email': request.user.email
    })

@login_required(login_url='user_login')
def test_result(request, application_id):
    application = get_object_or_404(Apply, id=application_id, student__user=request.user)
    test_app = get_object_or_404(TestApplication, application=application)
    return render(request, 'test_result.html', {
        'application': application,
        'test_app': test_app,
        'responses': test_app.responses.select_related('question')
    })


@login_required(login_url='recruiter_login')
def candidates_applied(request):
    try:
        recruiter = Recruiter.objects.get(user=request.user)
        jobs_posted = job.objects.filter(recruiter=recruiter)
        applications = Apply.objects.filter(job__in=jobs_posted).select_related('student', 'job').order_by('-applydate')

        
        print(f"Jobs posted by recruiter: {jobs_posted.count()}")
        print(f"Applications found: {applications.count()}")
        
        return render(request, 'candidates_applied.html', {
            'applications': applications,
            'jobs_count': jobs_posted.count()
        })
    except Recruiter.DoesNotExist:
        messages.error(request, "Recruiter profile not found.")
        return redirect('recruiter_login')



from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from .models import Apply, Recruiter, job
from django.contrib.auth.decorators import login_required

@login_required(login_url='recruiter_login')
def view_applicants(request, job_id):
    try:
        recruiter = Recruiter.objects.get(user=request.user)
        job_obj = get_object_or_404(job, id=job_id, recruiter=recruiter)

        
        if request.method == 'POST':
            application_id = request.POST.get('application_id')
            new_status = request.POST.get('status')
            application = get_object_or_404(Apply, id=application_id, job=job_obj)
            application.status = new_status
            application.save()
            messages.success(request, f"Application status updated to {new_status}.")
            return redirect('view_applicants', job_id=job_id)

        applicants = Apply.objects.filter(job=job_obj).select_related('student').order_by('-applydate')

        return render(request, 'view_applicants.html', {
            'job': job_obj,
            'applicants': applicants
        })

    except Recruiter.DoesNotExist:
        messages.error(request, "Recruiter profile not found.")
        return redirect('recruiter_login')


@login_required(login_url='user_login')
def my_applications(request):
    try:
        student = StudentUser.objects.get(user=request.user)
        applications = Apply.objects.filter(student=student)\
                                    .select_related('job', 'job__recruiter')\
                                    .order_by('-applydate')

        return render(request, 'my_applications.html', { 
            'applications': applications
        })
    except StudentUser.DoesNotExist:
        messages.error(request, "Student profile not found. Please complete your profile.")
        return redirect('profile_setup')


from .models import job, Test
from django.shortcuts import render, get_object_or_404, redirect

from django.shortcuts import get_object_or_404, redirect, render
from .models import job, Test

def create_test(request, job_id):
    job_obj = get_object_or_404(job, id=job_id)

   
    existing_test = Test.objects.filter(job=job_obj).first()

    if existing_test:
        return redirect('add_questions', test_id=existing_test.id)

    if request.method == 'POST':
        title = request.POST['title']
        duration = request.POST['duration_minutes']

        new_test = Test.objects.create(job=job_obj, title=title, duration_minutes=duration)

        return redirect('add_questions', test_id=new_test.id)

    return render(request, 'create_test.html', {'job': job_obj})

from .models import Test, Question
from django.shortcuts import render, redirect, get_object_or_404

def add_questions(request, test_id):
    test = get_object_or_404(Test, id=test_id)

    if request.method == 'POST':
        question_text = request.POST['question_text']
        option1 = request.POST['option1']
        option2 = request.POST['option2']
        option3 = request.POST['option3']
        option4 = request.POST['option4']
        correct_option = int(request.POST['correct_option'])

        Question.objects.create(
            test=test,
            question_text=question_text,
            option1=option1,
            option2=option2,
            option3=option3,
            option4=option4,
            correct_option=correct_option
        )

        return redirect('add_questions', test_id=test.id)  

    return render(request, 'add_questions.html', {'test': test})




from django.utils import timezone
from django.contrib import messages
from .models import TestApplication,TestResponse

@login_required(login_url='user_login')
def take_test(request, application_id):
    application = get_object_or_404(Apply, id=application_id, student__user=request.user)
    
    
    if not hasattr(application.job, 'test'):
        messages.error(request, "No test available for this job.")
        return redirect('my_applications')
    
   
    if application.status != 'Accepted':
        messages.error(request, "Your application must be accepted before taking the test.")
        return redirect('my_applications')
    
   
    test_app, created = TestApplication.objects.get_or_create(
        application=application,
        defaults={'test': application.job.test}
    )
    
   
    if test_app.completed_at:
        messages.info(request, "You've already completed this test.")
        return redirect('test_result', application_id=application.id)
    
    
    if not test_app.started_at:
        test_app.started_at = timezone.now()
        test_app.save()
    
    questions = application.job.test.questions.all()
    
    if request.method == 'POST':
       
        if test_app.completed_at:
            messages.error(request, "This test has already been completed.")
            return redirect('test_result', application_id=application.id)
            
        score = 0
        total_questions = questions.count()
        
       
        test_app.responses.all().delete()
        
       
        for question in questions:
            selected_option = request.POST.get(f'question_{question.id}')
            if not selected_option:
                continue  
                
            try:
                selected_option = int(selected_option)
                is_correct = (selected_option == question.correct_option)
                
                if is_correct:
                    score += 1
                
                TestResponse.objects.create(
                    test_application=test_app,
                    question=question,
                    selected_option=selected_option,
                    is_correct=is_correct
                )
            except (ValueError, TypeError):
                continue
        
        test_app.score = (score / total_questions) * 100 if total_questions > 0 else 0
        test_app.completed_at = timezone.now()
        test_app.save()
        
        messages.success(request, "Test submitted successfully!")
        return redirect('test_result', application_id=application.id)
    
    
    time_remaining = None
    if test_app.started_at:
        elapsed = timezone.now() - test_app.started_at
        remaining_seconds = max(0, (test_app.test.duration_minutes * 60) - elapsed.total_seconds())
        time_remaining = int(remaining_seconds)
    
    return render(request, 'take_test.html', {
        'application': application,
        'test': application.job.test,
        'questions': questions,
        'time_remaining': time_remaining
    })
from django.http import HttpResponseForbidden
from django.shortcuts import redirect


@login_required(login_url='user_login')
def test_result(request, application_id):
    application = get_object_or_404(Apply, id=application_id, student__user=request.user)
    
   
    if not hasattr(application.job, 'test'):
        messages.error(request, "No test available for this job.")
        return redirect('my_applications')
    
    try:
        test_app = application.testapplication
    except TestApplication.DoesNotExist:
        messages.error(request, "You haven't started this test yet.")
        return redirect('take_test', application_id=application.id)
    
   
    if not test_app.completed_at:
        messages.warning(request, "You haven't completed this test yet.")
        return redirect('take_test', application_id=application.id)
    
   
    responses = test_app.responses.select_related('question').all()
    
    return render(request, 'test_result.html', {
        'application': application,
        'test_app': test_app,
        'responses': responses,
        'score_percentage': test_app.score,
        'passed': test_app.score >= 70  
    })
    

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

@login_required(login_url='recruiter_login')
def schedule_interview(request, application_id):
    application = get_object_or_404(Apply, id=application_id)
    
    
    if application.job.recruiter.user != request.user:
        return HttpResponseForbidden("You don't have permission to schedule interviews for this job.")
    
    if request.method == 'POST':
        form = request.POST
        try:
            interview = Interview.objects.create(
                application=application,
                scheduled_time=form.get('scheduled_time'),
                duration_minutes=form.get('duration', 30),
                interview_type=form.get('interview_type'),
                location_or_link=form.get('location_or_link'),
                notes=form.get('notes', ''),
            )
            
            send_interview_invitation(interview)
            
            messages.success(request, "Interview scheduled and invitation sent!")
            return redirect('view_applicants', job_id=application.job.id)
        except Exception as e:
            messages.error(request, f"Error scheduling interview: {str(e)}")
    
    
    default_time = timezone.now() + timezone.timedelta(days=1)
    default_time = default_time.replace(hour=10, minute=0, second=0, microsecond=0)
    
    return render(request, 'schedule_interview.html', {
        'application': application,
        'default_time': default_time.isoformat(),
    })

def send_interview_invitation(interview):
    subject = f"Interview Invitation for {interview.application.job.title}"
    
    context = {
        'interview': interview,
        'job': interview.application.job,
        'recruiter': interview.application.job.recruiter,
        'candidate': interview.application.student.user,
    }
    
    html_message = render_to_string('emails/interview_invitation.html', context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [interview.application.student.user.email],
        html_message=html_message,
    )   
    

@login_required(login_url='user_login')
def my_interviews(request):
    try:
        student = StudentUser.objects.get(user=request.user)
        applications = Apply.objects.filter(student=student)
        interviews = Interview.objects.filter(application__in=applications).order_by('-scheduled_time')
        
        return render(request, 'my_interviews.html', {
            'interviews': interviews,
            'now': timezone.now()
        })
    except StudentUser.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('user_home')    



from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
       
        if not all([name, email, subject, message]):
            messages.error(request, 'Please fill in all fields.')
            return redirect('contact')
        
        
        try:
            send_mail(
                f"Contact Form: {subject}",
                f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}",
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],
                fail_silently=False,
            )
            messages.success(request, 'Thank you for your message! We will get back to you soon.')
        except Exception as e:
            messages.error(request, 'There was an error sending your message. Please try again later.')
        
        return redirect('contact')
    
    return render(request, 'contact.html')     

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import job, TestApplication

@login_required(login_url='recruiter_login')
def candidates_tested_view(request):
    recruiter = request.user
    test_applications = TestApplication.objects.filter(
        application__job__recruiter__user=recruiter,
        completed_at__isnull=False
    ).select_related('application__student', 'application__job')
    
    
    filter_param = request.GET.get('filter', 'all')
    
    if filter_param == 'shortlisted':
        test_applications = test_applications.filter(shortlisted=True)
    elif filter_param == 'not_shortlisted':
        test_applications = test_applications.filter(shortlisted=False)
    
    shortlisted = test_applications.filter(shortlisted=True)
    non_shortlisted = test_applications.filter(shortlisted=False)
    
    return render(request, 'candidates_tested.html', {
        'test_applications': test_applications,  
        'shortlisted': shortlisted,              
        'non_shortlisted': non_shortlisted,      
        'current_filter': filter_param           
    })

from django.views.decorators.http import require_POST

@login_required(login_url='recruiter_login')
@require_POST
def toggle_shortlist(request, test_app_id):
    test_app = get_object_or_404(TestApplication, id=test_app_id)
    

    if test_app.application.job.recruiter.user != request.user:
        return HttpResponseForbidden()

    test_app.shortlisted = not test_app.shortlisted
    test_app.save()
    
    return redirect('candidates_tested_view')


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import TestApplication

@login_required
def view_test_results(request, test_application_id):
    test_application = get_object_or_404(TestApplication, id=test_application_id)

    user = request.user
    is_recruiter = hasattr(user, 'recruiter')
    is_candidate = hasattr(user, 'studentuser')

    
    return render(request, 'view_test_results.html', {
        'test_application': test_application,
    })



@login_required
def reject_candidate(request, test_app_id):
    test_app = get_object_or_404(TestApplication, id=test_app_id)
    if request.method == 'POST':
        test_app.application.status = 'Rejected'
        test_app.application.save()
    return redirect('candidates_tested_view')
from django.shortcuts import render, get_object_or_404
from .models import BlogPost

def blog_list(request):
    posts = BlogPost.objects.order_by('-created_at')
    return render(request, 'blog_list.html', {'posts': posts})

def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    return render(request, 'blog_detail.html', {'post': post})



from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Apply, Recruiter

@login_required(login_url='recruiter_login')
def resume_bank(request):
    try:
        recruiter = Recruiter.objects.get(user=request.user)
    except Recruiter.DoesNotExist:
        return render(request, 'error.html', {'message': 'Recruiter profile not found'})

    applications = Apply.objects.filter(job__recruiter=recruiter).order_by('-applydate')

    return render(request, 'resume_bank.html', {
        'applications': applications
    })

from .models import Recruiter, ContactMessage,StudentUser
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages



@login_required(login_url='user_login')
def recruiter_profile(request, recruiter_id):
    recruiter = get_object_or_404(Recruiter, id=recruiter_id)
    

    student = None
    
   
    if hasattr(request.user, 'studentuser'):
        student = request.user.studentuser

    if request.method == "POST":
       
        if not student:
            messages.error(request, "Only students can send messages to recruiters.")
            return redirect('recruiter_profile', recruiter_id=recruiter.id)
            
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        ContactMessage.objects.create(
            sender=request.user,
            recruiter=recruiter,
            subject=subject,
            message=message
        )

        messages.success(request, "Your message was sent successfully.")
        return redirect('recruiter_profile', recruiter_id=recruiter.id)

    return render(request, 'recruiter_profile.html', {
        'recruiter': recruiter,
        'student': student  
    })


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import ContactMessage, Recruiter

from .models import ContactMessage, StudentUser

@login_required
def recruiter_inbox(request):
    try:
        recruiter = Recruiter.objects.get(user=request.user)
        messages_qs = ContactMessage.objects.filter(
            recruiter=recruiter
        ).select_related('sender')  

        return render(request, 'recruiter_inbox.html', {
            'messages': messages_qs,
            'recruiter': recruiter
        })
    except Recruiter.DoesNotExist:
        messages.error(request, "You don't have a recruiter profile.")
        return redirect('recruiter_dashboard')



from .models import RecruiterMessage


@login_required(login_url='recruiter_login')
def reply_to_student(request, student_id):
    try:
        student = StudentUser.objects.get(id=student_id)
        recruiter = Recruiter.objects.get(user=request.user)
        
        if request.method == 'POST':
            subject = request.POST.get('subject', '').strip()
            message = request.POST.get('message', '').strip()
            
            if not subject or not message:
                messages.error(request, "Both subject and message are required")
            else:
                RecruiterMessage.objects.create(
                    student=student,
                    recruiter=recruiter,
                    subject=subject,
                    message=message
                )
                messages.success(request, "Your reply has been sent")
                return redirect('recruiter_inbox')
        
        
        default_subject = f"Re: Your application"
        
        return render(request, 'reply_to_student.html', {
            'student': student,
            'default_subject': default_subject
        })
        
    except StudentUser.DoesNotExist:
        messages.error(request, "Student not found")
        return redirect('recruiter_inbox')
    except Recruiter.DoesNotExist:
        messages.error(request, "Recruiter profile not found")
        return redirect('recruiter_dashboard')
# job/views.py

# views.py
@login_required(login_url='user_login')
def student_inbox(request):
    try:
        student = StudentUser.objects.get(user=request.user)
        replies = RecruiterMessage.objects.filter(
            student=student
        ).select_related(
            'recruiter',
            'recruiter__user'
        ).order_by('-sent_at')
        
        return render(request, 'student_inbox.html', {
            'replies': replies
        })
        
    except StudentUser.DoesNotExist:
        messages.error(request, "Student profile not found")
        return redirect('user_home')
    
from .models import ContactMessage 

@login_required(login_url='user_login')
def student_reply_to_recruiter(request, recruiter_id):
    if request.method == 'POST':
        recruiter = get_object_or_404(Recruiter, id=recruiter_id)
        student_user = get_object_or_404(StudentUser, user=request.user)

        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if subject and message:
           
            ContactMessage.objects.create(
                sender=request.user,
                recruiter=recruiter,
                subject=subject,
                message=message
            )
            messages.success(request, "Your reply was sent to the recruiter.")
        else:
            messages.error(request, "Subject and message cannot be empty.")

    return redirect('student_inbox')


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import Recruiter, Apply, job

@login_required(login_url='/recruiter_login/')
def all_activities_view(request):
    
    try:
        recruiter = Recruiter.objects.get(user=request.user)
    except Recruiter.DoesNotExist:
        return render(request, 'unauthorized.html', status=403)

    jobs = job.objects.filter(recruiter=recruiter).order_by('-creationdate')
    applications = Apply.objects.filter(job__recruiter=recruiter).order_by('-applydate')

    recent_activities = []

    for j in jobs:
        recent_activities.append({
            'title': 'Job Posted',
            'description': f'You posted the job: "{j.title}".',
            'time': j.creationdate,
            'icon': 'briefcase',
            'color': 'primary'
        })

    for app in applications:
        recent_activities.append({
            'title': 'New Applicant',
            'description': f'{app.student.user.get_full_name()} applied for "{app.job.title}".',
            'time': app.applydate,
            'icon': 'user-check',
            'color': 'success'
        })

   
    recent_activities.sort(key=lambda x: x['time'], reverse=True)

    
    for act in recent_activities:
        act['time'] = act['time'].strftime('%b %d, %Y')

    return render(request, 'all_activities.html', {
        'notifications': recent_activities
    })
