import sys
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import markdown
from xhtml2pdf import pisa

THEMES_CSS = {
    "Professional": {
        "text": "#334155", "h1": "#1e3a8a", "h2": "#2563eb", "h3": "#475569", "border": "#e2e8f0", "code_bg": "#f1f5f9"
    },
    "Emerald": {
        "text": "#1f2937", "h1": "#064e3b", "h2": "#059669", "h3": "#374151", "border": "#e5e7eb", "code_bg": "#f3f4f6"
    },
    "Sepia ": {
        "text": "#586e75", "h1": "#b58900", "h2": "#cb4b16", "h3": "#657b83", "border": "#eee8d5", "code_bg": "#eee8d5"
    },
    "Modern": {
        "text": "#e2e8f0", "h1": "#38bdf8", "h2": "#7dd3fc", "h3": "#94a3b8", "border": "#334155", "code_bg": "#0f172a"
    }
}

UI_THEMES = {
    "light": {
        "bg": "#f8fafc", "fg": "#0f172a", "text_bg": "#ffffff", "text_fg": "#334155",
        "sub_fg": "#64748b", "btn_import_bg": "#e2e8f0", "btn_import_fg": "#334155",
        "btn_clear_bg": "#f1f5f9", "btn_clear_fg": "#64748b", "btn_convert_bg": "#2563eb", "btn_convert_fg": "#ffffff"
    },
    "dark": {
        "bg": "#0f172a", "fg": "#f8fafc", "text_bg": "#1e293b", "text_fg": "#e2e8f0",
        "sub_fg": "#94a3b8", "btn_import_bg": "#334155", "btn_import_fg": "#e2e8f0",
        "btn_clear_bg": "#1e293b", "btn_clear_fg": "#94a3b8", "btn_convert_bg": "#3b82f6", "btn_convert_fg": "#ffffff"
    }
}


def get_system_theme():
    if sys.platform.startswith("win"):
        try:
            import winreg
            registry = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
            key = winreg.OpenKey(
                registry, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "light" if value == 1 else "dark"
        except Exception:
            return "light"
    elif sys.platform == "darwin":
        try:
            cmd = "defaults read -g AppleInterfaceStyle"
            stdout = subprocess.check_output(
                cmd, shell=True, stderr=subprocess.DEVNULL)
            if b"Dark" in stdout:
                return "dark"
        except Exception:
            pass
    return "light"


def convert_md_to_pdf(md_text, output_pdf_path, theme_name):
    html_content = markdown.markdown(
        md_text, extensions=['extra', 'codehilite'])

    t = THEMES_CSS.get(theme_name, THEMES_CSS["Professional"])

    styled_html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {{
                size: a4;
                margin: 2cm;
            }}

            body {{
                font-family: Helvetica, Arial, sans-serif;
                font-size: 11pt;
                line-height: 1.6;
                color: {t['text']};
            }}

            h1 {{ font-size: 24pt; color: {t['h1']}; margin-bottom: 15px; border-bottom: 1px solid {t['border']}; padding-bottom: 5px; }}
            h2 {{ font-size: 18pt; color: {t['h2']}; margin-top: 20px; margin-bottom: 10px; }}
            h3 {{ font-size: 14pt; color: {t['h3']}; margin-top: 15px; }}
            p {{ margin-bottom: 12px; text-align: justify; }}
            code {{ font-family: Courier, monospace; background-color: {t['code_bg']}; padding: 2px 4px; font-size: 10pt; }}
            pre {{ background-color: {t['code_bg']}; padding: 10px; border: 1px solid {t['border']}; margin-bottom: 15px; }}
            blockquote {{ border-left: 4px solid {t['border']}; padding-left: 10px; color: {t['h3']}; font-style: italic; margin: 15px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 15px; }}
            th, td {{ border: 1px solid {t['border']}; padding: 8px; text-align: left; }}
            th {{ background-color: {t['code_bg']}; font-weight: bold; }}
            li {{ margin-bottom: 5px; }}
        </style>
    </head>
        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
        <meta charset="UTF-8">
    <body>
        {html_content}
    </body>
    </html>
    """

    with open(output_pdf_path, "w+b") as result_file:
        pisa_status = pisa.CreatePDF(styled_html, dest=result_file)

    return not pisa_status.err


class Md2Pdf:
    def __init__(self, root):
        self.root = root
        self.root.title("Md2Pdf")
        self.root.geometry("750x650")

        icon = tk.PhotoImage(file="./icon.png")
        self.root.iconphoto(True, icon)

        self.current_ui_mode = None

        self.style = ttk.Style()
        self.style.theme_use("clam")

        main_frame = ttk.Frame(root, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = tk.Label(
            main_frame, text="Markdown to PDF Converter", font=("Segoe UI", 16, "bold"))
        self.title_label.pack(anchor="w", pady=(0, 5))

        self.subtitle_label = tk.Label(
            main_frame, text="Paste your Markdown code or import an existing .md file.", font=("Segoe UI", 10))
        self.subtitle_label.pack(anchor="w", pady=(0, 15))

        self.options_frame = ttk.Frame(main_frame)
        self.options_frame.pack(fill=tk.X, pady=(0, 15))

        self.theme_label = tk.Label(
            self.options_frame, text="PDF visual style :", font=("Segoe UI", 10, "bold"))
        self.theme_label.pack(side=tk.LEFT, padx=(0, 10))

        self.theme_selector = ttk.Combobox(self.options_frame, values=list(
            THEMES_CSS.keys()), state="readonly", font=("Segoe UI", 10))
        self.theme_selector.set("Professional")
        self.theme_selector.pack(side=tk.LEFT)

        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        self.text_area = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 11),
            bd=1,
            relief="solid",
            highlightthickness=0,
            padx=10,
            pady=10,
            height=2,
        )
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(text_frame, command=self.text_area.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)

        self.import_btn = tk.Button(
            btn_frame,
            text="Import .md",
            command=self.import_file,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.import_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.clear_btn = tk.Button(
            btn_frame,
            text="Delete",
            command=self.clear_text,
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.clear_btn.pack(side=tk.LEFT)

        self.convert_btn = tk.Button(
            btn_frame,
            text="Convert to PDF",
            command=self.convert_text,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        self.convert_btn.pack(side=tk.RIGHT)

        self.monitor_system_theme()

    def monitor_system_theme(self):
        sys_mode = get_system_theme()
        if sys_mode != self.current_ui_mode:
            self.apply_ui_theme(sys_mode)
        self.root.after(2000, self.monitor_system_theme)

    def apply_ui_theme(self, mode):
        self.current_ui_mode = mode
        colors = UI_THEMES[mode]

        self.root.configure(bg=colors["bg"])
        self.title_label.configure(bg=colors["bg"], fg=colors["fg"])
        self.subtitle_label.configure(bg=colors["bg"], fg=colors["sub_fg"])
        self.theme_label.configure(bg=colors["bg"], fg=colors["fg"])

        self.text_area.configure(
            bg=colors["text_bg"], fg=colors["text_fg"], insertbackground=colors["fg"])

        self.import_btn.configure(bg=colors["btn_import_bg"], fg=colors["btn_import_fg"],
                                  activebackground=colors["btn_import_bg"], activeforeground=colors["btn_import_fg"])
        self.clear_btn.configure(bg=colors["btn_clear_bg"], fg=colors["btn_clear_fg"],
                                 activebackground=colors["btn_clear_bg"], activeforeground=colors["btn_clear_fg"])
        self.convert_btn.configure(bg=colors["btn_convert_bg"], fg=colors["btn_convert_fg"],
                                   activebackground=colors["btn_convert_bg"], activeforeground=colors["btn_convert_fg"])

        self.style.configure("TFrame", background=colors["bg"])
        self.style.configure(
            "TCombobox", fieldbackground=colors["text_bg"], background=colors["btn_import_bg"], foreground=colors["text_fg"], arrowcolor=colors["fg"])
        self.style.map("TCombobox", fieldbackground=[
                       ("readonly", colors["text_bg"])], foreground=[("readonly", colors["text_fg"])])

    def import_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Markdown Files", "*.md"), ("Text Files", "*.txt")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert(tk.END, content)
            except Exception as e:
                messagebox.showerror(
                    "Error", f"Unable to read the file :\n{e}")

    def clear_text(self):
        self.text_area.delete("1.0", tk.END)

    def convert_text(self):
        md_content = self.text_area.get("1.0", tk.END).strip()
        if not md_content:
            messagebox.showwarning("Warning", "The text box is empty!")
            return

        chosen_theme = self.theme_selector.get()

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if output_path:
            try:
                success = convert_md_to_pdf(
                    md_content, output_path, chosen_theme)
                if success:
                    messagebox.showinfo(
                        "Success", "Your PDF file has been successfully generated!")
                else:
                    messagebox.showerror(
                        "Error", "An error occurred while rendering the PDF.")
            except Exception as e:
                messagebox.showerror(
                    "Error", f"An exception has occurred :\n{e}")


if __name__ == "__main__":
    root = tk.Tk()

    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = Md2Pdf(root)
    root.mainloop()
