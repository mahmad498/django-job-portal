from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from django.db import models

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
        ("Prefer not to say", "Prefer not to say"),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=15)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    password = models.CharField(max_length=128)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



class UserType(models.TextChoices):
    STUDENT = 'student', _('Student')
    RECRUITER = 'recruiter', _('Recruiter')

class UserStatus(models.TextChoices):
    PENDING = 'Pending', _('Pending')
    ACTIVE = 'Active', _('Active')
    INACTIVE = 'Inactive', _('Inactive')


class StudentUser(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='studentuser')
    mobile = models.CharField(max_length=15)  # Changed max_length to 15 for phone number
    image = models.FileField(_("Profile Image"), upload_to='student_images/', max_length=100)
    gender = models.CharField(_("Gender"), max_length=50)
    type = models.CharField(max_length=50, choices=UserType.choices, default=UserType.STUDENT)

    def __str__(self):
        return f'{self.user.username} (Student)'

class Recruiter(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)  # Changed max_length to 15 for phone number
    image = models.FileField(_("Profile Image"), upload_to='recruiter_images/', max_length=100)
    gender = models.CharField(_("Gender"), max_length=50)
    company = models.CharField(_("Company"), max_length=100)
    type = models.CharField(max_length=50, choices=UserType.choices, default=UserType.RECRUITER)
    status = models.CharField(max_length=50, choices=UserStatus.choices, default=UserStatus.PENDING)

    def __str__(self):
        return f'{self.user.username} (Recruiter)'

from django.db import models
from .models import Recruiter 

class job(models.Model):
    STATUS_CHOICES = (
        ('Open', 'Open'),
        ('Close', 'Close'),
    )

    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    title = models.CharField(max_length=100)
    salary = models.FloatField()
    image = models.FileField()
    description = models.CharField(max_length=300)
    experience = models.CharField(max_length=50)
    location = models.CharField(max_length=100)
    skills = models.CharField(max_length=100)
    creationdate = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Open')

    def __str__(self):
        return self.title




from django.db import models
from django.contrib.auth.models import User

class JobSeekerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    skills = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username






from django.db import models
from django.utils import timezone
from .models import job, StudentUser  # Adjust imports if needed

class Apply(models.Model):
    STATUS_CHOICES = [
        ('Applied', 'Applied'),  # New default, instead of Pending
        ('Viewed', 'Viewed by Recruiter'),
        ('Interview', 'Interview Scheduled'),
        ('Rejected', 'Rejected'),
        ('Hired', 'Hired'),
    ]

    job = models.ForeignKey(job, on_delete=models.CASCADE)
    student = models.ForeignKey(StudentUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, default="Anonymous")
    education = models.CharField(max_length=200, default="Not specified")
    email = models.EmailField(default="not_provided@example.com")
    address = models.TextField(default="Not provided")
    skills = models.CharField(max_length=200, default="Not specified")
    resume = models.FileField(upload_to='applications/', null=True, blank=True)
    applydate = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Applied')  # updated choices & default

    def __str__(self):
        return f"{self.name} applied for {self.job.title}"


class Test(models.Model):
    job = models.OneToOneField('job', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    duration_minutes = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Test for {self.job.title}"




class Question(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option1 = models.CharField(max_length=255)
    option2 = models.CharField(max_length=255)
    option3 = models.CharField(max_length=255)
    option4 = models.CharField(max_length=255)
    correct_option = models.IntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])


class TestApplication(models.Model):
    application = models.OneToOneField(Apply, on_delete=models.CASCADE)
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(null=True, blank=True)
    shortlisted = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Test for {self.application.job.title} by {self.application.student.user.username}"

class TestResponse(models.Model):
    test_application = models.ForeignKey(TestApplication, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.IntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    is_correct = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('test_application', 'question')



class Interview(models.Model):
    application = models.ForeignKey(Apply, on_delete=models.CASCADE, related_name='interviews')
    scheduled_time = models.DateTimeField()
    duration_minutes = models.IntegerField(default=30)
    interview_type = models.CharField(max_length=100, choices=[
        ('In-person', 'In-person'),
        ('Phone', 'Phone'),
        ('Video', 'Video Call'),
    ])
    location_or_link = models.TextField(help_text="Physical address or meeting link")
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('Scheduled', 'Scheduled'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ], default='Scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interview for {self.application.job.title} with {self.application.student.user.get_full_name()}"        


from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField(default='No message')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.message[:50]}"        
    


from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class BlogPost(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='blog_images/', null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} ➝ {self.recruiter.user.username}"

class RecruiterMessage(models.Model):
    student = models.ForeignKey(StudentUser, on_delete=models.CASCADE)
    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE)
    subject = models.CharField(max_length=255,default="No Subject")
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reply to {self.student.user.get_full_name()}"


