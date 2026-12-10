# Resident ID update

Copy the updated source files into your existing project (keep your original instance folder and .git). Back up instance/barangay.db first. The new resident_ids table is created automatically on startup; existing residents remain unchanged. Old records require supporting documents on their next edit if applicable. Age-based reports remain unchanged. IDs are stored as private JPEG blobs in SQLite and included in database backups; protect those backups. Replacing or removing a category deletes its old document. Only administrators and secretaries can review documents. Existing health-worker edit permission is retained. OCR uses Tesseract.js in the browser and needs internet to load the library/model; no paid API key. OCR is a suggestion, not authentication. Only JPG/PNG are supported in this version; PDF is not supported. Use dummy IDs for tests.

PowerShell (existing venv):
```
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY = "your-existing-private-secret"
python run.py
python -m pytest -v
```

Test: select PWD/solo parent and upload a dummy ID; confirm OCR or correct manually; test missing image, oversized image, duplicate number, age 60, editing without reupload, document review, and unauthorized access. On Render use persistent storage for SQLite; ephemeral storage loses all records on redeploy. Do not publish IDs or database files. Existing database path is instance/barangay.db; configure persistent storage accordingly. No live deployment or browser OCR testing was performed here.
