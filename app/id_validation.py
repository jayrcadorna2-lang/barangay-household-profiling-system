"""Private resident ID documents; OCR suggestions are never proof of authenticity."""
import io
import re
from datetime import date
from PIL import Image
from flask import request
from app import db
from app.models import ResidentID

CATEGORIES = {'pwd': 'PWD', 'solo_parent': 'Solo Parent', 'senior_citizen': 'Senior Citizen'}
MAX_SIZE = 5 * 1024 * 1024

def collect_documents(resident, birth_date):
    today = date.today()
    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    active = {'pwd': request.form.get('is_pwd') == 'on', 'solo_parent': request.form.get('is_solo_parent') == 'on', 'senior_citizen': age >= 60}
    existing = {d.category: d for d in resident.id_documents} if resident else {}
    changes = []
    for category, label in CATEGORIES.items():
        old = existing.get(category)
        if not active[category]:
            if old: changes.append((category, None, None, None))
            continue
        upload = request.files.get(category + '_id_file')
        number = request.form.get(category + '_id_number', '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9][A-Z0-9 /-]{2,79}', number) or not any(c.isdigit() for c in number):
            raise ValueError(f'Enter a valid {label} ID number.')
        key = re.sub(r'[^A-Z0-9]', '', number)
        duplicate = ResidentID.query.filter_by(category=category, normalized_number=key).first()
        if duplicate and (not resident or duplicate.resident_id != resident.id):
            raise ValueError(f'This {label} ID number is already registered.')
        if upload and upload.filename:
            raw = upload.stream.read(MAX_SIZE + 1)
            if len(raw) > MAX_SIZE: raise ValueError(f'{label} ID must not exceed 5 MB.')
            try:
                with Image.open(io.BytesIO(raw)) as img:
                    if img.format not in ('JPEG', 'PNG') or img.width * img.height > 20_000_000: raise ValueError()
                    img.verify()
                with Image.open(io.BytesIO(raw)) as img:
                    img.load()
                    out = io.BytesIO()
                    img.convert('RGB').save(out, format='JPEG', quality=90)
                    data = out.getvalue()
                if len(data) > MAX_SIZE: raise ValueError()
            except Exception as exc:
                raise ValueError(f'{label} ID must be a readable JPG or PNG image under 5 MB.') from exc
        elif old:
            data = old.image_data
        else:
            raise ValueError(f'Please upload the {label} ID.')
        if old and not (upload and upload.filename) and old.number == number:
            continue
        changes.append((category, number, key, data))
    return changes

def apply_documents(resident, changes):
    existing = {d.category: d for d in resident.id_documents}
    for category, number, key, data in changes:
        old = existing.get(category)
        if number is None:
            resident.id_documents.remove(old)
        else:
            doc = old or ResidentID(category=category)
            doc.number, doc.normalized_number, doc.image_data = number, key, data
            doc.status = 'Pending'
            doc.verified_by = None
            doc.verified_at = None
            if not old: resident.id_documents.append(doc)
