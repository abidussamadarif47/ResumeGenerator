import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os, json, datetime

from data_model import ResumeData, Experience, Education
from resume_builder import export_pdf, export_docx, export_html

APP_TITLE = "Resume Generator"
EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")
TEMPLATE_HTML = os.path.join(os.path.dirname(__file__), "templates", "base.html")

class ResumeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1100x720")
        self.resizable(True, True)

        self.data = ResumeData()
        self.photo_preview = None

        self._build_ui()

    def _build_ui(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_info = ttk.Frame(nb)
        self.tab_exp = ttk.Frame(nb)
        self.tab_edu = ttk.Frame(nb)
        self.tab_preview = ttk.Frame(nb)

        nb.add(self.tab_info, text="Basic Info")
        nb.add(self.tab_exp, text="Experience")
        nb.add(self.tab_edu, text="Education")
        nb.add(self.tab_preview, text="Preview & Export")

        self._build_info(self.tab_info)
        self._build_exp(self.tab_exp)
        self._build_edu(self.tab_edu)
        self._build_preview(self.tab_preview)

        # menu
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Load JSON", command=self.load_json)
        filemenu.add_command(label="Save JSON", command=self.save_json)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.destroy)
        menubar.add_cascade(label="File", menu=filemenu)
        self.config(menu=menubar)

    def _build_info(self, parent):
        frm = ttk.Frame(parent); frm.pack(fill="both", expand=True, padx=10, pady=10)
        # left
        left = ttk.Frame(frm); left.pack(side="left", fill="both", expand=True, padx=(0,10))
        self.e_name = self._labeled_entry(left, "Full Name")
        self.e_title = self._labeled_entry(left, "Title (e.g., Student / Developer)")
        self.e_email = self._labeled_entry(left, "Email")
        self.e_phone = self._labeled_entry(left, "Phone")
        self.e_address = self._labeled_entry(left, "Address")

        ttk.Label(left, text="Summary").pack(anchor="w")
        self.t_summary = tk.Text(left, height=6)
        self.t_summary.pack(fill="x", pady=(0,10))

        self.e_skills = self._labeled_entry(left, "Skills (comma separated)")
        self.e_projects = self._labeled_entry(left, "Projects (comma separated)")

        # right - photo
        right = ttk.Frame(frm); right.pack(side="left", fill="y")
        ttk.Label(right, text="Profile Photo (optional)").pack(anchor="w")
        self.lbl_photo = ttk.Label(right, text="No Photo", relief="groove", width=25)
        self.lbl_photo.pack(pady=6)
        ttk.Button(right, text="Choose Photo...", command=self.choose_photo).pack()

    def _labeled_entry(self, parent, label, width=50):
        ttk.Label(parent, text=label).pack(anchor="w")
        e = ttk.Entry(parent, width=width)
        e.pack(fill="x", pady=(0,10))
        return e

    def _build_exp(self, parent):
        top = ttk.Frame(parent); top.pack(fill="x", padx=10, pady=10)
        ttk.Button(top, text="Add Experience", command=self.add_exp).pack(side="left")
        ttk.Button(top, text="Remove Selected", command=self.remove_exp).pack(side="left", padx=6)

        cols = ("company","role","start","end","desc")
        self.tree_exp = ttk.Treeview(parent, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree_exp.heading(c, text=c.capitalize())
            self.tree_exp.column(c, width=180 if c in ("company","role","desc") else 80)
        self.tree_exp.pack(fill="both", expand=True, padx=10, pady=(0,10))

    def _build_edu(self, parent):
        top = ttk.Frame(parent); top.pack(fill="x", padx=10, pady=10)
        ttk.Button(top, text="Add Education", command=self.add_edu).pack(side="left")
        ttk.Button(top, text="Remove Selected", command=self.remove_edu).pack(side="left", padx=6)

        cols = ("institution","degree","start","end","desc")
        self.tree_edu = ttk.Treeview(parent, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree_edu.heading(c, text=c.capitalize())
            self.tree_edu.column(c, width=180 if c in ("institution","degree","desc") else 80)
        self.tree_edu.pack(fill="both", expand=True, padx=10, pady=(0,10))

    def _build_preview(self, parent):
        frm = ttk.Frame(parent); frm.pack(fill="x", padx=10, pady=10)
        ttk.Button(frm, text="Preview HTML", command=self.preview_html).pack(side="left")
        ttk.Button(frm, text="Export PDF", command=self.export_pdf).pack(side="left", padx=6)
        ttk.Button(frm, text="Export DOCX", command=self.export_docx).pack(side="left", padx=6)
        ttk.Button(frm, text="Export HTML", command=self.export_html).pack(side="left", padx=6)

        self.lbl_status = ttk.Label(parent, text="")
        self.lbl_status.pack(fill="x", padx=10, pady=10)

    # --- Handlers ---
    def choose_photo(self):
        path = filedialog.askopenfilename(filetypes=[("Images","*.png;*.jpg;*.jpeg;*.webp;*.bmp")])
        if not path: return
        self.data.photo_path = path
        try:
            im = Image.open(path)
            im.thumbnail((200,200))
            self.photo_preview = ImageTk.PhotoImage(im)
            self.lbl_photo.configure(image=self.photo_preview, text="")
        except Exception:
            self.lbl_photo.configure(text="(Could not preview)", image="")

    def add_exp(self):
        self._open_exp_dialog()

    def remove_exp(self):
        sel = self.tree_exp.selection()
        for s in sel:
            self.tree_exp.delete(s)

    def add_edu(self):
        self._open_edu_dialog()

    def remove_edu(self):
        sel = self.tree_edu.selection()
        for s in sel:
            self.tree_edu.delete(s)

    def collect_form(self):
        self.data.name = self.e_name.get().strip()
        self.data.title = self.e_title.get().strip()
        self.data.email = self.e_email.get().strip()
        self.data.phone = self.e_phone.get().strip()
        self.data.address = self.e_address.get().strip()
        self.data.summary = self.t_summary.get("1.0", "end").strip()
        self.data.skills = [s.strip() for s in self.e_skills.get().split(",") if s.strip()]
        self.data.projects = [s.strip() for s in self.e_projects.get().split(",") if s.strip()]

        # experience
        self.data.experience.clear()
        for iid in self.tree_exp.get_children():
            v = self.tree_exp.item(iid)["values"]
            self.data.experience.append(Experience(company=v[0], role=v[1], start=v[2], end=v[3], desc=v[4]))

        # education
        self.data.education.clear()
        for iid in self.tree_edu.get_children():
            v = self.tree_edu.item(iid)["values"]
            self.data.education.append(Education(institution=v[0], degree=v[1], start=v[2], end=v[3], desc=v[4]))

    def _open_exp_dialog(self):
        d = tk.Toplevel(self); d.title("Add Experience"); d.geometry("420x340")
        entries = {}
        def entry(lbl):
            ttk.Label(d, text=lbl).pack(anchor="w")
            e = ttk.Entry(d); e.pack(fill="x", padx=6, pady=4); return e
        entries["company"] = entry("Company")
        entries["role"] = entry("Role")
        entries["start"] = entry("Start (e.g., 2023)")
        entries["end"] = entry("End (e.g., 2024 / Present)")
        ttk.Label(d, text="Description").pack(anchor="w")
        t_desc = tk.Text(d, height=6); t_desc.pack(fill="both", padx=6, pady=4)

        def ok():
            desc = t_desc.get("1.0", "end").strip()
            vals = (entries["company"].get(), entries["role"].get(), entries["start"].get(), entries["end"].get(), desc)
            self.tree_exp.insert("", "end", values=vals)
            d.destroy()
        ttk.Button(d, text="Add", command=ok).pack(pady=6)

    def _open_edu_dialog(self):
        d = tk.Toplevel(self); d.title("Add Education"); d.geometry("420x320")
        entries = {}
        def entry(lbl):
            ttk.Label(d, text=lbl).pack(anchor="w")
            e = ttk.Entry(d); e.pack(fill="x", padx=6, pady=4); return e
        entries["institution"] = entry("Institution")
        entries["degree"] = entry("Degree")
        entries["start"] = entry("Start (e.g., 2021)")
        entries["end"] = entry("End (e.g., 2023)")
        ttk.Label(d, text="Description").pack(anchor="w")
        t_desc = tk.Text(d, height=5); t_desc.pack(fill="both", padx=6, pady=4)

        def ok():
            desc = t_desc.get("1.0", "end").strip()
            vals = (entries["institution"].get(), entries["degree"].get(), entries["start"].get(), entries["end"].get(), desc)
            self.tree_edu.insert("", "end", values=vals)
            d.destroy()
        ttk.Button(d, text="Add", command=ok).pack(pady=6)

    def save_json(self):
        self.collect_form()
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON","*.json")])
        if not path: return
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.data.to_json())
        self._set_status(f"Saved data to {path}")

    def load_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path: return
        with open(path, "r", encoding="utf-8") as f:
            self.data = ResumeData.from_json(f.read())
        # fill form
        self.e_name.delete(0,"end"); self.e_name.insert(0, self.data.name)
        self.e_title.delete(0,"end"); self.e_title.insert(0, self.data.title)
        self.e_email.delete(0,"end"); self.e_email.insert(0, self.data.email)
        self.e_phone.delete(0,"end"); self.e_phone.insert(0, self.data.phone)
        self.e_address.delete(0,"end"); self.e_address.insert(0, self.data.address)
        self.t_summary.delete("1.0","end"); self.t_summary.insert("1.0", self.data.summary)
        self.e_skills.delete(0,"end"); self.e_skills.insert(0, ", ".join(self.data.skills))
        self.e_projects.delete(0,"end"); self.e_projects.insert(0, ", ".join(self.data.projects))

        # photo
        if self.data.photo_path and os.path.exists(self.data.photo_path):
            try:
                from PIL import Image, ImageTk
                im = Image.open(self.data.photo_path); im.thumbnail((200,200))
                self.photo_preview = ImageTk.PhotoImage(im)
                self.lbl_photo.configure(image=self.photo_preview, text="")
            except Exception:
                self.lbl_photo.configure(text="(Could not preview)", image="")
        else:
            self.lbl_photo.configure(text="No Photo", image="")

        # lists
        for t in self.tree_exp.get_children(): self.tree_exp.delete(t)
        for e in self.data.experience:
            self.tree_exp.insert("", "end", values=(e.company, e.role, e.start, e.end, e.desc))

        for t in self.tree_edu.get_children(): self.tree_edu.delete(t)
        for ed in self.data.education:
            self.tree_edu.insert("", "end", values=(ed.institution, ed.degree, ed.start, ed.end, ed.desc))

        self._set_status(f"Loaded data from {path}")

    def preview_html(self):
        # quick HTML preview by generating an HTML and opening in default browser
        self.collect_form()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(EXPORT_DIR, f"resume_preview_{ts}.html")
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            export_html(self.data, out, TEMPLATE_HTML)
            os.startfile(out) if hasattr(os, "startfile") else None
            self._set_status(f"Preview generated: {out}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to preview: {e}")

    def export_pdf(self):
        self.collect_form()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(EXPORT_DIR, f"resume_{ts}.pdf")
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            export_pdf(self.data, out)
            self._set_status(f"PDF saved: {out}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export PDF: {e}")

    def export_docx(self):
        self.collect_form()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(EXPORT_DIR, f"resume_{ts}.docx")
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            export_docx(self.data, out)
            self._set_status(f"DOCX saved: {out}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export DOCX: {e}")

    def export_html(self):
        self.collect_form()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(EXPORT_DIR, f"resume_{ts}.html")
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            export_html(self.data, out, TEMPLATE_HTML)
            self._set_status(f"HTML saved: {out}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export HTML: {e}")

    def _set_status(self, text):
        self.lbl_status.config(text=text)

if __name__ == "__main__":
    app = ResumeApp()
    app.mainloop()
