"""Dashboard view showing business metrics, low-stock warnings, and recent orders."""

import customtkinter as ctk

from database import DatabaseManager
from ui.components import DataTable, MetricCard, THEME_COLORS
from validators import format_currency


class DashboardView(ctk.CTkFrame):
    """Overview screen for Fahrrad Koch GmbH."""

    def __init__(self, master: ctk.CTkBaseClass, db: DatabaseManager) -> None:
        super().__init__(master, fg_color=THEME_COLORS["workspace_bg"])
        self.db = db

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 16))

        ctk.CTkLabel(
            header,
            text="Übersicht",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            header,
            text="Aktuelle Kennzahlen, Lagerwarnungen und letzte Bestellungen der Fahrrad Koch GmbH",
            font=ctk.CTkFont(size=13),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        # Top KPI metric cards
        cards_row = ctk.CTkFrame(self, fg_color="transparent")
        cards_row.pack(fill="x", padx=24, pady=(0, 18))
        for column_index in range(4):
            cards_row.grid_columnconfigure(column_index, weight=1, uniform="kpi")

        self.customers_card = MetricCard(cards_row, "Kunden", THEME_COLORS["accent_subtle"])
        self.customers_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.articles_card = MetricCard(cards_row, "Artikel im Sortiment", THEME_COLORS["accent_subtle"])
        self.articles_card.grid(row=0, column=1, sticky="nsew", padx=8)

        self.orders_card = MetricCard(cards_row, "Bestellungen", THEME_COLORS["accent_subtle"])
        self.orders_card.grid(row=0, column=2, sticky="nsew", padx=8)

        self.revenue_card = MetricCard(cards_row, "Gesamtumsatz", THEME_COLORS["accent_subtle"])
        self.revenue_card.grid(row=0, column=3, sticky="nsew", padx=(8, 0))

        # Bottom split section: low-stock alerts + recent orders
        bottom_section = ctk.CTkFrame(self, fg_color="transparent")
        bottom_section.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        bottom_section.grid_columnconfigure(0, weight=1, uniform="bottom")
        bottom_section.grid_columnconfigure(1, weight=1, uniform="bottom")
        bottom_section.grid_rowconfigure(0, weight=1)

        low_stock_panel = ctk.CTkFrame(
            bottom_section,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        low_stock_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ctk.CTkLabel(
            low_stock_panel,
            text="Warnung: Niedriger Lagerbestand (<= 5 Stück)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 8))

        self.low_stock_table = DataTable(
            low_stock_panel,
            columns=[
                ("number", "Artikelnr.", 90, "w"),
                ("name", "Artikelbezeichnung", 220, "w"),
                ("stock", "Bestand", 80, "e"),
            ],
            height=10,
        )
        self.low_stock_table.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        recent_orders_panel = ctk.CTkFrame(
            bottom_section,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        recent_orders_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            recent_orders_panel,
            text="Aktuelle Bestellungen",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 8))

        self.recent_orders_table = DataTable(
            recent_orders_panel,
            columns=[
                ("number", "Bestellnr.", 85, "w"),
                ("customer", "Kunde", 145, "w"),
                ("status", "Status", 110, "w"),
                ("total", "Gesamtpreis", 100, "e"),
            ],
            height=10,
        )
        self.recent_orders_table.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def refresh(self) -> None:
        """Reload all dashboard statistics and tables from the database."""
        summary = self.db.get_dashboard_summary(low_stock_threshold=5)
        low_stock_articles = summary["low_stock_articles"]
        recent_orders = summary["recent_orders"]

        self.customers_card.set_data(
            str(summary["customer_count"]),
            "Registrierte Kunden",
        )
        self.articles_card.set_data(
            str(summary["article_count"]),
            f"{len(low_stock_articles)} Artikel mit niedrigem Bestand",
        )
        self.orders_card.set_data(
            str(summary["order_count"]),
            "Erfasste Bestellungen",
        )
        self.revenue_card.set_data(
            format_currency(summary["total_revenue"]),
            "Ohne stornierte Bestellungen",
        )

        low_stock_rows = [
            (
                article.article_id,
                (article.article_number, article.name, f"{article.stock} Stk."),
                "warning",
            )
            for article in low_stock_articles
        ]
        self.low_stock_table.set_rows(low_stock_rows)

        recent_order_rows = [
            (
                order.order_id,
                (
                    order.order_number,
                    order.customer_name,
                    order.status,
                    format_currency(order.total_price),
                ),
                "",
            )
            for order in recent_orders
        ]
        self.recent_orders_table.set_rows(recent_order_rows)
