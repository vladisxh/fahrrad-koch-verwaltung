"""Main application window and navigation shell for Fahrrad Koch GmbH."""

import customtkinter as ctk

from database import DatabaseManager
from ui.article_view import ArticleView
from ui.components import THEME_COLORS
from ui.customer_view import CustomerView
from ui.dashboard_view import DashboardView
from ui.order_view import OrderView


class BicycleShopApp(ctk.CTk):
    """Main GUI window containing sidebar navigation and active content view."""

    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self.db = db

        ctk.set_appearance_mode("dark")
        self.title("Fahrrad Koch GmbH – Kunden-, Artikel- und Bestellverwaltung")
        self.geometry("1240x760")
        self.minsize(1020, 660)
        self.configure(fg_color=THEME_COLORS["workspace_bg"])
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.views: dict[str, ctk.CTkFrame] = {}

        self._build_sidebar()
        self._build_views()
        self.show_view("dashboard")

    def _build_sidebar(self) -> None:
        """Create the left navigation sidebar with branding and view buttons."""
        sidebar = ctk.CTkFrame(
            self,
            width=220,
            fg_color=THEME_COLORS["sidebar_bg"],
            corner_radius=0,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=20, pady=(24, 28))

        ctk.CTkLabel(
            brand_frame,
            text="Fahrrad Koch",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#FFFFFF",
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            brand_frame,
            text="GmbH • Warenwirtschaft",
            font=ctk.CTkFont(size=12),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
        ).pack(fill="x", pady=(2, 10))

        ctk.CTkFrame(
            brand_frame,
            height=2,
            fg_color=THEME_COLORS["accent_subtle"],
            corner_radius=1,
        ).pack(fill="x")

        nav_items = (
            ("dashboard", "Übersicht"),
            ("customers", "Kunden"),
            ("articles", "Artikel"),
            ("orders", "Bestellungen"),
        )
        for view_key, label in nav_items:
            button = ctk.CTkButton(
                sidebar,
                text=label,
                height=42,
                corner_radius=8,
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="transparent",
                hover_color=THEME_COLORS["sidebar_hover"],
                text_color=THEME_COLORS["text_primary"],
                command=lambda key=view_key: self.show_view(key),
            )
            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[view_key] = button

        footer_label = ctk.CTkLabel(
            sidebar,
            text="SQLite • Python GUI",
            font=ctk.CTkFont(size=11),
            text_color=THEME_COLORS["placeholder"],
        )
        footer_label.pack(side="bottom", pady=16)

    def _build_views(self) -> None:
        """Instantiate all application views inside the content area."""
        self.content_area = ctk.CTkFrame(
            self,
            fg_color=THEME_COLORS["workspace_bg"],
            corner_radius=0,
        )
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

        self.views = {
            "dashboard": DashboardView(self.content_area, self.db),
            "customers": CustomerView(self.content_area, self.db),
            "articles": ArticleView(self.content_area, self.db),
            "orders": OrderView(self.content_area, self.db),
        }

        for view in self.views.values():
            view.grid(row=0, column=0, sticky="nsew")

    def show_view(self, view_key: str) -> None:
        """Raise the chosen view, refresh its data, and highlight its nav button."""
        target_view = self.views.get(view_key)
        if target_view is None:
            return

        for key, button in self.nav_buttons.items():
            if key == view_key:
                button.configure(fg_color=THEME_COLORS["sidebar_active"], text_color="#FFFFFF")
            else:
                button.configure(fg_color="transparent", text_color="#E2E8F0")

        target_view.refresh()
        target_view.tkraise()

    def _on_close(self) -> None:
        """Cleanly close the SQLite database before exiting the GUI."""
        self.db.close()
        self.destroy()
