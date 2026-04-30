from django.shortcuts import render, redirect
from django.http import HttpResponse, Http404
from django.db.models.functions import Lower
import fitz
import os
from .models import *

position_relation = {
    'Esquerda': -1,
    'Centro': 0,
    'Direita': 1
}

DEFAULT_HEIGHT = 300

def verification(request):
    if request.COOKIES.get('email'):
        email = request.COOKIES['email']
    else:
        return [False, redirect('auth_main')]
    
    if not Account.objects.filter(email=email).exists():
        return [False, redirect('auth_main')]

    account = Account.objects.filter(email=email)[0]

    if not account.has_permissions:
        return [False, redirect('auth_main')]

    return [True, account]

# Create your views here.
def main(request):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    areas = Area.objects.all()

    context = {'areas': areas}
    return render(request, 'main/main_dashboard.html', context)

def area_editor(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    sa = SubArea.objects.get(id=id)
    context = {
        'sa': sa
    }
    return render(request, 'main/area_editor.html', context)

def create_exam(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    sa = SubArea.objects.get(id=id)
    context = {
        'sa': sa
    }

    if request.method == 'POST':
        exam_name = request.POST.get('exam_name')
        exam_abbr = request.POST.get('exam_abbr')
        exam_desc = request.POST.get('exam_desc')

        if not Exam.objects.filter(abbreviations=exam_abbr).exists():
            exam = Exam(name=exam_name, abbreviations=exam_abbr, description=exam_desc, subarea=sa)
            exam.save()
            return redirect('area_editor', id)

    return render(request, 'main/create_exam.html', context)

def create_fileresource(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    sa = SubArea.objects.get(id=id)
    context = {
        'sa': sa
    }

    if request.method == 'POST':
        if request.FILES.get('fileresource'): #and request.FILES.get('fileresource_cover'):
            fileresource = request.FILES['fileresource']
            fileresource_name = request.POST.get('fileresource_name')
            fileresource_desc = request.POST.get('fileresource_desc')
            #fileresource_cover = request.FILES['fileresource_cover']

            fr = FileResource(name=fileresource_name, description=fileresource_desc, 
            subarea=sa)
            fr.resource = fileresource
            fr.save()

            doc = fitz.open('media/' + fr.resource.name)
            page = doc.load_page(0)
            pix = page.get_pixmap(dpi=300)
            pix.save(f"media/documents/capas/capa{fr.id}.png")
            doc.close()

            fr.cover_page = f"documents/capas/capa{fr.id}.png"
            fr.save()

            return redirect('area_editor', id)

    return render(request, 'main/create_fileresource.html', context)


def exam_editor(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    exam = Exam.objects.get(id=id)
    sa = exam.subarea
    context = {
        'exam': exam,
        'sa': sa,
        'editions': exam.edition_set.all().order_by(Lower('name')).reverse(),
    }
    return render(request, 'main/exam_editor.html', context)

def create_edition(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    exam = Exam.objects.get(id=id)
    sa = exam.subarea
    context = {
        'exam': exam,
        'sa': sa,
    }

    if request.method == 'POST':
        edition_name = request.POST.get('edition_name')

        if not Edition.objects.filter(name=edition_name).exists():
            edition = Edition(name=edition_name, exam=exam)
            edition.save()
            return redirect('exam_editor', exam.id)

    return render(request, 'main/create_edition.html', context)

def level_editor(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    selected_phase_id = None
    if request.session.get('phase_id'):
        selected_phase_id = request.session['phase_id']

    level = Level.objects.get(id=id)
    edition = level.edition
    exam = edition.exam
    subarea = exam.subarea

    if request.method == 'POST':
        if request.FILES.get('exam_paper'):
            exam_paper = request.FILES['exam_paper']
            phase_id = request.POST['phase_id']
            phase = Phase.objects.get(id=phase_id)
            phase.exam_paper = exam_paper
            phase.save()

    context = {
        'level': level,
        'edition': edition,
        'exam': exam,
        'subarea': subarea,
        'phases': level.phase_set.all(),
        'selected_phase_id': selected_phase_id,
    }
    return render(request, 'main/level_editor.html', context)

def create_question(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]
    q = Question.objects.get(id=id)

    context = {
        'question': q,
    }

    if request.method == 'POST':
        main_question_text = request.POST.get('question_maintext_rich')
        question_subject = request.POST.get('question_subject')
        question_final_answer = request.POST.get('question_final_answer')
        resolution_main_text = request.POST.get('resolution_maintext_rich')
        
        q.author = account
        q.main_text = main_question_text
        q.subject = question_subject
        q.final_answer = question_final_answer
        q.resolution_main_text = resolution_main_text
        q.save()

        q.questiontextfield_set.all().delete()
        q.resolutiontextfield_set.all().delete()
        q.questionimagefield_set.all().delete()
        q.resolutionimagefield_set.all().delete()
        q.resolutionytfield_set.all().delete()

        index = 0
        while True:
            if request.FILES.get(f'question_image{index}') != None or request.POST.get(f'question_submitted_image{index}'):
                image_height = request.POST.get(f'question_imageHeight{index}') or DEFAULT_HEIGHT
                image_position = request.POST.get(f'question_imagePosition{index}')
                image_pos = position_relation[image_position]
                imgf = QuestionImageField(position_in_question=index, question=q,
                height=image_height, positioning=image_pos)
                if request.FILES.get(f'question_image{index}') != None:
                    imgf.image = request.FILES.get(f'question_image{index}')
                else:
                    imgf.image.name = request.POST.get(f'question_submitted_image{index}').split('/media')[1]
                imgf.save()
            elif request.POST.get(f'question_text{index}') != None:
                add_text = request.POST.get(f'question_text{index}')
                textf = QuestionTextField(text=add_text, position_in_question=index, question=q)
                textf.save()
            else:
                break
            index += 1

        index = 0
        while True:
            if request.FILES.get(f'answer_image{index}') != None or request.POST.get(f'answer_submitted_image{index}'):
                image_height = request.POST.get(f'answer_imageHeight{index}') or DEFAULT_HEIGHT
                image_position = request.POST.get(f'answer_imagePosition{index}')
                image_pos = position_relation[image_position]

                imgf = ResolutionImageField(position_in_question=index, question=q,
                height=image_height, positioning=image_pos)

                if request.FILES.get(f'answer_image{index}') != None:
                    imgf.image = request.FILES.get(f'answer_image{index}')
                else:
                    imgf.image.name = request.POST.get(f'answer_submitted_image{index}').split('/media')[1]

                imgf.save()
            elif request.POST.get(f'answer_text{index}') != None:
                add_text = request.POST.get(f'answer_text{index}')
                textf = ResolutionTextField(text=add_text, position_in_question=index, question=q)
                textf.save()
            elif request.POST.get(f'answer_yt{index}') != None:
                add_yt = request.POST.get(f'answer_yt{index}')
                ytf = ResolutionYTField(link=add_yt, position_in_question=index, question=q)
                ytf.save()
            else:
                break
            index += 1
        return redirect('level_editor', q.phase.level.id)

    return render(request, 'main/create_question.html', context)    


def create_phase(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    level = Level.objects.get(id=id)
    index = len(level.phase_set.all()) + 1
    phase = Phase(index=index, level=level)
    phase.save()
    return redirect('level_editor', id)

def add_question(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    phase = Phase.objects.get(id=id)
    index = len(phase.question_set.all()) + 1
    question = Question(phase=phase)
    question.author = Account.objects.all()[0]
    question.save()
    request.session['phase_id'] = phase.id
    return redirect('level_editor', phase.level.id)

def see_questions(request, id):
    if not Phase.objects.filter(id=id).exists():
        raise Http404

    phase = Phase.objects.get(id=id)

    phase.view_count += 1
    phase.save()

    level = phase.level
    edition = level.edition
    context = {
        'phase': phase,
        'level': level,
        'edition': edition
    }
    return render(request, 'main/exam.html', context)

def rich_text(request):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    context = {}
    return render(request, 'main/rich_text.html', context)

def edition_editor(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]
    
    edition = Edition.objects.get(id=id)
    exam = edition.exam

    context = {
        'edition': edition,
        'exam': exam,
        'levels': edition.level_set.all().order_by(Lower('name')),
    }
    return render(request, 'main/edition_editor.html', context)

def create_level(request, id):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    edition = Edition.objects.get(id=id)
    exam = edition.exam
    context = {
        'edition': edition,
        'exam': exam,
    }

    if request.method == 'POST':
        level_name = request.POST.get('level_name')

        if not Level.objects.filter(edition=edition, name=level_name).exists():
            level = Level(name=level_name, edition=edition)
            level.save()
            return redirect('edition_editor', edition.id)

    return render(request, 'main/create_level.html', context)

def edition_viewer(request, id):
    if not Edition.objects.filter(id=id).exists():
        return redirect('auth_main')

    edition = Edition.objects.get(id=id)

    context = {
        'edition': edition,
        'levels': edition.level_set.all().order_by(Lower('name')),
    }

    return render(request, 'main/edition_viewer.html', context)

def exam_viewer(request, id):
    if not Exam.objects.filter(id=id).exists():
        return redirect('auth_main')

    exam = Exam.objects.get(id=id)

    context = {
        'exam': exam,
        'editions': reversed(exam.edition_set.all().order_by(Lower('name'))),
    }

    return render(request, 'main/exam_viewer.html', context)

def subarea_viewer(request, id):
    if not SubArea.objects.filter(id=id).exists():
        return redirect('auth_main')

    subarea = SubArea.objects.get(id=id)

    context = {
        'subarea': subarea,
        'exams': subarea.exam_set.all().order_by(Lower('name')),
    }

    return render(request, 'main/subarea_viewer.html', context)

def area_viewer(request, id):
    if not Area.objects.filter(id=id).exists():
        return redirect('auth_main')

    area = Area.objects.get(id=id)

    context = {
        'area': area,
        'subareas': area.subarea_set.all().order_by(Lower('name')),
    }

    return render(request, 'main/area_viewer.html', context)

def view_accounts(request):
    r = verification(request)
    if not r[0]: return r[1]
    else: account = r[1]

    accounts = Account.objects.all()

    context = {
        'accounts': accounts,
    }

    return render(request, 'main/account.html', context)

def area_resource_viewer(request, id):
    if not Area.objects.filter(id=id).exists():
        return redirect('auth_main')
    
    area = Area.objects.get(id=id)

    context = {
        'area': area,
        'subareas': area.subarea_set.all().order_by(Lower('name')),
        'YScroll': 0,
    }

    if request.method == "POST":
        y_scroll = request.POST.get('YScroll')
        fileresource_id = request.POST.get('ResourceId')

        context['YScroll'] = y_scroll

        if (FileResource.objects.filter(id=fileresource_id)):
            fr = FileResource.objects.get(id=fileresource_id)
            fr.downloads += 1
            fr.save()

    return render(request, 'main/area_resource_viewer.html', context)

def single_resource_viewer(request, id):
    if not FileResource.objects.filter(id=id).exists():
        return redirect('auth_main')

    fileresource = FileResource.objects.get(id=id)

    if not fileresource.visible:
        raise Http404

    context = {
        'fileresource': fileresource,
        'YScroll': 0,
    }

    if request.method == "POST":
        y_scroll = request.POST.get('YScroll')
        context['YScroll'] = y_scroll

        fileresource.downloads += 1
        fileresource.save()
    
    return render(request, 'main/single_resource_viewer.html', context)

def page_not_found(request, exception=None):
    print('HERE')
    return render(request, 'main/404.html')
