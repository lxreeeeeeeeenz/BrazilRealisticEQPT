"""
Ajusta DCDU e ROW/ROPS no livery.tlscfg para ficar igual ao avião real,
usando a lista em EQUIPAMENTOS_REAIS_BRASIL.txt. Para o ToLiss A320 no X-Plane 12.

O mod ROWROPS só funciona no ToLiss A320 v1.2.1 build 1659, em cópias originais.
Este programa não verifica se a sua cópia é original.
"""

import hashlib
import os
import re
import shutil
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

VERSION = "1.0.0"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "EQUIPAMENTOS_REAIS_BRASIL.txt")

ROWROPS_ORIG_SHA = "132C2C36231D3836"
ROWROPS_PATCHED_SHAS = [
    "F73D53E6923223A5",
    "7A7E615BAEFBC9FF",
    "4FE869150AA2265B",
    "2D6B608CA4498DF3",
]


def parse_equipment_db(path):
    db = {}
    section_headers = {
        "LATAM A319": "A319",
        "A320-200": "A320-200",
        "A320 NEO": "A320 NEO",
        "A321-200": "A321-200",
        "A321 NEO": "A321 NEO",
    }
    current_type = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line in section_headers:
                current_type = section_headers[line]
                continue
            if current_type is None:
                continue
            m = re.match(r"(P[PRST])-?([A-Z]{3})\b", line, re.I)
            if not m:
                continue
            reg = f"{m.group(1).upper()}-{m.group(2).upper()}"
            rest = line[m.end():].upper()
            feat = {
                "type": current_type,
                "standby": "ANALOGIC" if "ANALOGIC" in rest else "ISIS",
                "ddrmi": "DDRMI" in rest and "NO DDRMI" not in rest,
                "dcdu": "DCDU" in rest and "NO DCDU" not in rest,
                "rowrops": "ROW/ROPS" in rest and "NO ROW/ROPS" not in rest,
                "draims": False,
            }
            if "NO DRAMS" not in rest and "NO DRAIMS" not in rest:
                if "DRAMS" in rest or "DRAIMS" in rest:
                    feat["draims"] = True
            db[reg] = feat
    return db


def parse_tlscfg(path):
    settings = {}
    order = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if "=" in line:
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                settings[k] = v
                order.append(k)
    return settings, order


def write_tlscfg(path, settings, order):
    written = set()
    lines = []
    for k in order:
        if k in settings:
            lines.append(f"{k} = {settings[k]}")
            written.add(k)
    for k in settings:
        if k not in written:
            lines.append(f"{k} = {settings[k]}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


REG_RE = re.compile(r"(P[PRST])-?([A-Z]{3})", re.I)


def extract_registration(folder_name):
    m = REG_RE.search(folder_name)
    if m:
        return f"{m.group(1).upper()}-{m.group(2).upper()}"
    return None


def sha_prefix(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:n].upper()


def detect_rowrops(acf):
    info = {
        "mod_folder": False,
        "plugin_patched": False,
        "plugin_original": False,
        "plugin_unknown": False,
        "lua_installed": False,
        "backup_count": 0,
    }
    mod = os.path.join(acf, "_mod_ROWROPS")
    info["mod_folder"] = os.path.isdir(mod)
    xpl = os.path.join(
        acf, "plugins", "AirbusFBW_A320_XP11", "win_x64", "AirbusFBW_A320_XP11.xpl"
    )
    if os.path.isfile(xpl):
        s = sha_prefix(xpl)
        if s == ROWROPS_ORIG_SHA:
            info["plugin_original"] = True
        elif s in ROWROPS_PATCHED_SHAS:
            info["plugin_patched"] = True
        else:
            info["plugin_unknown"] = True
    info["lua_installed"] = os.path.isdir(
        os.path.join(acf, "plugins", "xlua", "scripts", "ROWROPS")
    )
    bk = os.path.join(mod, "livery_backups")
    if os.path.isdir(bk):
        info["backup_count"] = len(
            [d for d in os.listdir(bk) if os.path.isdir(os.path.join(bk, d))]
        )
    return info


def detect_draims(acf):
    info = {"plugin": False, "enabled": False, "prefs_file": False}
    info["plugin"] = os.path.isfile(
        os.path.join(acf, "plugins", "draims", "win_x64", "draims.xpl")
    )
    prefs = os.path.join(acf, "draims_prefs.txt")
    if os.path.isfile(prefs):
        info["prefs_file"] = True
        with open(prefs) as fh:
            info["enabled"] = "draims 1" in fh.read()
    if not info["plugin"]:
        log = os.path.join(acf, "draims_log.txt")
        if os.path.isfile(log):
            info["plugin"] = True
    return info


def find_aircraft():
    roots = []
    cfg = os.path.join(os.environ.get("LOCALAPPDATA", ""), "x-plane_install_12.txt")
    if os.path.isfile(cfg):
        for line in open(cfg):
            p = line.strip()
            if p and os.path.isdir(p):
                roots.append(p)
    for base in [
        r"C:\X-Plane 12", r"D:\X-Plane 12", r"E:\X-Plane 12",
        r"C:\Program Files (x86)\Steam\steamapps\common\X-Plane 12",
        r"D:\SteamLibrary\steamapps\common\X-Plane 12",
    ]:
        if os.path.isdir(base) and base not in roots:
            roots.append(base)
    found = []
    for r in roots:
        ac = os.path.join(r, "Aircraft")
        if not os.path.isdir(ac):
            continue
        for name in os.listdir(ac):
            full = os.path.join(ac, name)
            if os.path.isdir(full) and name.lower().startswith("tolissa"):
                if any(
                    f.endswith(".acf")
                    for f in os.listdir(full)
                    if os.path.isfile(os.path.join(full, f))
                ):
                    found.append(full)
    return list(dict.fromkeys(found))


def scan_liveries(acf, db):
    liveries_dir = os.path.join(acf, "liveries")
    if not os.path.isdir(liveries_dir):
        return []
    results = []
    for name in sorted(os.listdir(liveries_dir)):
        livery_path = os.path.join(liveries_dir, name)
        if not os.path.isdir(livery_path):
            continue
        reg = extract_registration(name)
        if not reg:
            continue
        tlscfg_path = os.path.join(livery_path, "livery.tlscfg")
        if not os.path.isfile(tlscfg_path):
            alt = os.path.join(livery_path, "objects", "livery.tlscfg")
            if os.path.isfile(alt):
                tlscfg_path = alt
            else:
                results.append({
                    "folder": name, "reg": reg, "tlscfg": None, "current": {},
                    "target": db.get(reg), "in_db": reg in db, "changes": {},
                    "status": "no_tlscfg",
                })
                continue
        current, order = parse_tlscfg(tlscfg_path)
        target_feat = db.get(reg)
        in_db = target_feat is not None
        changes = {}
        if in_db:
            want_dcdu = "YES" if target_feat["dcdu"] else "NO"
            if current.get("has_DCDUs") != want_dcdu:
                changes["has_DCDUs"] = want_dcdu
            is_neo = target_feat["type"] in ("A320 NEO", "A321 NEO")
            if is_neo or target_feat["rowrops"]:
                want_rops = "YES" if target_feat["rowrops"] else "NO"
                if current.get("has_RwyOverrunProt") != want_rops:
                    changes["has_RwyOverrunProt"] = want_rops
        status = "ok" if not changes else "needs_patch"
        if not in_db:
            status = "not_in_db"
        results.append({
            "folder": name, "reg": reg, "tlscfg": tlscfg_path, "current": current,
            "order": order, "target": target_feat, "in_db": in_db,
            "changes": changes, "status": status,
        })
    return results


def patch_livery(entry, backup_dir):
    if not entry["changes"] or not entry["tlscfg"]:
        return []
    bk = os.path.join(backup_dir, entry["folder"])
    os.makedirs(bk, exist_ok=True)
    shutil.copy2(entry["tlscfg"], os.path.join(bk, "livery.tlscfg"))
    settings = dict(entry["current"])
    settings.update(entry["changes"])
    write_tlscfg(entry["tlscfg"], settings, entry.get("order", []))
    descs = []
    for k, v in entry["changes"].items():
        old = entry["current"].get(k, "(absent)")
        descs.append(f"{k}: {old} -> {v}")
    return descs


FONT = "Segoe UI"
BG = "#0f1328"
PANEL = "#171c38"
LINE = "#2a3158"
TEXT = "#eef0fa"
MUTED = "#939bc4"
ACCENT = "#ff623c"
ACCENT_HOVER = "#ff7c5c"
GREEN = "#7dd3a0"
YELLOW = "#f5c971"
RED = "#ff8a93"

STATUS = {
    "needs_patch": ("A alterar", "change", 0),
    "no_tlscfg": ("Sem livery.tlscfg", "error", 1),
    "ok": ("OK", "ok", 2),
    "not_in_db": ("Fora da lista", "unknown", 3),
}


def yes_no(value):
    return {"YES": "Sim", "NO": "Não"}.get(value, value or "-")


def row_values(entry):
    feat = entry.get("target")
    current = entry["current"]
    changes = entry["changes"]
    cells = []
    for key in ("has_DCDUs", "has_RwyOverrunProt"):
        now = yes_no(current.get(key))
        cells.append(f"{now} → {yes_no(changes[key])}" if key in changes else now)
    standby = "?"
    if feat:
        standby = "Analógico" if feat["standby"] == "ANALOGIC" else feat["standby"]
    return (entry["reg"], feat["type"] if feat else "?", entry["folder"],
            cells[0], cells[1], standby, STATUS[entry["status"]][0])


def describe(entry):
    names = {"has_DCDUs": "DCDU", "has_RwyOverrunProt": "ROW/ROPS"}
    if entry["status"] == "needs_patch":
        text = " e ".join(f"{'ligar' if value == 'YES' else 'desligar'} {names[key]}"
                          for key, value in entry["changes"].items())
        return text[0].upper() + text[1:]
    if entry["status"] == "ok":
        return ",  ".join(f"{name}: {yes_no(entry['current'][key]).lower()}"
                          for key, name in names.items() if key in entry["current"])
    if entry["status"] == "no_tlscfg":
        return "Falta o arquivo livery.tlscfg"
    return "Matrícula não está na lista"


GROUPS = (
    ("change", "Para alterar", ("needs_patch",), YELLOW),
    ("ok", "Já estão certas", ("ok",), GREEN),
    ("skip", "Não dá para alterar", ("no_tlscfg", "not_in_db"), MUTED),
)


def mod_status(acf):
    rops = detect_rowrops(acf)
    if rops["plugin_patched"]:
        text, color = "Mod ROW/ROPS: instalado", MUTED
    elif rops["plugin_original"]:
        text, color = "Mod ROW/ROPS: não instalado, então o ROW/ROPS fica inativo", YELLOW
    elif rops["plugin_unknown"]:
        text, color = ("Mod ROW/ROPS: plugin incompatível "
                       "(requer a v1.2.1 build 1659 original)"), RED
    else:
        text, color = "Mod ROW/ROPS: plugin do A320 não encontrado", MUTED
    draims = detect_draims(acf)
    if draims["enabled"]:
        state = "ligado"
    elif draims["plugin"] or draims["prefs_file"]:
        state = "desligado"
    else:
        state = "não instalado"
    return f"{text}.  DRAIMS: {state}.", color


class App:
    def __init__(self):
        self._enable_dpi_awareness()
        self.root = tk.Tk()
        self.scale = max(1.0, self.root.winfo_fpixels("1i") / 96)
        self.root.title("BrazilRealisticEQPT")
        self.root.configure(bg=BG)
        self.root.geometry(f"{self.px(940)}x{self.px(620)}")
        self.root.minsize(self.px(860), self.px(460))

        self.results = []
        self.acf = tk.StringVar()

        self._styles()
        self._layout()
        self._dark_title_bar()

        found = find_aircraft()
        self.picker.configure(values=found)
        if found:
            self.acf.set(found[0])
        self.root.after(50, self.scan)

    def px(self, value):
        return int(value * self.scale)

    def _enable_dpi_awareness(self):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    def _dark_title_bar(self):
        try:
            import ctypes
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int))
        except Exception:
            pass

    def _styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        flat = {"bordercolor": LINE, "lightcolor": PANEL, "darkcolor": PANEL}

        s.configure("TButton", background=PANEL, foreground=TEXT, font=(FONT, 10),
                    padding=(self.px(14), self.px(6)), focuscolor=TEXT, **flat)
        s.map("TButton", background=[("active", LINE)],
              foreground=[("disabled", MUTED)])

        s.configure("Primary.TButton", background=ACCENT, foreground="#160a06",
                    font=(FONT, 10, "bold"), padding=(self.px(22), self.px(8)),
                    bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT)
        s.map("Primary.TButton",
              background=[("disabled", PANEL), ("active", ACCENT_HOVER)],
              foreground=[("disabled", MUTED)],
              bordercolor=[("disabled", LINE)],
              lightcolor=[("disabled", PANEL), ("active", ACCENT_HOVER)],
              darkcolor=[("disabled", PANEL), ("active", ACCENT_HOVER)])

        s.configure("TCombobox", fieldbackground=PANEL, background=PANEL,
                    foreground=TEXT, arrowcolor=TEXT, padding=self.px(6), **flat)
        s.map("TCombobox", fieldbackground=[("readonly", PANEL)],
              foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", PANEL)],
              selectforeground=[("readonly", TEXT)])
        for option, value in (("background", PANEL), ("foreground", TEXT),
                              ("selectBackground", LINE), ("selectForeground", TEXT),
                              ("font", (FONT, 10))):
            self.root.option_add(f"*TCombobox*Listbox.{option}", value)

        s.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                    foreground=TEXT, font=(FONT, 11), rowheight=self.px(36),
                    borderwidth=0, indent=self.px(18))
        s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        s.configure("Treeview.Item", indicatorsize=self.px(11),
                    indicatormargins=(self.px(8), 0, self.px(8), 0))
        s.map("Treeview", background=[("selected", LINE)],
              foreground=[("selected", TEXT)])
        s.configure("Treeview.Heading", background=PANEL, foreground=MUTED,
                    font=(FONT, 10), padding=(self.px(8), self.px(9)),
                    relief="flat", **flat)
        s.map("Treeview.Heading", background=[("active", PANEL)])

        s.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {
            "sticky": "ns", "children": [("Vertical.Scrollbar.thumb",
                                          {"expand": "1", "sticky": "nswe"})]})])
        s.configure("Vertical.TScrollbar", background=LINE, troughcolor=PANEL,
                    bordercolor=PANEL, lightcolor=LINE, darkcolor=LINE,
                    gripcount=0, width=self.px(8))
        s.map("Vertical.TScrollbar", background=[("disabled", PANEL)],
              lightcolor=[("disabled", PANEL)], darkcolor=[("disabled", PANEL)])

    def _label(self, parent, text="", size=10, color=MUTED, weight="normal"):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=(FONT, size, weight), anchor="w", justify="left")

    def _layout(self):
        page = tk.Frame(self.root, bg=BG)
        page.pack(fill="both", expand=True, padx=self.px(22), pady=self.px(18))

        header = tk.Frame(page, bg=BG)
        header.pack(fill="x")
        self._label(header, "BrazilRealisticEQPT", 18, TEXT, "bold").pack(side="left")
        self._label(header, f"v{VERSION}", 9).pack(side="right", anchor="n")
        self._label(page, "Deixa as pinturas brasileiras com os equipamentos do avião real."
                    ).pack(fill="x")

        picker_row = tk.Frame(page, bg=BG)
        picker_row.pack(fill="x", pady=(self.px(16), self.px(12)))
        self._label(picker_row, "Aeronave").pack(side="left", padx=(0, self.px(10)))
        ttk.Button(picker_row, text="Atualizar", command=self.scan).pack(side="right")
        ttk.Button(picker_row, text="Procurar...", command=self.browse).pack(
            side="right", padx=self.px(8))
        self.picker = ttk.Combobox(picker_row, textvariable=self.acf,
                                   state="readonly", font=(FONT, 10))
        self.picker.pack(side="left", fill="x", expand=True)
        self.picker.bind("<<ComboboxSelected>>", lambda _e: self.scan())

        footer = tk.Frame(page, bg=BG)
        footer.pack(side="bottom", fill="x", pady=(self.px(10), 0))
        self.apply_button = ttk.Button(footer, text="Aplicar alterações",
                                       style="Primary.TButton", command=self.apply,
                                       state="disabled")
        self.apply_button.pack(side="right")
        self.report_button = ttk.Button(footer, text="Salvar relatório",
                                        command=self.save_report, state="disabled")
        self.report_button.pack(side="right", padx=self.px(8))
        info = tk.Frame(footer, bg=BG)
        info.pack(side="left", fill="x", expand=True)
        self.mods = self._label(info, "", 9)
        self.mods.pack(fill="x")

        self.summary = self._label(page, "", 13, TEXT, "bold")
        self.summary.pack(fill="x", pady=(0, self.px(8)))

        table = tk.Frame(page, bg=PANEL, highlightthickness=1,
                         highlightbackground=LINE)
        table.pack(fill="both", expand=True)
        columns = (("#0", "Matrícula", 210), ("model", "Modelo", 120),
                   ("details", "O que muda", 280), ("folder", "Pasta da pintura", 200))
        self.tree = ttk.Treeview(table, columns=[c[0] for c in columns[1:]],
                                 show="tree headings", selectmode="browse")
        for key, title, width in columns:
            self.tree.heading(key, text=title, anchor="w")
            self.tree.column(key, width=self.px(width), minwidth=self.px(100),
                             stretch=key in ("details", "folder"), anchor="w")
        for tag, _title, _statuses, color in GROUPS:
            self.tree.tag_configure(tag, foreground=color, font=(FONT, 11, "bold"))
        bar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.empty = self._label(table, "", 11)

    def browse(self):
        folder = filedialog.askdirectory(title="Selecione a pasta da sua aeronave ToLiss")
        if not folder:
            return
        values = list(self.picker.cget("values") or [])
        if folder not in values:
            self.picker.configure(values=values + [folder])
        self.acf.set(folder)
        self.scan()

    def scan(self):
        acf = self.acf.get()
        self.results = []
        self.mods.configure(text="")
        problem = ""
        if not acf or not os.path.isdir(acf):
            problem = "Clique em Procurar e escolha a pasta da sua aeronave ToLiss."
        else:
            try:
                self.results = scan_liveries(acf, parse_equipment_db(DB_PATH))
                text, color = mod_status(acf)
                self.mods.configure(text=text, fg=color)
                if not self.results:
                    problem = "Nenhuma pintura brasileira encontrada nesta pasta."
            except (OSError, UnicodeError) as error:
                problem = f"Não foi possível ler os arquivos:\n{error}"
        self._show(problem)

    def _show(self, problem):
        self.tree.delete(*self.tree.get_children())
        has_changes = bool(self._count("needs_patch"))
        for tag, title, statuses, _color in GROUPS:
            entries = [e for e in self.results if e["status"] in statuses]
            if not entries:
                continue
            group = self.tree.insert(
                "", "end", text=f"{title} ({len(entries)})", tags=(tag,),
                open=tag == "change" or not has_changes)
            for entry in entries:
                target = entry.get("target")
                self.tree.insert(group, "end", text=entry["reg"], values=(
                    target["type"] if target else "?", describe(entry), entry["folder"]))
        if problem:
            self.empty.configure(text=problem)
            self.empty.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.empty.place_forget()

        count = self._count("needs_patch")
        self.summary.configure(text=self._headline() if self.results else "")
        self.apply_button.configure(
            text=f"Aplicar alterações ({count})" if count else "Aplicar alterações",
            state="normal" if count else "disabled")
        self.report_button.configure(state="normal" if self.results else "disabled")

    def _count(self, status):
        return sum(1 for e in self.results if e["status"] == status)

    def _summary_text(self):
        parts = [f"{self._count('ok')} OK",
                 f"{self._count('needs_patch')} a alterar",
                 f"{self._count('not_in_db')} fora da lista"]
        if self._count("no_tlscfg"):
            parts.append(f"{self._count('no_tlscfg')} sem livery.tlscfg")
        return ", ".join(parts)

    def _headline(self):
        count = self._count("needs_patch")
        if count == 1:
            return "1 pintura precisa de alteração"
        if count:
            return f"{count} pinturas precisam de alteração"
        return "Nada para alterar"

    def apply(self):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(self.acf.get(), "_BrazilRealisticEQPT_backups", stamp)
        done, failed = 0, []
        for entry in self.results:
            if entry["status"] != "needs_patch":
                continue
            try:
                patch_livery(entry, backup_dir)
                done += 1
            except (OSError, UnicodeError) as error:
                failed.append(f"{entry['reg']}: {error}")
        self.scan()
        self.summary.configure(
            text=f"Pronto. Pinturas atualizadas: {done}")
        if done:
            self.mods.configure(
                text=f"Backup salvo em _BrazilRealisticEQPT_backups, pasta {stamp}",
                fg=MUTED)
        if failed:
            messagebox.showerror("Algumas pinturas não foram atualizadas", "\n".join(failed))

    def save_report(self):
        path = filedialog.asksaveasfilename(
            title="Salvar relatório", defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
            initialfile=f"BrazilEQPT_relatorio_{datetime.now():%Y%m%d_%H%M%S}.txt")
        if not path:
            return
        lines = [f"Relatório BrazilRealisticEQPT, {datetime.now():%d/%m/%Y %H:%M:%S}",
                 f"Aeronave: {self.acf.get()}", self._summary_text(), ""]
        for entry in self.results:
            reg, kind, folder, dcdu, rops, standby, status = row_values(entry)
            line = (f"{reg:8s} {kind:10s} {status:16s} DCDU: {dcdu}, "
                    f"ROW/ROPS: {rops}, Standby: {standby}")
            if entry.get("target") and entry["target"]["draims"]:
                line += ", DRAIMS"
            lines.append(f"{line}  [{folder}]")
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines).replace("→", "->") + "\n")
        except OSError as error:
            messagebox.showerror("Não foi possível salvar o relatório", str(error))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
