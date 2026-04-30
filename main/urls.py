from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('area_editor/<int:id>', views.area_editor, name='area_editor'),
    path('create_exam/<int:id>', views.create_exam, name='create_exam'),
    path('create_fileresource/<int:id>', views.create_fileresource, name='create_fileresource'),
    path('exam_editor/<int:id>', views.exam_editor, name='exam_editor'),
    path('create_edition/<int:id>', views.create_edition, name='create_edition'),
    path('level_editor/<int:id>', views.level_editor, name='level_editor'),
    path('create_question/<int:id>', views.create_question, name='create_question'),
    path('create_phase/<int:id>', views.create_phase, name='create_phase'),
    path('add_question/<int:id>', views.add_question, name='add_question'),
    path('questoes/<int:id>', views.see_questions, name='see_questions'),
    path('rich/', views.rich_text, name='rich_text'),
    path('edition_editor/<int:id>', views.edition_editor, name='edition_editor'),
    path('create_level/<int:id>', views.create_level, name='create_level'),
    path('edicao/<int:id>', views.edition_viewer, name='edition_viewer'),
    path('prova/<int:id>', views.exam_viewer, name='exam_viewer'),
    path('conteudo/<int:id>', views.subarea_viewer, name='subarea_viewer'),
    path('area/<int:id>', views.area_viewer, name='area_viewer'),
    path('apostilas/area/<int:id>', views.area_resource_viewer, name='area_resource_viewer'),
    path('apostilas/<int:id>', views.single_resource_viewer, name='single_resource_viewer'),
    path('contas/', views.view_accounts, name='view_accounts'),
]