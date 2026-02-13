from django.db import models

# Create your models here.
from django.db import models

# Create your models here.
class Account(models.Model):
    username = models.CharField(max_length=64)
    password = models.CharField(max_length=64)
    email = models.EmailField()
    date_of_creation = models.DateField(auto_now_add=True)
    has_permissions = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.email} - {self.username}'

    def get_amount_of_questions(self):
        return len(self.question_set.all())

    def get_date(self):
        return self.date_of_creation.strftime("%d/%m/%Y")

    def get_amount_of_views(self):
        views = 0
        for q in self.question_set.all():
            views += q.phase.view_count
        return f'{views:,d}'
