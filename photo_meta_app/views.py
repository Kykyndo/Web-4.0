import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, Http404
from .forms import PhotoMetaForm
from . import utils
from .models import PhotoMeta
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
import json
def index(request):
    source = request.GET.get('source', 'file')
    context = {'source': source}
    if source == 'file':
        context['files'] = utils.list_all_files()
    else:
        qs = PhotoMeta.objects.all().order_by('-created_at')
        paginator = Paginator(qs, 20)
        page = request.GET.get('page',1)
        context['page_obj'] = paginator.get_page(page)
    return render(request, 'photo_meta_app/index.html', context)
def add_metadata(request):
    if request.method == 'POST':
        form = PhotoMetaForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data.copy()
            photo = data.pop('photo_file', None)
            if photo:
                size_bytes = photo.size
                if size_bytes < 1024:
                    size_str = f"{size_bytes} байт"
                elif size_bytes < 1024*1024:
                    size_str = f"{size_bytes/1024:.1f} КБ"
                else:
                    size_str = f"{size_bytes/(1024*1024):.1f} МБ"
                data['file_size'] = size_str
                data['photo_name'] = photo.name
            else:
                data['file_size']=''
                data['photo_name']=''
            tags = data.get('tags') or ''
            tags_list = [t.strip() for t in tags.split(',') if t.strip()]
            data['tags'] = tags_list
            if data.get('date_taken'):
                data['date_taken'] = data['date_taken'].isoformat()
            dest = data.pop('save_destination','file')
            if dest == 'file':
                fmt = data.pop('export_format','json')
                if fmt == 'json':
                    path = utils.save_dict_as_json(data)
                else:
                    path = utils.save_dict_as_xml(data)
                messages.success(request, f'Сохранено в файл: {os.path.basename(path)}')
                return redirect('photo_meta_app:index')
            else:
                title = data.get('title')
                photographer = data.get('photographer') or ''
                date_taken = data.get('date_taken') or None
                exists = PhotoMeta.objects.filter(title=title, photographer=photographer, date_taken=date_taken).exists()
                if exists:
                    messages.info(request, 'Запись уже существует в базе (дубликат), не добавлено.')
                    return redirect('photo_meta_app:index')
                pm = PhotoMeta.objects.create(
                    title=title,
                    photographer=photographer,
                    date_taken=date_taken if date_taken else None,
                    location=data.get('location') or '',
                    tags=','.join(tags_list),
                    camera=data.get('camera') or '',
                    resolution=data.get('resolution') or '',
                    license=data.get('license') or '',
                    source_url=data.get('source_url') or '',
                    file_size=data.get('file_size') or '',
                    photo_name=data.get('photo_name') or ''
                )
                messages.success(request, 'Сохранено в базу данных.')
                return redirect('photo_meta_app:index')
        else:
            messages.error(request, 'Проверьте правильность формы')
    else:
        form = PhotoMetaForm()
    return render(request, 'photo_meta_app/add_metadata.html', {'form': form})
def ajax_search(request):
    q = request.GET.get('q','').strip()
    if not q:
        return JsonResponse({'results':[]})
    qs = PhotoMeta.objects.filter(
        (PhotoMeta.objects.model.objects.none())  # placeholder to avoid NameError
    )
    # proper filter:
    qs = PhotoMeta.objects.filter(title__icontains=q) | PhotoMeta.objects.filter(photographer__icontains=q) | PhotoMeta.objects.filter(tags__icontains=q)
    qs = qs.order_by('-created_at')[:50]
    results = []
    for obj in qs:
        results.append({
            'id': obj.id,
            'title': obj.title,
            'photographer': obj.photographer,
            'date_taken': obj.date_taken.isoformat() if obj.date_taken else '',
            'tags': obj.tags,
        })
    return JsonResponse({'results': results})
def edit_record(request, pk):
    obj = get_object_or_404(PhotoMeta, pk=pk)
    from django.forms import ModelForm
    class PMForm(ModelForm):
        class Meta:
            model = PhotoMeta
            fields = ['title','photographer','date_taken','location','tags','camera','resolution','license','source_url','file_size','photo_name']
    if request.method == 'POST':
        form = PMForm(request.POST, instance=obj)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Изменения сохранены')
                return redirect('photo_meta_app:index')
            except Exception as e:
                messages.error(request, 'Ошибка при сохранении: '+str(e))
        else:
            messages.error(request, 'Проверьте значения')
    else:
        form = PMForm(instance=obj)
    return render(request, 'photo_meta_app/edit.html', {'form': form, 'obj': obj})
from django.views.decorators.http import require_POST
@require_POST
def delete_record(request, pk):
    obj = get_object_or_404(PhotoMeta, pk=pk)
    obj.delete()
    return JsonResponse({'ok': True})
