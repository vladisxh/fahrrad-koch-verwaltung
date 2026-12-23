"""Reusable UI components and shared Black/Gray/Orange dark-theme constants."""

from tkinter import ttk
from typing import Callable, Optional

import customtkinter as ctk


THEME_COLORS: dict[str, str] = {
    "sidebar_bg": "#0D0D0F",
    "sidebar_hover": "#1C1C21",
    "sidebar_active": "#EA580C",
    "workspace_bg": "#141417",
    "card_bg": "#1D1D21",
    "card_border": "#2E2E34",
    "input_bg": "#121215",
    "primary": "#EA580C",
    "primary_hover": "#C2410C",
    "secondary": "#2A2A30",
    "secondary_hover": "#3A3A42",
    "danger": "#991B1B",
    "danger_hover": "#7F1D1D",
    "accent_subtle": "#F97316",
    "text_primary": "#F5F5F7",
    "text_muted": "#9CA3AF",
    "placeholder": "#6B7280",
    "row_even": "#1D1D21",
    "row_odd": "#232328",
    "row_selected": "#9A3412",
    "warning_bg": "#2B190B",
    "warning_fg": "#FDBA74",
}

ORDER_STATUSES: tuple[str, ...] = (
    "Offen",
    "In Bearbeitung",
    "Abgeschlossen",
    "Storniert",
)

# Column definition format: (column_key, header_text, width_px, text_anchor)
ColumnDef = tuple[str, str, int, str]


class MetricCard(ctk.CTkFrame):
    """Dashboard card displaying one key performance metric."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        title: str,
        accent_color: str = THEME_COLORS["accent_subtle"],
    ) -> None:
        super().__init__(
            master,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=10,
        )
        accent_bar = ctk.CTkFrame(self, height=2, fg_color=accent_color, corner_radius=2)
        accent_bar.pack(fill="x", padx=16, pady=(12, 10))

        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
        )
        self.title_label.pack(fill="x", padx=16)

        self.value_label = ctk.CTkLabel(
            self,
            text="0",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        )
        self.value_label.pack(fill="x", padx=16, pady=(4, 2))

        self.subtitle_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
        )
        self.subtitle_label.pack(fill="x", padx=16, pady=(0, 14))

    def set_data(self, value: str, subtitle: str = "") -> None:
        """Update the displayed metric value and optional subtitle."""
        self.value_label.configure(text=value)
        self.subtitle_label.configure(text=subtitle)


class SearchBar(ctk.CTkFrame):
    """Reusable search input with search and reset buttons."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        placeholder: str,
        on_search: Callable[[str], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.on_search = on_search

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["input_bg"],
            border_color=THEME_COLORS["card_border"],
            text_color=THEME_COLORS["text_primary"],
            placeholder_text_color=THEME_COLORS["placeholder"],
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<KeyRelease>", lambda _event: self._trigger_search())
        self.entry.bind("<Return>", lambda _event: self._trigger_search())

        search_button = ctk.CTkButton(
            self,
            text="Suchen",
            width=90,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            text_color="#FFFFFF",
            command=self._trigger_search,
        )
        search_button.pack(side="left", padx=(0, 6))

        reset_button = ctk.CTkButton(
            self,
            text="Zurücksetzen",
            width=110,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["secondary"],
            hover_color=THEME_COLORS["secondary_hover"],
            text_color=THEME_COLORS["text_primary"],
            command=self.reset,
        )
        reset_button.pack(side="left")

    def _trigger_search(self) -> None:
        """Invoke the search callback with the current query."""
        self.on_search(self.entry.get().strip())

    def reset(self) -> None:
        """Clear the search input and show all records again."""
        self.entry.delete(0, "end")
        self.on_search("")

    def get_query(self) -> str:
        """Return the current search term."""
        return self.entry.get().strip()


class FormField(ctk.CTkFrame):
    """Labeled text entry field for consistent entity forms."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        label_text: str,
        placeholder: str = "",
    ) -> None:
        super().__init__(master, fg_color="transparent")
        label = ctk.CTkLabel(
            self,
            text=label_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
        )
        label.pack(fill="x", pady=(0, 3))

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            height=34,
            corner_radius=8,
            fg_color=THEME_COLORS["input_bg"],
            border_color=THEME_COLORS["card_border"],
            text_color=THEME_COLORS["text_primary"],
            placeholder_text_color=THEME_COLORS["placeholder"],
        )
        self.entry.pack(fill="x")

    def get_value(self) -> str:
        """Return the trimmed entry value."""
        return self.entry.get().strip()

    def set_value(self, value: str) -> None:
        """Replace the current entry text."""
        self.entry.delete(0, "end")
        if value:
            self.entry.insert(0, value)

    def clear(self) -> None:
        """Clear the entry field."""
        self.entry.delete(0, "end")


class DataTable(ctk.CTkFrame):
    """Styled Treeview table with column sorting, scrollbar, and selection callbacks."""

    _style_configured = False

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        columns: list[ColumnDef],
        on_select: Optional[Callable[[Optional[int]], None]] = None,
        on_double_click: Optional[Callable[[Optional[int]], None]] = None,
        height: int = 14,
    ) -> None:
        super().__init__(
            master,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=10,
        )
        self.on_select = on_select
        self.on_double_click = on_double_click
        self.columns = columns
        self._current_rows: list[tuple[int, tuple, str]] = []
        self._sort_descending: dict[str, bool] = {}
        self._active_sort_column: Optional[str] = None

        self._configure_style()

        column_keys = [column[0] for column in columns]
        self.tree = ttk.Treeview(
            self,
            columns=column_keys,
            show="headings",
            selectmode="browse",
            height=height,
            style="Shop.Treeview",
        )

        for key, heading, width, anchor in columns:
            self.tree.heading(
                key,
                text=heading,
                anchor=anchor,
                command=lambda col_key=key: self.sort_by_column(col_key),
            )
            self.tree.column(key, width=width, minwidth=60, anchor=anchor)

        self.tree.tag_configure("even", background=THEME_COLORS["row_even"])
        self.tree.tag_configure("odd", background=THEME_COLORS["row_odd"])
        self.tree.tag_configure(
            "warning",
            background=THEME_COLORS["warning_bg"],
            foreground=THEME_COLORS["warning_fg"],
        )

        scrollbar = ctk.CTkScrollbar(
            self,
            orientation="vertical",
            command=self.tree.yview,
            button_color=THEME_COLORS["secondary"],
            button_hover_color=THEME_COLORS["secondary_hover"],
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=8)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(4, 8), pady=8)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        if self.on_select is not None:
            self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        if self.on_double_click is not None:
            self.tree.bind("<Double-1>", self._handle_double_click)

    @classmethod
    def _configure_style(cls) -> None:
        """Apply a clean Black/Gray/Orange Treeview theme once."""
        if cls._style_configured:
            return
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Shop.Treeview",
            background=THEME_COLORS["row_even"],
            foreground=THEME_COLORS["text_primary"],
            fieldbackground=THEME_COLORS["row_even"],
            bordercolor=THEME_COLORS["card_bg"],
            lightcolor=THEME_COLORS["card_bg"],
            darkcolor=THEME_COLORS["card_bg"],
            rowheight=32,
            borderwidth=0,
            relief="flat",
            font=("Helvetica", 12),
        )
        style.configure(
            "Shop.Treeview.Heading",
            background="#121215",
            foreground="#D1D5DB",
            bordercolor=THEME_COLORS["card_border"],
            lightcolor="#121215",
            darkcolor="#121215",
            relief="flat",
            borderwidth=0,
            padding=(8, 8),
            font=("Helvetica", 12, "bold"),
        )
        style.map(
            "Shop.Treeview.Heading",
            background=[("active", "#26262C")],
            foreground=[("active", THEME_COLORS["accent_subtle"])],
        )
        style.map(
            "Shop.Treeview",
            background=[("selected", THEME_COLORS["row_selected"])],
            foreground=[("selected", "#FFFFFF")],
        )
        cls._style_configured = True

    def set_rows(self, rows: list[tuple[int, tuple, str]]) -> None:
        """Store rows and render them, preserving any active sort order."""
        self._current_rows = list(rows)
        if self._active_sort_column is not None:
            reverse = self._sort_descending.get(self._active_sort_column, False)
            self._apply_sort(self._active_sort_column, reverse)
        else:
            self._render_rows(self._current_rows)

    def sort_by_column(self, column_key: str) -> None:
        """Sort table rows ascending or descending when a column header is clicked."""
        if self._active_sort_column == column_key:
            reverse = not self._sort_descending.get(column_key, False)
        else:
            reverse = False

        self._active_sort_column = column_key
        self._sort_descending[column_key] = reverse
        self._apply_sort(column_key, reverse)

    def _apply_sort(self, column_key: str, reverse: bool) -> None:
        """Sort stored rows by column index and update header arrows."""
        column_keys = [column[0] for column in self.columns]
        if column_key not in column_keys:
            return
        column_index = column_keys.index(column_key)

        sorted_rows = sorted(
            self._current_rows,
            key=lambda row: self._build_sort_key(row[1][column_index]),
            reverse=reverse,
        )
        self._update_heading_arrows(column_key, reverse)
        self._render_rows(sorted_rows)

    def _update_heading_arrows(self, active_key: str, reverse: bool) -> None:
        """Display a subtle sort indicator on the active column heading."""
        arrow = " ▼" if reverse else " ▲"
        for key, heading, _width, _anchor in self.columns:
            label = f"{heading}{arrow}" if key == active_key else heading
            self.tree.heading(key, text=label)

    @staticmethod
    def _build_sort_key(raw_value: object) -> tuple[int, float | str]:
        """Convert numbers, prices, and stock strings into numeric keys when possible."""
        text = str(raw_value).strip()
        cleaned = (
            text.replace("€", "")
            .replace("EUR", "")
            .replace("Stk.", "")
            .strip()
            .replace(".", "")
            .replace(",", ".")
        )
        try:
            return (0, float(cleaned))
        except ValueError:
            return (1, text.lower())

    def _render_rows(self, rows: list[tuple[int, tuple, str]]) -> None:
        """Clear and repopulate Treeview items."""
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        for index, (record_id, values, custom_tag) in enumerate(rows):
            tag = custom_tag if custom_tag else ("even" if index % 2 == 0 else "odd")
            self.tree.insert("", "end", iid=str(record_id), values=values, tags=(tag,))

    def select_row(self, record_id: int) -> None:
        """Programmatically select a row by its record ID if present."""
        item_key = str(record_id)
        if self.tree.exists(item_key):
            self.tree.selection_set(item_key)
            self.tree.focus(item_key)

    def get_selected_id(self) -> Optional[int]:
        """Return the integer ID of the currently selected row, if any."""
        selection = self.tree.selection()
        if not selection:
            return None
        try:
            return int(selection[0])
        except ValueError:
            return None

    def _handle_select(self, _event: object) -> None:
        """Forward row selection changes to the configured callback."""
        if self.on_select is not None:
            self.on_select(self.get_selected_id())

    def _handle_double_click(self, _event: object) -> None:
        """Forward row double-click events to the configured callback."""
        if self.on_double_click is not None:
            self.on_double_click(self.get_selected_id())
