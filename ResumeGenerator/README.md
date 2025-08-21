# 📄 Resume Generator (Tkinter + PDF/DOCX/HTML)

A real, usable desktop app to create resumes quickly. Fill a form, preview, and export to **PDF**, **DOCX**, or **HTML**.
- No paid API. 100% offline.
- Great for students and freshers.

## ✨ Features
- Tkinter GUI form for all fields
- Multiple **Experience** and **Education** entries
- **Skills** (comma separated) + **Projects**
- Upload a **profile photo** (optional)
- Export to **PDF** (ReportLab), **DOCX** (python-docx), or **HTML**
- Save/Load data as JSON (so you can edit later)
- Comes with a clean built-in layout

## 🛠️ Setup (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## 🧩 How to Use
1. Fill in the form (name, contact, summary, etc.).
2. Add multiple **Experience** / **Education** rows with the **Add** buttons.
3. Click **Save JSON** to save your data. Click **Load JSON** to load it back.
4. Click **Export PDF** / **Export DOCX** / **Export HTML**. Files will be saved in the `exports/` folder.

## 🗂️ Data Model (JSON)
```json
{
  "name": "Arif",
  "title": "Student / Developer",
  "email": "arif@example.com",
  "phone": "+8801XXXXXXXXX",
  "address": "Dhaka, Bangladesh",
  "summary": "Motivated CS student with interests in Python and data.",
  "skills": ["Python", "Tkinter", "SQL"],
  "projects": ["Smart Proctoring System", "Expense Tracker"],
  "experience": [
    {"company": "ABC Club", "role": "Tech Lead", "start": "2023", "end": "2024", "desc": "Led a small team; built tools."}
  ],
  "education": [
    {"institution": "XYZ College", "degree": "HSC", "start": "2021", "end": "2023", "desc": "Science group"}
  ],
  "photo_path": "path/to/photo.jpg"
}
```

## 📝 Notes
- PDF export uses ReportLab; DOCX uses python-docx.
- Photo is optional; large images are auto resized.
- You can edit the HTML template in `templates/base.html` for custom styles.
