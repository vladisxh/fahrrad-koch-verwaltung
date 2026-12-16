"""Order management view and modal dialog for multi-item customer orders."""

from datetime import date
import sqlite3
from tkinter import messagebox
from typing import Callable, Optional

import customtkinter as ctk

from database import CANCELLED_STATUS, DatabaseManager
from models import Article, Customer, Order, OrderItem
from ui.components import DataTable, ORDER_STATUSES, SearchBar, THEME_COLORS
from validators import format_currency, parse_integer, validate_date_iso, validate_required_text


class OrderEditorDialog(ctk.CTkToplevel):
    """Modal dialog for creating or editing an order with multiple items."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        db: DatabaseManager,
        on_saved: Callable[[], None],
        existing_order: Optional[Order] = None,
    ) -> None:
        super().__init__(master)
        self.db = db
        self.on_saved = on_saved
        self.existing_order = existing_order

        self.customers: list[Customer] = self.db.get_all_customers()
        self.articles: list[Article] = self.db.get_all_articles()
        self.customer_map: dict[str, Customer] = {
            customer.get_display_label(): customer for customer in self.customers
        }
        self.article_map: dict[str, Article] = {
            article.get_display_label(): article for article in self.articles
        }

        # Track order line items by article_id for easy updates
        self.cart_items: dict[int, OrderItem] = {}
        self.available_stock: dict[int, int] = {
            article.article_id: article.stock for article in self.articles if article.article_id is not None
        }

        if self.existing_order is not None:
            for item in self.existing_order.items:
                self.cart_items[item.article_id] = OrderItem(
                    article_id=item.article_id,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    article_number=item.article_number,
                    article_name=item.article_name,
                )
                if self.existing_order.status != CANCELLED_STATUS and item.article_id in self.available_stock:
                    self.available_stock[item.article_id] += item.quantity

        title = (
            f"Bestellung bearbeiten ({existing_order.order_number})"
            if existing_order is not None
            else "Neue Bestellung erstellen"
        )
        self.title(title)
        self.geometry("860x660")
        self.minsize(780, 560)
        self.configure(fg_color=THEME_COLORS["workspace_bg"])
        self.transient(master.winfo_toplevel())
        self.grab_set()

        self._build_dialog()
        self._refresh_cart_table()

    def _build_dialog(self) -> None:
        """Build order metadata fields, item picker, cart table, and save controls."""
        meta_card = ctk.CTkFrame(
            self,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=10,
        )
        meta_card.pack(fill="x", padx=20, pady=(18, 12))
        for column_index in range(2):
            meta_card.grid_columnconfigure(column_index, weight=1)

        # Row 0: Order number + date
        ctk.CTkLabel(meta_card, text="Bestellnummer *", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 2)
        )
        ctk.CTkLabel(meta_card, text="Bestelldatum (JJJJ-MM-TT) *", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=0, column=1, sticky="w", padx=14, pady=(12, 2)
        )

        entry_style = {
            "height": 34,
            "corner_radius": 8,
            "fg_color": THEME_COLORS["input_bg"],
            "border_color": THEME_COLORS["card_border"],
            "text_color": THEME_COLORS["text_primary"],
        }
        combo_style = {
            "height": 34,
            "fg_color": THEME_COLORS["input_bg"],
            "border_color": THEME_COLORS["card_border"],
            "button_color": THEME_COLORS["secondary"],
            "button_hover_color": THEME_COLORS["secondary_hover"],
            "dropdown_fg_color": THEME_COLORS["card_bg"],
            "dropdown_hover_color": THEME_COLORS["sidebar_hover"],
            "dropdown_text_color": THEME_COLORS["text_primary"],
            "text_color": THEME_COLORS["text_primary"],
        }

        self.order_number_entry = ctk.CTkEntry(meta_card, **entry_style)
        self.order_number_entry.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))

        self.order_date_entry = ctk.CTkEntry(meta_card, **entry_style)
        self.order_date_entry.grid(row=1, column=1, sticky="ew", padx=14, pady=(0, 10))

        # Row 2: Customer + status
        ctk.CTkLabel(meta_card, text="Kunde *", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=2, column=0, sticky="w", padx=14, pady=(0, 2)
        )
        ctk.CTkLabel(meta_card, text="Bestellstatus *", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=2, column=1, sticky="w", padx=14, pady=(0, 2)
        )

        customer_labels = list(self.customer_map.keys())
        self.customer_combo = ctk.CTkComboBox(
            meta_card,
            values=customer_labels if customer_labels else ["Keine Kunden vorhanden"],
            state="readonly",
            **combo_style,
        )
        self.customer_combo.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 14))

        self.status_combo = ctk.CTkComboBox(
            meta_card,
            values=list(ORDER_STATUSES),
            state="readonly",
            **combo_style,
        )
        self.status_combo.grid(row=3, column=1, sticky="ew", padx=14, pady=(0, 14))

        if self.existing_order is not None:
            self.order_number_entry.insert(0, self.existing_order.order_number)
            self.order_date_entry.insert(0, self.existing_order.order_date)
            self.status_combo.set(self.existing_order.status)
            for label, customer in self.customer_map.items():
                if customer.customer_id == self.existing_order.customer_id:
                    self.customer_combo.set(label)
                    break
        else:
            self.order_number_entry.insert(0, self.db.generate_next_number("order"))
            self.order_date_entry.insert(0, date.today().isoformat())
            self.status_combo.set("Offen")
            if customer_labels:
                self.customer_combo.set(customer_labels[0])

        # Add item bar
        picker_card = ctk.CTkFrame(
            self,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=10,
        )
        picker_card.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            picker_card,
            text="Artikel zur Bestellung hinzufügen",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 6))

        picker_row = ctk.CTkFrame(picker_card, fg_color="transparent")
        picker_row.pack(fill="x", padx=14, pady=(0, 12))

        article_labels = list(self.article_map.keys())
        self.article_combo = ctk.CTkComboBox(
            picker_row,
            values=article_labels if article_labels else ["Keine Artikel vorhanden"],
            state="readonly",
            **combo_style,
        )
        self.article_combo.pack(side="left", fill="x", expand=True, padx=(0, 8))
        if article_labels:
            self.article_combo.set(article_labels[0])

        ctk.CTkLabel(picker_row, text="Menge:", font=ctk.CTkFont(size=12, weight="bold")).pack(
            side="left", padx=(4, 6)
        )
        self.quantity_entry = ctk.CTkEntry(picker_row, width=70, **entry_style)
        self.quantity_entry.insert(0, "1")
        self.quantity_entry.pack(side="left", padx=(0, 8))

        add_item_button = ctk.CTkButton(
            picker_row,
            text="+ Position hinzufügen",
            width=160,
            height=34,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._add_item_to_cart,
        )
        add_item_button.pack(side="left")

        # Cart table
        self.cart_table = DataTable(
            self,
            columns=[
                ("number", "Artikelnr.", 85, "w"),
                ("name", "Artikelbezeichnung", 240, "w"),
                ("qty", "Menge", 75, "e"),
                ("unit_price", "Einzelpreis", 110, "e"),
                ("subtotal", "Zwischensumme", 120, "e"),
            ],
            height=8,
        )
        self.cart_table.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        # Bottom footer: quantity +/- buttons, remove item, total, save/cancel
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=(0, 18))

        minus_button = ctk.CTkButton(
            footer,
            text="-1",
            width=44,
            height=36,
            fg_color=THEME_COLORS["secondary"],
            hover_color=THEME_COLORS["secondary_hover"],
            command=lambda: self._change_selected_item_quantity(-1),
        )
        minus_button.pack(side="left", padx=(0, 4))

        plus_button = ctk.CTkButton(
            footer,
            text="+1",
            width=44,
            height=36,
            fg_color=THEME_COLORS["secondary"],
            hover_color=THEME_COLORS["secondary_hover"],
            command=lambda: self._change_selected_item_quantity(1),
        )
        plus_button.pack(side="left", padx=(0, 8))

        remove_item_button = ctk.CTkButton(
            footer,
            text="Position entfernen",
            width=140,
            height=36,
            fg_color=THEME_COLORS["danger"],
            hover_color=THEME_COLORS["danger_hover"],
            command=self._remove_selected_item,
        )
        remove_item_button.pack(side="left")

        self.total_label = ctk.CTkLabel(
            footer,
            text="Gesamtpreis: 0,00 €",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
        )
        self.total_label.pack(side="left", padx=20)

        cancel_button = ctk.CTkButton(
            footer,
            text="Abbrechen",
            width=100,
            height=36,
            fg_color=THEME_COLORS["secondary"],
            hover_color=THEME_COLORS["secondary_hover"],
            command=self.destroy,
        )
        cancel_button.pack(side="right", padx=(8, 0))

        save_button = ctk.CTkButton(
            footer,
            text="Bestellung speichern",
            width=160,
            height=36,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._save_order,
        )
        save_button.pack(side="right")

    def _add_item_to_cart(self) -> None:
        """Validate selected article and quantity and add it to the order."""
        selected_label = self.article_combo.get()
        article = self.article_map.get(selected_label)
        if article is None or article.article_id is None:
            messagebox.showerror("Fehler", "Bitte wählen Sie einen gültigen Artikel aus.", parent=self)
            return

        is_valid, quantity, error_message = parse_integer(
            self.quantity_entry.get(), "Bestellmenge", minimum=1
        )
        if not is_valid:
            messagebox.showerror("Ungültige Menge", error_message, parent=self)
            return

        existing_qty = self.cart_items[article.article_id].quantity if article.article_id in self.cart_items else 0
        total_requested = existing_qty + quantity
        max_stock = self.available_stock.get(article.article_id, article.stock)

        if self.status_combo.get() != CANCELLED_STATUS and total_requested > max_stock:
            messagebox.showwarning(
                "Lagerbestand nicht ausreichend",
                f"Für '{article.name}' sind aktuell nur {max_stock} Stück verfügbar "
                f"(bereits im Warenkorb: {existing_qty}).",
                parent=self,
            )
            return

        if article.article_id in self.cart_items:
            self.cart_items[article.article_id].quantity = total_requested
        else:
            self.cart_items[article.article_id] = OrderItem(
                article_id=article.article_id,
                quantity=quantity,
                unit_price=article.unit_price,
                article_number=article.article_number,
                article_name=article.name,
            )

        self.quantity_entry.delete(0, "end")
        self.quantity_entry.insert(0, "1")
        self._refresh_cart_table()

    def _change_selected_item_quantity(self, delta: int) -> None:
        """Increase or decrease the quantity of the selected cart item by delta."""
        selected_article_id = self.cart_table.get_selected_id()
        if selected_article_id is None or selected_article_id not in self.cart_items:
            messagebox.showinfo(
                "Hinweis", "Bitte wählen Sie zuerst eine Position in der Tabelle aus.", parent=self
            )
            return

        item = self.cart_items[selected_article_id]
        new_quantity = item.quantity + delta
        if new_quantity < 1:
            del self.cart_items[selected_article_id]
            self._refresh_cart_table()
            return

        max_stock = self.available_stock.get(selected_article_id, item.quantity)
        if self.status_combo.get() != CANCELLED_STATUS and new_quantity > max_stock:
            messagebox.showwarning(
                "Lagerbestand nicht ausreichend",
                f"Für '{item.article_name}' sind maximal {max_stock} Stück verfügbar.",
                parent=self,
            )
            return

        item.quantity = new_quantity
        self._refresh_cart_table()
        self.cart_table.select_row(selected_article_id)

    def _remove_selected_item(self) -> None:
        """Remove the currently selected article from the cart."""
        selected_article_id = self.cart_table.get_selected_id()
        if selected_article_id is None:
            messagebox.showinfo(
                "Hinweis", "Bitte wählen Sie zuerst eine Position in der Tabelle aus.", parent=self
            )
            return
        if selected_article_id in self.cart_items:
            del self.cart_items[selected_article_id]
        self._refresh_cart_table()

    def _refresh_cart_table(self) -> None:
        """Redraw the cart table and recalculate the total order price."""
        rows = []
        total_price = 0.0
        for article_id, item in self.cart_items.items():
            subtotal = item.calculate_subtotal()
            total_price += subtotal
            rows.append(
                (
                    article_id,
                    (
                        item.article_number,
                        item.article_name,
                        str(item.quantity),
                        format_currency(item.unit_price),
                        format_currency(subtotal),
                    ),
                    "",
                )
            )
        self.cart_table.set_rows(rows)
        self.total_label.configure(text=f"Gesamtpreis: {format_currency(total_price)}")

    def _save_order(self) -> None:
        """Validate all order inputs and persist the order in SQLite."""
        order_number = self.order_number_entry.get().strip()
        is_num_valid, num_error = validate_required_text(order_number, "Bestellnummer")
        if not is_num_valid:
            messagebox.showerror("Ungültige Eingabe", num_error, parent=self)
            return

        order_date = self.order_date_entry.get().strip()
        is_date_valid, date_error = validate_date_iso(order_date)
        if not is_date_valid:
            messagebox.showerror("Ungültiges Datum", date_error, parent=self)
            return

        selected_customer = self.customer_map.get(self.customer_combo.get())
        if selected_customer is None or selected_customer.customer_id is None:
            messagebox.showerror("Kunde fehlt", "Bitte wählen Sie einen Kunden aus.", parent=self)
            return

        items_list = list(self.cart_items.values())
        if not items_list:
            messagebox.showerror(
                "Keine Artikel",
                "Bitte fügen Sie mindestens einen Artikel zur Bestellung hinzu.",
                parent=self,
            )
            return

        order = Order(
            order_id=self.existing_order.order_id if self.existing_order else None,
            order_number=order_number,
            customer_id=selected_customer.customer_id,
            order_date=order_date,
            status=self.status_combo.get(),
            items=items_list,
        )

        try:
            if self.existing_order is None:
                self.db.create_order(order)
                messagebox.showinfo("Erfolg", "Die Bestellung wurde erstellt.", parent=self)
            else:
                self.db.update_order(order)
                messagebox.showinfo("Erfolg", "Die Bestellung wurde aktualisiert.", parent=self)
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Bestellnummer vergeben",
                f"Die Bestellnummer '{order_number}' existiert bereits.",
                parent=self,
            )
            return
        except ValueError as stock_error:
            messagebox.showerror("Bestandsfehler", str(stock_error), parent=self)
            return

        self.on_saved()
        self.destroy()


class OrderView(ctk.CTkFrame):
    """Screen for viewing, searching, creating, editing, and deleting orders."""

    def __init__(self, master: ctk.CTkBaseClass, db: DatabaseManager) -> None:
        super().__init__(master, fg_color=THEME_COLORS["workspace_bg"])
        self.db = db
        self.selected_order_id: Optional[int] = None

        self._build_layout()
        self.refresh()

    def _build_layout(self) -> None:
        """Create header, search bar, orders table, and order detail preview panel."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))

        ctk.CTkLabel(
            header,
            text="Bestellverwaltung",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(side="left")

        new_button = ctk.CTkButton(
            header,
            text="+ Neue Bestellung",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._open_create_dialog,
        )
        new_button.pack(side="right")

        self.search_bar = SearchBar(
            self,
            placeholder="Bestellungen suchen (Bestellnummer, Kunde, Status, Datum)...",
            on_search=self._load_orders,
        )
        self.search_bar.pack(fill="x", padx=24, pady=(0, 14))

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        self.orders_table = DataTable(
            content,
            columns=[
                ("number", "Bestellnr.", 90, "w"),
                ("date", "Datum", 95, "w"),
                ("customer", "Kunde", 170, "w"),
                ("positions", "Positionen", 85, "e"),
                ("status", "Status", 120, "w"),
                ("total", "Gesamtpreis", 110, "e"),
            ],
            on_select=self._on_order_selected,
            on_double_click=lambda _id: self._open_edit_dialog(),
        )
        self.orders_table.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        detail_card = ctk.CTkFrame(
            content,
            fg_color=THEME_COLORS["card_bg"],
            border_color=THEME_COLORS["card_border"],
            border_width=1,
            corner_radius=12,
        )
        detail_card.grid(row=0, column=1, sticky="nsew")

        self.detail_title = ctk.CTkLabel(
            detail_card,
            text="Bestelldetails",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        )
        self.detail_title.pack(fill="x", padx=18, pady=(16, 4))

        self.detail_meta = ctk.CTkLabel(
            detail_card,
            text="Wählen Sie eine Bestellung aus der Tabelle aus.",
            font=ctk.CTkFont(size=12),
            text_color=THEME_COLORS["text_muted"],
            anchor="w",
            justify="left",
        )
        self.detail_meta.pack(fill="x", padx=18, pady=(0, 10))

        self.items_table = DataTable(
            detail_card,
            columns=[
                ("article", "Artikel", 160, "w"),
                ("qty", "Menge", 55, "e"),
                ("subtotal", "Summe", 90, "e"),
            ],
            height=9,
        )
        self.items_table.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.detail_total = ctk.CTkLabel(
            detail_card,
            text="Gesamtpreis: -",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="e",
        )
        self.detail_total.pack(fill="x", padx=18, pady=(0, 12))

        action_row = ctk.CTkFrame(detail_card, fg_color="transparent")
        action_row.pack(fill="x", padx=18, pady=(0, 18))

        self.edit_button = ctk.CTkButton(
            action_row,
            text="Bestellung bearbeiten",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            state="disabled",
            command=self._open_edit_dialog,
        )
        self.edit_button.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.delete_button = ctk.CTkButton(
            action_row,
            text="Löschen",
            width=100,
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["danger"],
            hover_color=THEME_COLORS["danger_hover"],
            state="disabled",
            command=self._delete_order,
        )
        self.delete_button.pack(side="left")

    def refresh(self) -> None:
        """Reload all orders and clear stale detail selection if needed."""
        self._load_orders(self.search_bar.get_query())
        if self.selected_order_id is not None:
            self._on_order_selected(self.selected_order_id)

    def _load_orders(self, search_term: str) -> None:
        """Fetch orders from SQLite and display them in the main table."""
        orders = self.db.get_all_orders(search_term)
        rows = [
            (
                order.order_id,
                (
                    order.order_number,
                    order.order_date,
                    order.customer_name,
                    str(len(order.items)),
                    order.status,
                    format_currency(order.total_price),
                ),
                "",
            )
            for order in orders
        ]
        self.orders_table.set_rows(rows)

    def _on_order_selected(self, order_id: Optional[int]) -> None:
        """Display the line items and summary of the selected order."""
        if order_id is None:
            return
        order = self.db.get_order_by_id(order_id)
        if order is None:
            self._clear_details()
            return

        self.selected_order_id = order.order_id
        self.detail_title.configure(text=f"Bestellung {order.order_number}")
        self.detail_meta.configure(
            text=f"Kunde: {order.customer_name}\nDatum: {order.order_date}  |  Status: {order.status}"
        )
        item_rows = [
            (
                item.item_id if item.item_id is not None else index,
                (
                    f"{item.article_number} {item.article_name}",
                    str(item.quantity),
                    format_currency(item.calculate_subtotal()),
                ),
                "",
            )
            for index, item in enumerate(order.items)
        ]
        self.items_table.set_rows(item_rows)
        self.detail_total.configure(text=f"Gesamtpreis: {format_currency(order.total_price)}")
        self.edit_button.configure(state="normal")
        self.delete_button.configure(state="normal")

    def _clear_details(self) -> None:
        """Reset the detail preview panel."""
        self.selected_order_id = None
        self.detail_title.configure(text="Bestelldetails")
        self.detail_meta.configure(text="Wählen Sie eine Bestellung aus der Tabelle aus.")
        self.items_table.set_rows([])
        self.detail_total.configure(text="Gesamtpreis: -")
        self.edit_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")

    def _open_create_dialog(self) -> None:
        """Open the modal dialog to create a new order."""
        if not self.db.get_all_customers():
            messagebox.showwarning(
                "Keine Kunden", "Bitte legen Sie zuerst mindestens einen Kunden an."
            )
            return
        if not self.db.get_all_articles():
            messagebox.showwarning(
                "Keine Artikel", "Bitte legen Sie zuerst mindestens einen Artikel an."
            )
            return

        OrderEditorDialog(self, self.db, on_saved=self.refresh)

    def _open_edit_dialog(self) -> None:
        """Open the modal dialog to edit the currently selected order."""
        if self.selected_order_id is None:
            return
        order = self.db.get_order_by_id(self.selected_order_id)
        if order is None:
            return
        OrderEditorDialog(self, self.db, on_saved=self.refresh, existing_order=order)

    def _delete_order(self) -> None:
        """Confirm and delete the currently selected order."""
        if self.selected_order_id is None:
            return
        order = self.db.get_order_by_id(self.selected_order_id)
        if order is None:
            return

        confirmed = messagebox.askyesno(
            "Löschen bestätigen",
            f"Möchten Sie die Bestellung '{order.order_number}' wirklich löschen?\n"
            "Der Lagerbestand nicht stornierter Positionen wird automatisch zurückgebucht.",
        )
        if not confirmed:
            return

        self.db.delete_order(self.selected_order_id)
        messagebox.showinfo("Gelöscht", "Die Bestellung wurde gelöscht.")
        self._clear_details()
        self.refresh()
