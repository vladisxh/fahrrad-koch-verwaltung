"""Reusable UI components and shared styling constants."""

from tkinter import ttk
from typing import Callable, Optional

import customtkinter as ctk


THEME_COLORS: dict[str, str] = {
    "sidebar_bg": "#0F172A",
    "sidebar_hover": "#1E293B",
    "sidebar_active": "#0D9488",
    "workspace_bg": "#F1F5F9",
    "card_bg": "#FFFFFF",
    "card_border": "#E2E8F0",
    "primary": "#0D9488",
    "primary_hover": "#0F766E",
    "secondary": "#475569",
    "secondary_hover": "#334155",
    "danger": "#DC2626",
    "danger_hover": "#B91C1C",
    "warning": "#D97706",
    "text_dark": "#0F172A",
    "text_muted": "#64748B",
    "row_even": "#FFFFFF",
    "row_odd": "#F8FAFC",
    "row_selected": "#CCFBF1",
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
        accent_color: str = THEME_COLORS["primary"],
    ) -> None:
        super().__init__(
            master,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        accent_bar = ctk.CTkFrame(self, height=4, fg_color=accent_color, corner_radius=2)
        accent_bar.pack(fill="x", padx=14, pady=(12, 8))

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
            text_color=THEME_COLORS["text_dark"],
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
            border_color=THEME_COLORS["card_border"],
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
            text_color=THEME_COLORS["text_dark"],
            anchor="w",
        )
        label.pack(fill="x", pady=(0, 3))

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            height=34,
            corner_radius=8,
            border_color=THEME_COLORS["card_border"],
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
    """Styled Treeview table with scrollbar and selection callbacks."""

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
            self.tree.heading(key, text=heading, anchor=anchor)
            self.tree.column(key, width=width, minwidth=60, anchor=anchor)

        self.tree.tag_configure("even", background=THEME_COLORS["row_even"])
        self.tree.tag_configure("odd", background=THEME_COLORS["row_odd"])
        self.tree.tag_configure("warning", background="#FEF3C7", foreground="#92400E")

        scrollbar = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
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
        """Apply a clean cross-platform Treeview theme once."""
        if cls._style_configured:
            return
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Shop.Treeview",
            background=THEME_COLORS["row_even"],
            foreground=THEME_COLORS["text_dark"],
            fieldbackground=THEME_COLORS["row_even"],
            rowheight=32,
            borderwidth=0,
            font=("Helvetica", 12),
        )
        style.configure(
            "Shop.Treeview.Heading",
            background="#F8FAFC",
            foreground=THEME_COLORS["text_dark"],
            relief="flat",
            padding=(8, 8),
            font=("Helvetica", 12, "bold"),
        )
        style.map(
            "Shop.Treeview",
            background=[("selected", THEME_COLORS["row_selected"])],
            foreground=[("selected", THEME_COLORS["text_dark"])],
        )
        cls._style_configured = True

    def set_rows(self, rows: list[tuple[int, tuple, str]]) -> None:
        """Populate the table with rows of (record_id, values_tuple, row_tag)."""
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        for index, (record_id, values, custom_tag) in enumerate(rows):
            tag = custom_tag if custom_tag else ("even" if index % 2 == 0 else "odd")
            self.tree.insert("", "end", iid=str(record_id), values=values, tags=(tag,))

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
