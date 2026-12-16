"""Article management view for adding, searching, editing, and deleting articles."""

import sqlite3
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from database import DatabaseManager
from models import Article
from ui.components import DataTable, FormField, SearchBar, THEME_COLORS
from validators import format_currency, validate_article_fields


class ArticleView(ctk.CTkFrame):
    """Screen for managing Fahrrad Koch GmbH products and stock."""

    def __init__(self, master: ctk.CTkBaseClass, db: DatabaseManager) -> None:
        super().__init__(master, fg_color=THEME_COLORS["workspace_bg"])
        self.db = db
        self.selected_article_id: Optional[int] = None

        self._build_layout()
        self.refresh()

    def _build_layout(self) -> None:
        """Create header, search bar, article table, and detail editor form."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))

        ctk.CTkLabel(
            header,
            text="Artikelverwaltung",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(side="left")

        new_button = ctk.CTkButton(
            header,
            text="+ Neuer Artikel",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._prepare_new_article,
        )
        new_button.pack(side="right")

        self.search_bar = SearchBar(
            self,
            placeholder="Artikel suchen (Artikelnummer, Bezeichnung, Beschreibung)...",
            on_search=self._load_articles,
        )
        self.search_bar.pack(fill="x", padx=24, pady=(0, 14))

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        self.table = DataTable(
            content,
            columns=[
                ("number", "Artikelnr.", 85, "w"),
                ("name", "Bezeichnung", 190, "w"),
                ("description", "Beschreibung", 230, "w"),
                ("price", "Einzelpreis", 100, "e"),
                ("stock", "Bestand", 80, "e"),
            ],
            on_select=self._on_row_selected,
        )
        self.table.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        form_card = ctk.CTkFrame(
            content,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        form_card.grid(row=0, column=1, sticky="nsew")

        self.form_title = ctk.CTkLabel(
            form_card,
            text="Neuen Artikel anlegen",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        )
        self.form_title.pack(fill="x", padx=18, pady=(16, 10))

        fields_container = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_container.pack(fill="both", expand=True, padx=18)

        self.number_field = FormField(fields_container, "Artikelnummer *", "z. B. A-1001")
        self.number_field.pack(fill="x", pady=(0, 8))

        self.name_field = FormField(fields_container, "Artikelbezeichnung *", "z. B. Cityrad Classic")
        self.name_field.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            fields_container,
            text="Artikelbeschreibung",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(fill="x", pady=(0, 3))

        self.description_box = ctk.CTkTextbox(
            fields_container,
            height=80,
            corner_radius=8,
            border_width=1,
            fg_color=THEME_COLORS["input_bg"],
            border_color=THEME_COLORS["card_border"],
            text_color=THEME_COLORS["text_primary"],
        )
        self.description_box.pack(fill="x", pady=(0, 8))

        self.price_field = FormField(fields_container, "Einzelpreis (EUR) *", "z. B. 699,00")
        self.price_field.pack(fill="x", pady=(0, 8))

        self.stock_field = FormField(fields_container, "Lagerbestand *", "z. B. 10")
        self.stock_field.pack(fill="x", pady=(0, 12))

        button_row = ctk.CTkFrame(form_card, fg_color="transparent")
        button_row.pack(fill="x", padx=18, pady=(0, 18))

        save_button = ctk.CTkButton(
            button_row,
            text="Speichern",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._save_article,
        )
        save_button.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.delete_button = ctk.CTkButton(
            button_row,
            text="Löschen",
            width=96,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["danger"],
            hover_color=THEME_COLORS["danger_hover"],
            state="disabled",
            command=self._delete_article,
        )
        self.delete_button.pack(side="left", padx=(0, 6))

        clear_button = ctk.CTkButton(
            button_row,
            text="Leeren",
            width=84,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["secondary"],
            hover_color=THEME_COLORS["secondary_hover"],
            command=self._prepare_new_article,
        )
        clear_button.pack(side="left")

    def refresh(self) -> None:
        """Reload the article list using the current search query."""
        self._load_articles(self.search_bar.get_query())
        if self.selected_article_id is None and not self.number_field.get_value():
            self.number_field.set_value(self.db.generate_next_number("article"))

    def _load_articles(self, search_term: str) -> None:
        """Fetch articles from SQLite and display them in the table."""
        articles = self.db.get_all_articles(search_term)
        rows = []
        for article in articles:
            tag = "warning" if article.is_low_stock() else ""
            rows.append(
                (
                    article.article_id,
                    (
                        article.article_number,
                        article.name,
                        article.description,
                        format_currency(article.unit_price),
                        f"{article.stock} Stk.",
                    ),
                    tag,
                )
            )
        self.table.set_rows(rows)

    def _on_row_selected(self, article_id: Optional[int]) -> None:
        """Load the selected article into the editor form."""
        if article_id is None:
            return
        article = self.db.get_article_by_id(article_id)
        if article is None:
            return

        self.selected_article_id = article.article_id
        self.form_title.configure(text=f"Artikel bearbeiten ({article.article_number})")
        self.number_field.set_value(article.article_number)
        self.name_field.set_value(article.name)
        self.description_box.delete("1.0", "end")
        self.description_box.insert("1.0", article.description)
        self.price_field.set_value(f"{article.unit_price:.2f}".replace(".", ","))
        self.stock_field.set_value(str(article.stock))
        self.delete_button.configure(state="normal")

    def _prepare_new_article(self) -> None:
        """Reset the form for creating a new article."""
        self.selected_article_id = None
        self.form_title.configure(text="Neuen Artikel anlegen")
        self.number_field.set_value(self.db.generate_next_number("article"))
        self.name_field.clear()
        self.description_box.delete("1.0", "end")
        self.price_field.clear()
        self.stock_field.clear()
        self.delete_button.configure(state="disabled")

    def _save_article(self) -> None:
        """Validate form fields and insert or update the article record."""
        article_number = self.number_field.get_value()
        name = self.name_field.get_value()
        description = self.description_box.get("1.0", "end").strip()
        price_text = self.price_field.get_value()
        stock_text = self.stock_field.get_value()

        is_valid, parsed_price, parsed_stock, error_message = validate_article_fields(
            article_number, name, price_text, stock_text
        )
        if not is_valid:
            messagebox.showerror("Ungültige Eingabe", error_message)
            return

        article = Article(
            article_id=self.selected_article_id,
            article_number=article_number,
            name=name,
            description=description,
            unit_price=parsed_price,
            stock=parsed_stock,
        )

        try:
            if self.selected_article_id is None:
                self.db.add_article(article)
                messagebox.showinfo("Erfolg", "Der Artikel wurde erfolgreich angelegt.")
            else:
                self.db.update_article(article)
                messagebox.showinfo("Erfolg", "Die Artikeldaten wurden aktualisiert.")
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Artikelnummer vergeben",
                f"Die Artikelnummer '{article_number}' existiert bereits. "
                "Bitte wählen Sie eine andere Nummer.",
            )
            return

        self._prepare_new_article()
        self._load_articles(self.search_bar.get_query())

    def _delete_article(self) -> None:
        """Confirm and delete the currently selected article."""
        if self.selected_article_id is None:
            return

        if self.db.article_has_orders(self.selected_article_id):
            messagebox.showwarning(
                "Löschen nicht möglich",
                "Dieser Artikel wird in bestehenden Bestellungen verwendet und kann nicht gelöscht werden.",
            )
            return

        article_name = self.name_field.get_value()
        confirmed = messagebox.askyesno(
            "Löschen bestätigen",
            f"Möchten Sie den Artikel '{article_name}' wirklich unwiderruflich löschen?",
        )
        if not confirmed:
            return

        self.db.delete_article(self.selected_article_id)
        messagebox.showinfo("Gelöscht", "Der Artikel wurde gelöscht.")
        self._prepare_new_article()
        self._load_articles(self.search_bar.get_query())
