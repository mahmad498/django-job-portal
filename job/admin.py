from django.contrib import admin
from .models import StudentUser,Recruiter,job,JobSeekerProfile,Apply,Test,Question,TestApplication,TestResponse,Interview,Notification,ContactMessage,RecruiterMessage

# Register your models here.
admin.site.register(StudentUser)

admin.site.register(Recruiter)
admin.site.register(job)
admin.site.register(JobSeekerProfile)

admin.site.register(Apply)

admin.site.register(Test)
admin.site.register(Question)
admin.site.register(TestApplication)
admin.site.register(TestResponse)
admin.site.register(Interview)
admin.site.register(Notification)
admin.site.register(ContactMessage)
admin.site.register(RecruiterMessage)



from django.contrib import admin
from .models import BlogPost

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    list_display = ['title', 'author', 'created_at']
