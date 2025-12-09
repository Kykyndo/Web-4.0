
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse, Http404, JsonResponse
from .forms import PhotoMetaForm
from . import utils
from .models import PhotoMeta
from django.views.decorators.http import require_POST
from django.core import serializers

def index(request):
    #Allow choosing source: 'files' or 'db'
    source = request.GET.get('source', 'files')
    files = utils.list_all_files()
    db_count = PhotoMeta.objects.count()
    return render(request, 'photo_meta_app/index.html', {'files': files, 'db_count': db_count, 'source': source})

def upload_file(request):
    if request.method == "POST":
        uploaded_file = request.FILES.get("file")
        return render(request, "upload_success.html", {"file": uploaded_file})
    return render(request, "upload.html")

def add_metadata(request):
    if request.method == 'POST':
        form = PhotoMetaForm(request.POST)
        if form.is_valid():
            data = {k: form.cleaned_data.get(k) for k in ['title','photographer','date_taken','location','tags','camera','resolution','license','source_url']}
            storage = form.cleaned_data.get('storage')
            if storage == 'db':
                # check duplicates: same title + photographer + date_taken
                exists = PhotoMeta.objects.filter(title__iexact=data['title'])
                if data.get('photographer'):
                    exists = exists.filter(photographer__iexact=data['photographer'])
                if data.get('date_taken'):
                    exists = exists.filter(date_taken=data['date_taken'])
                if exists.exists():
                    messages.warning(request, 'Запись уже присутствует в базе — запись не добавлена.')
                else:
                    PhotoMeta.objects.create(**{k:v for k,v in data.items() if v not in [None,'']})
                    messages.success(request, 'Данные сохранены в базе данных.')
                return redirect('photo_meta_app:add_metadata')
            else:
                # save to file using existing utils
                fmt = form.cleaned_data.get('export_format') or 'json'
                fname = utils.save_dict_to_file(data, fmt=fmt)
                messages.success(request, f'Данные сохранены в файл: {fname}')
                return redirect('photo_meta_app:add_metadata')
    else:
        form = PhotoMetaForm()
    return render(request, 'photo_meta_app/add_metadata.html', {'form': form})

def view_file(request, filename):
    # existing behavior: show file content
    data = utils.read_file_content(filename)
    if data is None:
        raise Http404('Файл не найден')
    return render(request, 'photo_meta_app/file_view.html', {'filename': filename, 'data': data})

def db_list(request):
    # show DB entries with search box (AJAX)
    entries = PhotoMeta.objects.all().order_by('-created')[:50]
    return render(request, 'photo_meta_app/db_list.html', {'entries': entries})

def db_search(request):
    q = request.GET.get('q','').strip()
    results = []
    if q:
        qs = PhotoMeta.objects.filter(
            models.Q(title__icontains=q) |
            models.Q(photographer__icontains=q) |
            models.Q(location__icontains=q) |
            models.Q(tags__icontains=q) |
            models.Q(camera__icontains=q)
        ).order_by('-created')[:100]
    else:
        qs = PhotoMeta.objects.all().order_by('-created')[:100]
    for e in qs:
        results.append({
            'id': e.id,
            'title': e.title,
            'photographer': e.photographer,
            'date_taken': e.date_taken.isoformat() if e.date_taken else '',
            'location': e.location,
            'tags': e.tags,
            'camera': e.camera,
        })
    return JsonResponse({'results': results})

def db_edit(request, pk):
    obj = get_object_or_404(PhotoMeta, pk=pk)
    if request.method == 'POST':
        form = PhotoMetaForm(request.POST)
        if form.is_valid():
            # validate logically (example: resolution must be WIDTHxHEIGHT)
            res = form.cleaned_data.get('resolution') or ''
            if res and 'x' in res:
                parts = res.split('x')
                try:
                    w = int(parts[0]); h = int(parts[1])
                    # ok
                except Exception:
                    form.add_error('resolution', 'Разрешение должно быть в формате WIDTHxHEIGHT, числа.')
            if not form.errors:
                for field in ['title','photographer','date_taken','location','tags','camera','resolution','license','source_url']:
                    setattr(obj, field, form.cleaned_data.get(field))
                # duplicate check excluding self
                exists = PhotoMeta.objects.filter(title__iexact=obj.title).exclude(pk=obj.pk)
                if obj.photographer:
                    exists = exists.filter(photographer__iexact=obj.photographer)
                if obj.date_taken:
                    exists = exists.filter(date_taken=obj.date_taken)
                if exists.exists():
                    messages.warning(request, 'Ещё одна запись с такими же ключевыми полями уже существует — изменения не сохранены.')
                else:
                    obj.save()
                    messages.success(request, 'Изменения сохранены.')
                    return redirect('photo_meta_app:db_list')
    else:
        initial = {f:getattr(obj,f) for f in ['title','photographer','date_taken','location','tags','camera','resolution','license','source_url']}
        form = PhotoMetaForm(initial=initial)
    return render(request, 'photo_meta_app/db_edit.html', {'form': form, 'obj': obj})

@require_POST
def delete_photo(request, pk):
    obj = get_object_or_404(PhotoMeta, pk=pk)
    obj.delete()
    messages.success(request, "Metadata deleted.")
    return redirect('index')
