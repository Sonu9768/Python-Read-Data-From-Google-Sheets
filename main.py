import tkinter as tk
from tkinter import font as tkfont, messagebox
import threading

BG = "#0a1628"
CARD = "#0f2040"
ACCENT = "#34d399"
FG = "#f0f9ff"


class GoogleSheetsReader(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Google Sheets Reader")
        self.geometry("720x580")
        self.resizable(True, True)
        self.configure(bg=BG)
        self._build()

    def _build(self):
        tk.Label(self, text="📊  Google Sheets Reader", bg=BG, fg=FG,
                 font=tkfont.Font(family="Helvetica", size=20, weight="bold")).pack(pady=(22,6))

        card = tk.Frame(self, bg=CARD, padx=20, pady=16)
        card.pack(padx=20, pady=8, fill="x")

        lf = tkfont.Font(family="Helvetica", size=11)
        ef = tkfont.Font(family="Helvetica", size=12)

        tk.Label(card, text="Google Sheets URL (must be public/shared):", bg=CARD, fg="#94a3b8", font=lf).pack(anchor="w")
        self.url_var = tk.StringVar(value="https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit")
        tk.Entry(card, textvariable=self.url_var, font=ef, bg="#050e20", fg=FG,
                 insertbackground=FG, relief="flat", width=66).pack(fill="x", pady=(4,14), ipady=6)

        row2 = tk.Frame(card, bg=CARD)
        row2.pack(fill="x")
        for label, attr, default in [("Sheet Name:", "sheet_var", "Sheet1"),
                                      ("Credentials JSON:", "creds_var", "credentials.json")]:
            f = tk.Frame(row2, bg=CARD)
            f.pack(side="left", padx=8, expand=True, fill="x")
            tk.Label(f, text=label, bg=CARD, fg="#94a3b8", font=lf).pack(anchor="w")
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            tk.Entry(f, textvariable=var, font=ef, bg="#050e20", fg=FG,
                     insertbackground=FG, relief="flat", width=24).pack(fill="x", ipady=6, pady=(4,0))

        # Buttons
        btn_f = tk.Frame(self, bg=BG)
        btn_f.pack(pady=10)
        bf = tkfont.Font(family="Helvetica", size=13, weight="bold")
        tk.Button(btn_f, text="📥  Load Sheet", command=self._load,
                  bg=ACCENT, fg="#050e20", relief="flat", font=bf,
                  padx=24, pady=10, cursor="hand2").pack(side="left", padx=8)
        tk.Button(btn_f, text="📋  Copy Data", command=self._copy,
                  bg="#374151", fg=FG, relief="flat", font=bf,
                  padx=16, pady=10, cursor="hand2").pack(side="left", padx=8)
        tk.Button(btn_f, text="💾  Export CSV", command=self._export,
                  bg="#7c3aed", fg=FG, relief="flat", font=bf,
                  padx=16, pady=10, cursor="hand2").pack(side="left", padx=8)

        # Data table
        from tkinter import ttk
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=CARD, foreground=FG, fieldbackground=CARD,
                        rowheight=26, font=("Helvetica", 11))
        style.configure("Treeview.Heading", background="#0d1a30", foreground=ACCENT,
                        font=("Helvetica", 11, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#050e20")])

        tree_f = tk.Frame(self, bg=CARD)
        tree_f.pack(padx=20, pady=8, fill="both", expand=True)
        vsb = ttk.Scrollbar(tree_f, orient="vertical")
        hsb = ttk.Scrollbar(tree_f, orient="horizontal")
        self.tree = ttk.Treeview(tree_f, yscrollcommand=vsb.set, xscrollcommand=hsb.set, show="headings")
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

        self.status = tk.Label(self, text="Enter Google Sheets URL and click Load Sheet", bg=BG, fg="#64748b",
                               font=tkfont.Font(family="Helvetica", size=11))
        self.status.pack(pady=(0,16))

        self.data = []

    def _load(self):
        url = self.url_var.get().strip()
        sheet = self.sheet_var.get().strip()
        creds = self.creds_var.get().strip()
        self.status.config(text="Loading...", fg=ACCENT)
        threading.Thread(target=self._do_load, args=(url, sheet, creds), daemon=True).start()

    def _do_load(self, url, sheet, creds):
        try:
            import gspread
            from oauth2client.service_account import ServiceAccountCredentials
            scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
            cred_obj = ServiceAccountCredentials.from_json_keyfile_name(creds, scope)
            client = gspread.authorize(cred_obj)
            sh = client.open_by_url(url)
            ws = sh.worksheet(sheet)
            records = ws.get_all_values()
            self.data = records
            self._populate_table(records)
            self.status.config(text=f"✅ Loaded {len(records)-1} rows from '{sheet}'", fg="#22c55e")
        except ImportError:
            self.status.config(text="❌ Install: pip install gspread oauth2client", fg="#ef4444")
        except FileNotFoundError:
            self.status.config(text=f"❌ credentials.json not found. Set up Google API access.", fg="#ef4444")
        except Exception as e:
            self.status.config(text=f"❌ {e}", fg="#ef4444")

    def _populate_table(self, records):
        self.tree.delete(*self.tree.get_children())
        if not records:
            return
        headers = records[0]
        self.tree["columns"] = headers
        for col in headers:
            self.tree.heading(col, text=col, anchor="w")
            self.tree.column(col, width=120, anchor="w")
        for row in records[1:]:
            self.tree.insert("", "end", values=row)

    def _copy(self):
        if not self.data:
            return
        text = "\n".join("\t".join(row) for row in self.data)
        self.clipboard_clear()
        self.clipboard_append(text)
        self.status.config(text="✅ Copied to clipboard", fg="#22c55e")

    def _export(self):
        if not self.data:
            messagebox.showwarning("No Data", "Load a sheet first")
            return
        from tkinter import filedialog
        import csv
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV","*.csv"),("All","*.*")],
                                            initialfile="sheet_export.csv")
        if path:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerows(self.data)
            self.status.config(text=f"✅ Exported to {path}", fg="#22c55e")


if __name__ == "__main__":
    GoogleSheetsReader().mainloop()
