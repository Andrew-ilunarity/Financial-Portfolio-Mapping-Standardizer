import os
import re
import json
import math
import tkinter as tk
from tkinter import ttk, filedialog
import customtkinter as ctk
import duckdb

ctk.set_appearance_mode("Dark")

DEFAULT_SCRIPT_DISPLAY_NAMES = {
    "creditor_1.sql": "Source 1",
    "creditor_2.sql": "Source 2",
    "creditor_3.sql": "Source 3",
    "creditor_4.sql": "Source 4",
    "creditor_5.sql": "Source 5",
    "unknown.sql": "Fallback",
}


def sql_quote(value: str) -> str:
    """Мінімальне екранування рядкового літералу для DuckDB SQL."""
    return "'" + str(value).replace("'", "''") + "'"


def load_display_names(base_dir: str) -> dict:
    """Підтягує кастомні назви шаблонів із config/templates.json (якщо є)."""
    names = dict(DEFAULT_SCRIPT_DISPLAY_NAMES)
    cfg_path = os.path.join(base_dir, "config", "templates.json")
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            display = data.get("display_names", {})
            if isinstance(display, dict):
                for k, v in display.items():
                    names[str(k).lower().strip()] = str(v)
        except Exception:
            pass
    return names


def get_brand_name(script_filename: str, display_names: dict) -> str:
    if not script_filename:
        return "Не визначено"
    key = script_filename.lower().strip()
    return display_names.get(key, script_filename)


class DynamicToolTip:
    def __init__(self, widget, get_text_func):
        self.widget = widget
        self.get_text_func = get_text_func
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        text = self.get_text_func()
        if self.tip_window or not text:
            return
        try:
            x = self.widget.winfo_rootx() + 25
            y = self.widget.winfo_rooty() + 20
            self.tip_window = tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            label = tk.Label(
                tw, text=text, justify=tk.LEFT,
                background="#333338", foreground="#ff6b6b",
                relief=tk.SOLID, borderwidth=1,
                font=("Segoe UI", 9, "normal"), wraplength=450
            )
            label.pack(ipadx=8, ipady=6)
        except Exception:
            pass

    def hide_tip(self, event=None):
        if self.tip_window:
            try:
                self.tip_window.destroy()
            except Exception:
                pass
            self.tip_window = None


class PortfolioApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Аналіз портфелів (архівний прототип)")
        self.geometry("850x600")
        self.minsize(800, 550)

        self.COLOR_BG = "#2c2c30"
        self.COLOR_PANEL = "#333338"
        self.COLOR_BTN_MAIN = "#71757a"
        self.COLOR_BTN_HOVER = "#85898f"
        self.COLOR_TEXT = "#e8e8e8"
        self.COLOR_ROW_ALT = "#262629"
        self.COLOR_DRAG_ACTIVE = "#3e4247"

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.display_names = load_display_names(self.base_dir)

        self.configure(fg_color=self.COLOR_BG)

        self.files_data = []
        self.combined_query = ""
        self.save_path = ""
        self.current_step = 1
        self.row_widgets = []
        self.active_row = None

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        self.stage_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.stage_frame.pack(fill="both", expand=True, padx=20, pady=(20, 10))

        self._build_bottom_bar()

        self.step_frames = {}
        self._build_step_1()
        self._build_step_2()
        self._build_step_3()

        self.step_frames[1].place(relx=0, rely=0, relwidth=1, relheight=1)

    def go_next(self):
        if self.current_step == 1:
            self.transition_to_step(2, direction="up")
        elif self.current_step == 2:
            self.transition_to_step(3, direction="up")
        elif self.current_step == 3:
            self.execute_export()

    def go_back(self):
        if self.current_step == 2:
            self.transition_to_step(1, direction="down")
        elif self.current_step == 3:
            self.transition_to_step(2, direction="down")

    def transition_to_step(self, target_step, direction="up"):
        if getattr(self, "_is_sliding", False):
            return
        self._is_sliding = True
        current_frame = self.step_frames[self.current_step]
        target_frame = self.step_frames[target_step]

        if target_step == 2:
            try:
                self.load_step_2_data()
            except Exception as e:
                self._is_sliding = False
                tk.messagebox.showerror("Помилка SQL/даних", str(e))
                return

        start_y_target = 1.0 if direction == "up" else -1.0
        end_y_current = -1.0 if direction == "up" else 1.0
        target_frame.place(relx=0, rely=start_y_target, relwidth=1, relheight=1)
        target_frame.lift()

        steps = 25
        step_idx = 0

        def animate_frame():
            nonlocal step_idx
            if step_idx <= steps:
                progress = step_idx / steps
                eased = math.sin((progress * math.pi) / 2)
                current_frame.place_configure(rely=end_y_current * eased)
                target_frame.place_configure(rely=start_y_target * (1 - eased))
                step_idx += 1
                self.after(6, animate_frame)
            else:
                current_frame.place_forget()
                self.current_step = target_step
                self.update_navigation_buttons()
                self._is_sliding = False

        animate_frame()

    def update_navigation_buttons(self):
        if self.current_step == 1:
            self.btn_back.configure(state="disabled")
            self.btn_next.configure(text="Далі")
            self.validate_step_1()
        elif self.current_step == 2:
            self.btn_back.configure(state="normal")
            self.btn_next.configure(state="normal", text="Далі")
        elif self.current_step == 3:
            self.btn_back.configure(state="normal")
            self.btn_next.configure(text="Зберегти")
            if not self.save_path:
                self.btn_next.configure(state="disabled")

    def _build_bottom_bar(self):
        self.nav_bar = ctk.CTkFrame(self.main_container, height=60, fg_color=self.COLOR_PANEL, corner_radius=14)
        self.nav_bar.pack(fill="x", padx=20, pady=(0, 20), side="bottom")

        self.btn_exit = ctk.CTkButton(
            self.nav_bar, text="Вийти", width=100, height=36, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, font=ctk.CTkFont(size=13, weight="bold"),
            command=self.destroy
        )
        self.btn_exit.pack(side="left", padx=15, pady=12)

        self.btn_next = ctk.CTkButton(
            self.nav_bar, text="Далі", width=100, height=36, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, text_color_disabled="#777777",
            font=ctk.CTkFont(size=13, weight="bold"), command=self.go_next, state="disabled"
        )
        self.btn_next.pack(side="right", padx=15, pady=12)

        self.btn_back = ctk.CTkButton(
            self.nav_bar, text="Назад", width=100, height=36, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, text_color_disabled="#777777",
            font=ctk.CTkFont(size=13, weight="bold"), command=self.go_back, state="disabled"
        )
        self.btn_back.pack(side="right", padx=5, pady=12)

    def _build_step_1(self):
        frame = ctk.CTkFrame(self.stage_frame, fg_color="transparent")
        self.step_frames[1] = frame

        ctk.CTkLabel(
            frame, text="Оберіть файли CSV",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=self.COLOR_TEXT
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkButton(
            frame, text="Оберіть файл  ⌵", height=38, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, font=ctk.CTkFont(size=13, weight="bold"),
            command=self.select_files
        ).pack(anchor="w", pady=(0, 15))

        self.file_scroll = ctk.CTkScrollableFrame(
            frame, fg_color=self.COLOR_PANEL, corner_radius=12,
            scrollbar_button_color=self.COLOR_BTN_MAIN,
            scrollbar_button_hover_color=self.COLOR_BTN_HOVER
        )
        self.file_scroll.pack(fill="both", expand=True)

    def select_files(self):
        paths = filedialog.askopenfilenames(
            title="Оберіть початкові CSV файли",
            filetypes=[("CSV Files", "*.csv *.txt"), ("All Files", "*.*")]
        )
        if not paths:
            return

        for p in paths:
            clean_p = p.replace("\\", "/")
            if not any(f["path"] == clean_p for f in self.files_data):
                script_name, err = self.detect_script_for_file(clean_p)
                self.files_data.append({
                    "path": clean_p,
                    "name": os.path.basename(clean_p),
                    "script": script_name,
                    "error": err,
                })

        self.render_file_list()
        self.validate_step_1()

    def detect_script_for_file(self, csv_path: str):
        """Нейтральний підбір SQL-шаблону за збігом заголовків CSV (без доменних евристик)."""
        scripts_dir = os.path.join(self.base_dir, "scripts")
        if not os.path.exists(scripts_dir):
            return None, f"Папку зі скриптами не знайдено: {scripts_dir}"

        sql_files = sorted(f for f in os.listdir(scripts_dir) if f.endswith(".sql"))
        if not sql_files:
            return None, "У папці 'scripts' відсутні .sql файли."

        try:
            con = duckdb.connect()
            read_cmd = (
                f"SELECT * FROM read_csv_auto([{sql_quote(csv_path)}], "
                f"decimal_separator=',', header=true) LIMIT 0"
            )
            raw_headers = con.execute(read_cmd).df().columns.tolist()
            con.close()
        except Exception as e:
            return None, f"Помилка зчитання CSV: {e}"

        if not raw_headers:
            return None, "Файл порожній або не містить заголовків."

        csv_headers = {str(h).strip().strip('"').strip("'").lower() for h in raw_headers if h}

        best_script = None
        max_matches = 0
        best_coverage = -1.0

        for sql_file in sql_files:
            sql_path = os.path.join(scripts_dir, sql_file)
            with open(sql_path, "r", encoding="utf-8") as f:
                content_clean = re.sub(r"--.*$", "", f.read().lower(), flags=re.MULTILINE)

            matched = {
                h for h in csv_headers
                if len(h) >= 2 and re.search(r"\b" + re.escape(h) + r"\b", content_clean)
            }
            count = len(matched)
            coverage = count / len(csv_headers) if csv_headers else 0.0

            if count > max_matches or (count == max_matches and coverage > best_coverage):
                max_matches = count
                best_coverage = coverage
                best_script = sql_file

        if best_script and max_matches >= 3:
            return best_script, None

        return None, "Не розпізнано: недостатньо збігів заголовків із жодним SQL-шаблоном."

    def render_file_list(self):
        for widget in self.file_scroll.winfo_children():
            widget.destroy()
        self.row_widgets = []

        for idx, item in enumerate(self.files_data):
            row = ctk.CTkFrame(self.file_scroll, fg_color="#252528", height=40, corner_radius=8)
            row.pack(fill="x", padx=5, pady=4)
            row.pack_propagate(False)

            drag_handle = ctk.CTkLabel(row, text=" ☰ ", text_color="#71757a", font=ctk.CTkFont(size=14), cursor="fleur")
            drag_handle.pack(side="left", padx=(8, 2))

            if item["error"]:
                status_icon = ctk.CTkLabel(
                    row, text=" ǃ ", text_color="#ffffff", fg_color="#e74c3c",
                    corner_radius=10, width=20, height=20, font=ctk.CTkFont(weight="bold")
                )
                status_icon.pack(side="left", padx=5)
                DynamicToolTip(status_icon, lambda i=item: i["error"])
            else:
                status_icon = ctk.CTkLabel(
                    row, text=" ✓ ", text_color="#ffffff", fg_color="#2ecc71",
                    corner_radius=10, width=20, height=20, font=ctk.CTkFont(weight="bold")
                )
                status_icon.pack(side="left", padx=5)

            label = get_brand_name(item["script"], self.display_names) if item["script"] else "НЕ РОЗПІЗНАНО"
            lbl_name = ctk.CTkLabel(row, text=f"{item['name']}   →   [{label}]", font=ctk.CTkFont(size=13), text_color=self.COLOR_TEXT)
            lbl_name.pack(side="left", padx=5)

            btn_del = ctk.CTkButton(
                row, text="Видалити", width=70, height=24,
                fg_color="transparent", hover_color="#c0392b", text_color="#e74c3c",
                command=lambda i=idx: self.remove_file(i)
            )
            btn_del.pack(side="right", padx=10)

            for w in (row, drag_handle, lbl_name):
                w.bind("<ButtonPress-1>", lambda event, r=row: self.on_drag_start(event, r))
                w.bind("<B1-Motion>", self.on_drag_motion)
                w.bind("<ButtonRelease-1>", self.on_drag_stop)

            self.row_widgets.append(row)

    def on_drag_start(self, event, row_widget):
        self.active_row = row_widget
        self.active_row.configure(fg_color=self.COLOR_DRAG_ACTIVE)

    def on_drag_motion(self, event):
        if not self.active_row:
            return
        cy = event.y_root - self.file_scroll.winfo_rooty()
        current_idx = self.row_widgets.index(self.active_row)
        for target_idx, child in enumerate(self.row_widgets):
            if child == self.active_row:
                continue
            if child.winfo_y() <= cy <= (child.winfo_y() + child.winfo_height()):
                if current_idx != target_idx:
                    self.files_data[current_idx], self.files_data[target_idx] = self.files_data[target_idx], self.files_data[current_idx]
                    self.row_widgets[current_idx], self.row_widgets[target_idx] = self.row_widgets[target_idx], self.row_widgets[current_idx]
                    self.active_row.pack_configure(before=child if target_idx < current_idx else None,
                                                   after=child if target_idx > current_idx else None)
                    break

    def on_drag_stop(self, event):
        if self.active_row:
            self.active_row.configure(fg_color="#252528")
            self.active_row = None
        self.render_file_list()

    def remove_file(self, index):
        self.files_data.pop(index)
        self.render_file_list()
        self.validate_step_1()

    def validate_step_1(self):
        if not self.files_data or any(f["error"] is not None for f in self.files_data):
            self.btn_next.configure(state="disabled")
        else:
            self.btn_next.configure(state="normal")

    def _build_step_2(self):
        frame = ctk.CTkFrame(self.stage_frame, fg_color="transparent")
        self.step_frames[2] = frame

        ctk.CTkLabel(
            frame, text="Перегляньте результати",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=self.COLOR_TEXT
        ).pack(anchor="w", pady=(0, 10))

        self.btn_toggle_table = ctk.CTkButton(
            frame, text="👁️ Сховати попередній перегляд",
            height=36, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, font=ctk.CTkFont(size=13, weight="bold"),
            command=self.toggle_table_anim
        )
        self.btn_toggle_table.pack(fill="x", pady=(0, 10))

        self.table_container = ctk.CTkFrame(frame, fg_color=self.COLOR_PANEL, corner_radius=14)
        self.table_container.pack(fill="both", expand=True)

        self.table_is_open = True
        self.tab_view = ctk.CTkTabview(
            self.table_container, fg_color=self.COLOR_PANEL,
            segmented_button_fg_color="#232326",
            segmented_button_selected_color=self.COLOR_BTN_MAIN,
            segmented_button_selected_hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT
        )
        self.tab_view.pack(fill="both", expand=True, padx=10, pady=10)

    def _apply_treeview_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=self.COLOR_BG, foreground=self.COLOR_TEXT,
                        fieldbackground=self.COLOR_BG, borderwidth=0, rowheight=28, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#232326", foreground=self.COLOR_TEXT,
                        relief="flat", font=("Segoe UI", 9, "bold"))
        style.map("Treeview.Heading", background=[("active", "#3a3a3f")])
        style.map("Treeview", background=[("selected", self.COLOR_BTN_MAIN)], foreground=[("selected", "#ffffff")])

    def load_step_2_data(self):
        queries = []
        for tab_name in list(self.tab_view._tab_dict.keys()):
            self.tab_view.delete(tab_name)
        self._apply_treeview_style()

        grouped_files = {}
        for item in self.files_data:
            grouped_files.setdefault(item["script"], []).append(item["path"])

        con = duckdb.connect()
        try:
            for script_name, paths_list in grouped_files.items():
                script_path = os.path.join(self.base_dir, "scripts", script_name)
                if not os.path.exists(script_path):
                    raise FileNotFoundError(f"SQL скрипт не знайдено: {script_path}")

                with open(script_path, "r", encoding="utf-8") as f:
                    raw_sql = f.read().strip()

                formatted_paths = "[" + ", ".join(sql_quote(p) for p in paths_list) + "]"
                script_sql = re.sub(r"['\"\[]*\{insert_file\}['\"\]]*", formatted_paths, raw_sql)
                script_sql = re.sub(r"['\"\[]*\{input_file\}['\"\]]*", formatted_paths, script_sql)
                script_sql = re.sub(r";\s*$", "", script_sql.strip())

                queries.append(f"({script_sql})")
                df_preview = con.execute(f"SELECT * FROM ({script_sql}) LIMIT 30").df()

                label = get_brand_name(script_name, self.display_names)
                lot_col = next((c for c in df_preview.columns if c.strip().lower() == "лот"), None)
                if lot_col:
                    total_lots = con.execute(
                        f'SELECT COUNT(DISTINCT "{lot_col}") FROM ({script_sql}) WHERE "{lot_col}" IS NOT NULL'
                    ).fetchone()[0]
                    base_title = f"{label} (Лотів: {total_lots})" if total_lots else label
                else:
                    base_title = label

                tab_title = base_title
                counter = 1
                while tab_title in self.tab_view._tab_dict:
                    counter += 1
                    tab_title = f"{base_title} [{counter}]"

                tab = self.tab_view.add(tab_title)
                grid_frame = ctk.CTkFrame(tab, fg_color="transparent")
                grid_frame.pack(fill="both", expand=True, padx=5, pady=5)

                tree = ttk.Treeview(grid_frame, show="headings", selectmode="browse")
                sb_y = ctk.CTkScrollbar(grid_frame, orientation="vertical", command=tree.yview,
                                        button_color=self.COLOR_BTN_MAIN, button_hover_color=self.COLOR_BTN_HOVER)
                sb_x = ctk.CTkScrollbar(grid_frame, orientation="horizontal", command=tree.xview,
                                        button_color=self.COLOR_BTN_MAIN, button_hover_color=self.COLOR_BTN_HOVER)
                tree.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
                sb_y.pack(side="right", fill="y")
                sb_x.pack(side="bottom", fill="x")
                tree.pack(fill="both", expand=True)

                tree["columns"] = list(df_preview.columns)
                for col in df_preview.columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=150, minwidth=100, stretch=False, anchor="center")

                tree.tag_configure("evenrow", background=self.COLOR_BG)
                tree.tag_configure("oddrow", background=self.COLOR_ROW_ALT)
                for i, row in df_preview.iterrows():
                    tree.insert("", "end", values=list(row), tags=("oddrow" if i % 2 == 0 else "evenrow",))
        finally:
            con.close()

        self.combined_query = "\nUNION ALL\n".join(queries)

    def toggle_table_anim(self):
        if getattr(self, "_is_animating_table", False):
            return
        self._is_animating_table = True
        steps = 25
        step_idx = 0
        opening = not self.table_is_open
        if opening:
            self.table_container.place(relx=0, rely=0, relwidth=1, relheight=0)

        def animate_frame():
            nonlocal step_idx
            if step_idx <= steps:
                eased = math.sin((step_idx / steps * math.pi) / 2)
                self.table_container.place_configure(relheight=eased if opening else (1.0 - eased))
                step_idx += 1
                self.after(6, animate_frame)
            else:
                if opening:
                    self.table_container.pack(fill="both", expand=True)
                    self.table_is_open = True
                    self.btn_toggle_table.configure(text="👁️ Сховати попередній перегляд")
                else:
                    self.table_container.place_forget()
                    self.table_is_open = False
                    self.btn_toggle_table.configure(text="👁️ Показати попередній перегляд")
                self._is_animating_table = False

        animate_frame()

    def _build_step_3(self):
        frame = ctk.CTkFrame(self.stage_frame, fg_color="transparent")
        self.step_frames[3] = frame

        ctk.CTkLabel(
            frame, text="Збереження результатів",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=self.COLOR_TEXT
        ).pack(anchor="w", pady=(0, 15))

        ctk.CTkLabel(frame, text="Формат файлу:", font=ctk.CTkFont(size=13, weight="bold"), text_color=self.COLOR_TEXT).pack(anchor="w", pady=(0, 5))

        self.export_format = ctk.StringVar(value="Parquet (.parquet)")
        ctk.CTkOptionMenu(
            frame, values=["Parquet (.parquet)", "CSV (.csv)"], variable=self.export_format,
            fg_color=self.COLOR_BTN_MAIN, button_color=self.COLOR_BTN_MAIN,
            button_hover_color=self.COLOR_BTN_HOVER, dropdown_fg_color=self.COLOR_PANEL,
            text_color=self.COLOR_TEXT, font=ctk.CTkFont(size=13), command=self.on_format_change
        ).pack(anchor="w", pady=(0, 15))

        ctk.CTkButton(
            frame, text="Оберіть шлях збереження  ⌵", height=38, corner_radius=10,
            fg_color=self.COLOR_BTN_MAIN, hover_color=self.COLOR_BTN_HOVER,
            text_color=self.COLOR_TEXT, font=ctk.CTkFont(size=13, weight="bold"),
            command=self.select_save_location
        ).pack(anchor="w", pady=(0, 10))

        self.lbl_save_path = ctk.CTkLabel(frame, text="Шлях не обрано", text_color="gray", font=ctk.CTkFont(size=12))
        self.lbl_save_path.pack(anchor="w", pady=(0, 20))

        self.lbl_status = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_status.pack(anchor="w", pady=10)

    def on_format_change(self, choice):
        self.save_path = ""
        self.lbl_save_path.configure(text="Шлях не обрано", text_color="gray")
        self.btn_next.configure(state="disabled")

    def select_save_location(self):
        fmt = self.export_format.get()
        ext, types = (".parquet", [("Parquet Files", "*.parquet")]) if "Parquet" in fmt else (".csv", [("CSV Files", "*.csv")])
        path = filedialog.asksaveasfilename(title="Зберегти об'єднаний результат", defaultextension=ext, filetypes=types)
        if path:
            self.save_path = path.replace("\\", "/")
            self.lbl_save_path.configure(text=f"📍 {self.save_path}", text_color="#2ecc71")
            self.btn_next.configure(state="normal", text="Зберегти")

    def execute_export(self):
        try:
            fmt = self.export_format.get()
            self.lbl_status.configure(text=f"⏳ Збереження даних у {fmt.split()[0]}...", text_color="#f39c12")
            self.update()

            con = duckdb.connect()
            try:
                if "Parquet" in fmt:
                    con.execute(f"COPY ({self.combined_query}) TO {sql_quote(self.save_path)} (FORMAT PARQUET);")
                else:
                    con.execute(f"COPY ({self.combined_query}) TO {sql_quote(self.save_path)} (HEADER, DELIMITER ',');")
            finally:
                con.close()

            self.lbl_status.configure(text="🎉 Файл успішно збережено!", text_color="#2ecc71")
        except Exception as e:
            self.lbl_status.configure(text=f"❌ Помилка збереження: {e}", text_color="#e74c3c")


if __name__ == "__main__":
    app = PortfolioApp()
    app.mainloop()