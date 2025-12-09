import os
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse, Http404
from .forms import PhotoMetaForm
from . import utils

def index(request):
    files = utils.list_all_files()
    has_any = bool(files['json'] or files['xml'])
    return render(request, 'photo_meta_app/index.html', {'files': files, 'has_any': has_any})

def add_metadata(request):
    if request.method == 'POST':
        form = PhotoMetaForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data.copy()
            tags = data.get('tags')
            if tags:
                data['tags'] = [t.strip() for t in tags.split(',') if t.strip()]
            else:
                data['tags'] = []
            export_format = data.pop('export_format')
            if export_format == 'json':
                path = utils.save_dict_as_json(data)
            else:
                path = utils.save_dict_as_xml(data)
            messages.success(request, f'Сохранено в файл: {os.path.basename(path)}')
            return redirect('photo_meta_app:index')
        else:
            messages.error(request, 'Форма содержит ошибки')
    else:
        form = PhotoMetaForm()
    return render(request, 'photo_meta_app/add_metadata.html', {'form': form})

def upload_file(request):
    if request.method == 'POST' and request.FILES.get('data_file'):
        uploaded = request.FILES['data_file']
        temp_name = utils.generate_safe_filename('upload')
        temp_path = os.path.join(utils.TMP_DIR, temp_name)
        with open(temp_path, 'wb') as f:
            for chunk in uploaded.chunks():
                f.write(chunk)
        ok, kind, data, ext = utils.detect_and_validate_uploaded_file(temp_path)
        if not ok:
            try:
                os.remove(temp_path)
            except Exception:
                pass
            messages.error(request, 'Файл не валиден: ' + kind)
            return redirect('photo_meta_app:upload_file')
        # valid: move to appropriate folder with safe name
        final_name = utils.generate_safe_filename(ext)
        if ext == 'json':
            dest = os.path.join(utils.UPLOAD_DIR_JSON, final_name)
        else:
            dest = os.path.join(utils.UPLOAD_DIR_XML, final_name)
        os.replace(temp_path, dest)
        messages.success(request, f'Файл загружен как {os.path.basename(dest)}')
        return redirect('photo_meta_app:index')
    return render(request, 'photo_meta_app/upload.html')

def view_file(request, filename):
    # Не доверяем имени — ищем в каталогах
    for folder in (utils.UPLOAD_DIR_JSON, utils.UPLOAD_DIR_XML):
        path = os.path.join(folder, filename)
        if os.path.exists(path) and os.path.isfile(path):
            ok, kind, data = utils.read_file_content(path)
            if not ok:
                raise Http404('Файл не валиден')
            return render(request, 'photo_meta_app/file_view.html', {'data': data, 'filename': filename, 'kind': kind})
    raise Http404('Файл не найден')



# --- New: upload raw files without requiring metadata structure ---
def upload_raw(request):
    """Allow uploading arbitrary JSON or XML files and save them under safe name without structure validation."""
    from django.conf import settings
    if request.method == 'POST' and request.FILES.get('data_file'):
        uploaded = request.FILES['data_file']
        # ensure extension
        fn = uploaded.name
        ext = fn.split('.')[-1].lower()
        if ext not in ('json', 'xml'):
            messages.error(request, 'Разрешены только файлы с расширением .json или .xml')
            return redirect('photo_meta_app:upload_raw')
        temp_name = utils.generate_safe_filename(ext)
        dest_folder = utils.UPLOAD_DIR_JSON if ext == 'json' else utils.UPLOAD_DIR_XML
        dest = os.path.join(dest_folder, temp_name)
        try:
            with open(dest, 'wb') as f:
                for chunk in uploaded.chunks():
                    f.write(chunk)
            messages.success(request, f'Файл сохранён как {os.path.basename(dest)}')
            return redirect('photo_meta_app:index')
        except Exception as e:
            messages.error(request, 'Ошибка при сохранении: ' + str(e))
            return redirect('photo_meta_app:upload_raw')
    return render(request, 'photo_meta_app/upload_raw.html')

# --- New: view raw file contents (no validation) ---
def view_raw(request, filename):
    # Search in json and xml folders
    for folder in (utils.UPLOAD_DIR_JSON, utils.UPLOAD_DIR_XML):
        path = os.path.join(folder, filename)
        if os.path.exists(path) and os.path.isfile(path):
            ok, text_or_err = utils.read_raw_file(path)
            if not ok:
                raise Http404('Не удалось прочитать файл: ' + text_or_err)
            return render(request, 'photo_meta_app/file_view_raw.html', {'filename': filename, 'text': text_or_err})
    raise Http404('Файл не найден')

# --- New: combined AJAX search across DB and files ---
def ajax_search_all(request):
    q = request.GET.get('q','').strip()
    results = {'db': [], 'files': []}
    if not q:
        return JsonResponse(results)
    # Search DB
    try:
        qs = PhotoMeta.objects.filter(
            models.Q(title__icontains=q) | models.Q(photographer__icontains=q) | models.Q(tags__icontains=q)
        ).order_by('-created_at')[:50]
        for obj in qs:
            results['db'].append({
                'id': obj.id,
                'title': obj.title,
                'photographer': obj.photographer,
                'date_taken': obj.date_taken.isoformat() if obj.date_taken else '',
                'tags': obj.tags,
            })
    except Exception:
        results['db'] = []

    # Search files: scan json and xml folders; check if q in file content or filename
    for folder, kind in ((utils.UPLOAD_DIR_JSON, 'json'), (utils.UPLOAD_DIR_XML, 'xml')):
        if os.path.exists(folder):
            for fn in os.listdir(folder):
                if fn.startswith('.'): continue
                path = os.path.join(folder, fn)
                if not os.path.isfile(path): continue
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        text = f.read()
                    if q.lower() in fn.lower() or q.lower() in text.lower():
                        snippet = None
                        idx = text.lower().find(q.lower())
                        if idx!=-1:
                            start = max(0, idx-60)
                            end = min(len(text), idx+60)
                            snippet = text[start:end].replace('\n',' ')
                        results['files'].append({'name': fn, 'kind': kind, 'snippet': snippet})
                except Exception:
                    continue
    return JsonResponse(results)
