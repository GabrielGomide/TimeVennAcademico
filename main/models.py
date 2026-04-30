from django.db import models
from authentication.models import *
from collections import Counter

# Create your models here.
class Area(models.Model):
    name = models.CharField(max_length=64)
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f'{self.name}'

class SubArea(models.Model):
    name = models.CharField(max_length=64)
    emoji = models.CharField(max_length=8)
    description = models.CharField(max_length=255, blank=True)
    area = models.ForeignKey(Area, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.name} - {self.emoji}'

class Exam(models.Model):
    name = models.CharField(max_length=128)
    abbreviations = models.CharField(max_length=8)
    description = models.CharField(max_length=255, blank=True)
    subarea = models.ForeignKey(SubArea, on_delete=models.CASCADE)

    def __str__(self):
        return f'({self.abbreviations}) {self.name}'

class Edition(models.Model):
    name = models.CharField(max_length=128)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)

    def __str__(self):
        return f'({self.name})'

class Level(models.Model):
    name = models.CharField(max_length=128)
    edition = models.ForeignKey(Edition, on_delete=models.CASCADE)

    def __str__(self):
        return f'Level ({self.name}) of {self.edition.name}'

class Phase(models.Model):
    index = models.IntegerField()
    exam_paper = models.FileField(upload_to='documents/', default=None, null=True, blank=True)
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    view_count = models.IntegerField(default=0)
    visible = models.BooleanField(default=True)

    def __str__(self):
        return f'Phase {self.index} of {self.level.name} of {self.level.edition.name}'

    def get_authors_list(self):
        authors = []
        for q in self.question_set.all():
            authors.append(q.author)
        return dict(Counter(authors))

    def get_authors_list_str(self):
        d = self.get_authors_list()
        d = dict(reversed(sorted(d.items(), key=lambda item: item[1])))
        str = "Escrito por "
        for index, (key, value) in enumerate(d.items()):
            str += key.username
            if index < len(d.items()) - 2:
                str += ', '
            elif index < len(d.items()) - 1:
                str += ' e '
        return str

    def get_name(self):
        relation = ['Primeira', 'Segunda', 'Terceira', 'Quarta', 'Quinta', 'Sexta',
        'Sétima', 'Oitava']
        if self.index <= 8:
            return relation[self.index - 1] + ' Fase'
        else:
            return f'Fase {self.index}'

class Question(models.Model):
    author = models.ForeignKey(Account, on_delete=models.PROTECT, blank=True, null=True)
    main_text = models.TextField(max_length=65536, blank=True)
    final_answer = models.TextField(max_length=65536, blank=True)
    subject = models.CharField(max_length=255, blank=True)
    phase = models.ForeignKey(Phase, on_delete=models.CASCADE, blank=True)
    resolution_main_text = models.CharField(max_length=65536, blank=True)

    def __str__(self):
        return f'Question #{self.id} of Phase #{self.phase.id}'

    def get_position(self):
        return list(self.phase.question_set.all()).index(self) + 1

    def get_question_objects(self):
        obj = []
        obj_set_size = len(self.questiontextfield_set.all()) + len(self.questionimagefield_set.all())
        for i in range(obj_set_size):
            if len(self.questiontextfield_set.filter(position_in_question=i)) != 0:
                obj.append(['txt', self.questiontextfield_set.get(position_in_question=i)])
            elif len(self.questionimagefield_set.filter(position_in_question=i)) != 0:
                obj.append(['img', self.questionimagefield_set.get(position_in_question=i)])
        return obj

    def get_answer_objects(self):
        obj = []
        obj_set_size = len(self.resolutiontextfield_set.all()) + len(self.resolutionimagefield_set.all()) + len(self.resolutionytfield_set.all())
        for i in range(obj_set_size):
            if len(self.resolutiontextfield_set.filter(position_in_question=i)) != 0:
                obj.append(['txt', self.resolutiontextfield_set.get(position_in_question=i)])
            elif len(self.resolutionimagefield_set.filter(position_in_question=i)) != 0:
                obj.append(['img', self.resolutionimagefield_set.get(position_in_question=i)])
            elif len(self.resolutionytfield_set.filter(position_in_question=i)) != 0:
                obj.append(['yt', self.resolutionytfield_set.get(position_in_question=i)])
        return obj

class QuestionTextField(models.Model):
    text = models.TextField(max_length=65536)
    position_in_question = models.IntegerField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    def __str__(self):
        return f'Text field #{self.position_in_question} of question #{self.question.id}'

class QuestionImageField(models.Model):
    image = models.ImageField(upload_to='question_images')
    position_in_question = models.IntegerField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    height = models.FloatField()
    positioning = models.IntegerField()

    def __str__(self):
        return f'Image field #{self.position_in_question} of question #{self.question.id}'

class ResolutionTextField(models.Model):
    text = models.TextField(max_length=65536)
    position_in_question = models.IntegerField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    def __str__(self):
        return f'Text field #{self.position_in_question} of resolution of question #{self.question.id}'

class ResolutionImageField(models.Model):
    image = models.ImageField(upload_to='question_images')
    position_in_question = models.IntegerField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    height = models.FloatField()
    positioning = models.IntegerField()

    def __str__(self):
        return f'Image field #{self.position_in_question} of resolution of question #{self.question.id}'

class ResolutionYTField(models.Model):
    link = models.CharField(max_length=512)
    position_in_question = models.IntegerField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    def __str__(self):
        return f'Youtube field #{self.position_in_question} of resolution of question #{self.question.id}'

class FileResource(models.Model):
    name = models.CharField(max_length=256)
    resource = models.FileField(upload_to='documents/apostilas/', default=None, null=True)
    cover_page = models.ImageField(upload_to='documents/capas/')
    description = models.TextField(max_length=4096)
    subarea = models.ForeignKey(SubArea, on_delete=models.CASCADE)
    downloads = models.IntegerField(default=0)
    visible = models.BooleanField(default=True)

    def __str__(self):
        return self.name


