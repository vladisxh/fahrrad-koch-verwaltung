"""Customer management view for adding, searching, editing, and deleting customers."""

import sqlite3
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from database import DatabaseManager
from models import Customer
from ui.components import DataTable, FormField, SearchBar, THEME_COLORS
from validators import validate_customer_fields


class CustomerView(ctk.CTkFrame):
    """Screen for managing Fahrrad Koch GmbH customers."""

    def __init__(self, master: ctk.CTkBaseClass, db: DatabaseManager) -> None:
        super().__init__(master, fg_color=THEME_COLORS["workspace_bg"])
        self.db = db
        self.selected_customer_id: Optional[int] = None

        self._build_layout()
        self.refresh()

    def _build_layout(self) -> None:
        """Create header, search bar, customer table, and detail editor form."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 12))

        ctk.CTkLabel(
            header,
            text="Kundenverwaltung",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        ).pack(side="left")

        new_button = ctk.CTkButton(
            header,
            text="+ Neuer Kunde",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._prepare_new_customer,
        )
        new_button.pack(side="right")

        self.search_bar = SearchBar(
            self,
            placeholder="Kunden suchen (Kundennummer, Name, E-Mail, Anschrift)...",
            on_search=self._load_customers,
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
                ("number", "Kundennr.", 90, "w"),
                ("name", "Name", 150, "w"),
                ("address", "Anschrift", 200, "w"),
                ("email", "E-Mail", 170, "w"),
                ("phone", "Telefon", 110, "w"),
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
            text="Neuen Kunden anlegen",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=THEME_COLORS["text_primary"],
            anchor="w",
        )
        self.form_title.pack(fill="x", padx=18, pady=(16, 10))

        fields_container = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_container.pack(fill="both", expand=True, padx=18)

        self.number_field = FormField(fields_container, "Kundennummer *", "z. B. K-1001")
        self.number_field.pack(fill="x", pady=(0, 8))

        self.first_name_field = FormField(fields_container, "Vorname *", "z. B. Anna")
        self.first_name_field.pack(fill="x", pady=(0, 8))

        self.last_name_field = FormField(fields_container, "Nachname *", "z. B. Schmidt")
        self.last_name_field.pack(fill="x", pady=(0, 8))

        self.address_field = FormField(fields_container, "Anschrift *", "Straße, PLZ Ort")
        self.address_field.pack(fill="x", pady=(0, 8))

        self.email_field = FormField(fields_container, "E-Mail-Adresse *", "name@beispiel.de")
        self.email_field.pack(fill="x", pady=(0, 8))

        self.phone_field = FormField(fields_container, "Telefonnummer *", "z. B. 09132 123456")
        self.phone_field.pack(fill="x", pady=(0, 12))

        button_row = ctk.CTkFrame(form_card, fg_color="transparent")
        button_row.pack(fill="x", padx=18, pady=(0, 18))

        save_button = ctk.CTkButton(
            button_row,
            text="Speichern",
            height=36,
            corner_radius=8,
            fg_color=THEME_COLORS["primary"],
            hover_color=THEME_COLORS["primary_hover"],
            command=self._save_customer,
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
            command=self._delete_customer,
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
            command=self._prepare_new_customer,
        )
        clear_button.pack(side="left")

    def refresh(self) -> None:
        """Reload the customer list using the current search query."""
        self._load_customers(self.search_bar.get_query())
        if self.selected_customer_id is None and not self.number_field.get_value():
            self.number_field.set_value(self.db.generate_next_number("customer"))

    def _load_customers(self, search_term: str) -> None:
        """Fetch customers from SQLite and display them in the table."""
        customers = self.db.get_all_customers(search_term)
        rows = [
            (
                customer.customer_id,
                (
                    customer.customer_number,
                    customer.get_full_name(),
                    customer.address,
                    customer.email,
                    customer.phone,
                ),
                "",
            )
            for customer in customers
        ]
        self.table.set_rows(rows)

    def _on_row_selected(self, customer_id: Optional[int]) -> None:
        """Load the selected customer into the editor form."""
        if customer_id is None:
            return
        customer = self.db.get_customer_by_id(customer_id)
        if customer is None:
            return

        self.selected_customer_id = customer.customer_id
        self.form_title.configure(text=f"Kunde bearbeiten ({customer.customer_number})")
        self.number_field.set_value(customer.customer_number)
        self.first_name_field.set_value(customer.first_name)
        self.last_name_field.set_value(customer.last_name)
        self.address_field.set_value(customer.address)
        self.email_field.set_value(customer.email)
        self.phone_field.set_value(customer.phone)
        self.delete_button.configure(state="normal")

    def _prepare_new_customer(self) -> None:
        """Reset the form for creating a new customer."""
        self.selected_customer_id = None
        self.form_title.configure(text="Neuen Kunden anlegen")
        self.number_field.set_value(self.db.generate_next_number("customer"))
        self.first_name_field.clear()
        self.last_name_field.clear()
        self.address_field.clear()
        self.email_field.clear()
        self.phone_field.clear()
        self.delete_button.configure(state="disabled")

    def _save_customer(self) -> None:
        """Validate form fields and insert or update the customer record."""
        customer_number = self.number_field.get_value()
        first_name = self.first_name_field.get_value()
        last_name = self.last_name_field.get_value()
        address = self.address_field.get_value()
        email = self.email_field.get_value()
        phone = self.phone_field.get_value()

        is_valid, error_message = validate_customer_fields(
            customer_number, first_name, last_name, address, email, phone
        )
        if not is_valid:
            messagebox.showerror("Ungültige Eingabe", error_message)
            return

        customer = Customer(
            customer_id=self.selected_customer_id,
            customer_number=customer_number,
            first_name=first_name,
            last_name=last_name,
            address=address,
            email=email,
            phone=phone,
        )

        try:
            if self.selected_customer_id is None:
                self.db.add_customer(customer)
                messagebox.showinfo("Erfolg", "Der Kunde wurde erfolgreich angelegt.")
            else:
                self.db.update_customer(customer)
                messagebox.showinfo("Erfolg", "Die Kundendaten wurden aktualisiert.")
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Kundennummer vergeben",
                f"Die Kundennummer '{customer_number}' existiert bereits. "
                "Bitte wählen Sie eine andere Nummer.",
            )
            return

        self._prepare_new_customer()
        self._load_customers(self.search_bar.get_query())

    def _delete_customer(self) -> None:
        """Confirm and delete the currently selected customer."""
        if self.selected_customer_id is None:
            return

        if self.db.customer_has_orders(self.selected_customer_id):
            messagebox.showwarning(
                "Löschen nicht möglich",
                "Dieser Kunde hat noch bestehende Bestellungen und kann nicht gelöscht werden.\n"
                "Bitte löschen Sie zuerst die zugehörigen Bestellungen.",
            )
            return

        full_name = f"{self.first_name_field.get_value()} {self.last_name_field.get_value()}".strip()
        confirmed = messagebox.askyesno(
            "Löschen bestätigen",
            f"Möchten Sie den Kunden '{full_name}' wirklich unwiderruflich löschen?",
        )
        if not confirmed:
            return

        self.db.delete_customer(self.selected_customer_id)
        messagebox.showinfo("Gelöscht", "Der Kunde wurde gelöscht.")
        self._prepare_new_customer()
        self._load_customers(self.search_bar.get_query())
