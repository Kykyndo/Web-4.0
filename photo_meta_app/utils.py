import os, json, uuid
from xml.etree import ElementTree as ET
from django.conf import settings
UPLOAD_DIR_JSON = os.path.join(settings.MEDIA_ROOT, 'json')
UPLOAD_DIR_XML = os.path.join(settings.MEDIA_ROOT, 'xml')
TMP_DIR = os.path.join(settings.MEDIA_ROOT, 'tmp_uploads')
os.makedirs(UPLOAD_DIR_JSON, exist_ok=True)
os.makedirs(UPLOAD_DIR_XML, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)
def generate_safe_filename(ext: str) -> str:
    return f"{uuid.uuid4().hex}.{ext}"
def save_dict_as_json(data: dict, filename: str = None) -> str:
    if filename is None:
        filename = generate_safe_filename('json')
    path = os.path.join(UPLOAD_DIR_JSON, filename)
    def conv(o):
        if o is None:
            return None
        if isinstance(o, (dict,list,str,int,float,bool)):
            return o
        return str(o)
    safe = {k: conv(v) for k,v in data.items()}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(safe, f, ensure_ascii=False, indent=2)
    return path
def dict_to_xml(data: dict) -> ET.Element:
    root = ET.Element('photo')
    for k,v in data.items():
        if isinstance(v, list):
            parent = ET.SubElement(root, k)
            for item in v:
                it = ET.SubElement(parent, 'item')
                it.text = '' if item is None else str(item)
        else:
            child = ET.SubElement(root, k)
            child.text = '' if v is None else str(v)
    return root
def save_dict_as_xml(data: dict, filename: str = None) -> str:
    if filename is None:
        filename = generate_safe_filename('xml')
    path = os.path.join(UPLOAD_DIR_XML, filename)
    root = dict_to_xml(data)
    tree = ET.ElementTree(root)
    tree.write(path, encoding='utf-8', xml_declaration=True)
    return path
def list_all_files():
    res = {'json': [], 'xml': []}
    for folder,key in ((UPLOAD_DIR_JSON,'json'),(UPLOAD_DIR_XML,'xml')):
        if os.path.exists(folder):
            for fn in sorted(os.listdir(folder)):
                if fn.startswith('.'): continue
                path = os.path.join(folder, fn)
                if os.path.isfile(path):
                    res[key].append({'name': fn, 'path': path})
    return res
