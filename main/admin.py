from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Area)
admin.site.register(SubArea)
admin.site.register(Exam)
admin.site.register(FileResource)
admin.site.register(Edition)
admin.site.register(Question)
admin.site.register(QuestionTextField)
admin.site.register(QuestionImageField)
admin.site.register(Phase)
admin.site.register(ResolutionTextField)
admin.site.register(ResolutionImageField)
admin.site.register(ResolutionYTField)
admin.site.register(Level)
