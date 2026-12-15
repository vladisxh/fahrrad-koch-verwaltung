"""Domain models for the Fahrrad Koch GmbH management application."""

from typing import Optional


class Customer:
    """Represents a customer of Fahrrad Koch GmbH."""

    def __init__(
        self,
        customer_number: str,
        first_name: str,
        last_name: str,
        address: str,
        email: str,
        phone: str,
        customer_id: Optional[int] = None,
    ) -> None:
        self.customer_id = customer_id
        self.customer_number = customer_number
        self.first_name = first_name
        self.last_name = last_name
        self.address = address
        self.email = email
        self.phone = phone

    def get_full_name(self) -> str:
        """Return the customer's full name."""
        return f"{self.first_name} {self.last_name}".strip()

    def get_display_label(self) -> str:
        """Return a readable label for dropdown menus."""
        return f"{self.customer_number} - {self.get_full_name()}"


class Article:
    """Represents a product or spare part in the shop inventory."""

    def __init__(
        self,
        article_number: str,
        name: str,
        description: str,
        unit_price: float,
        stock: int,
        article_id: Optional[int] = None,
    ) -> None:
        self.article_id = article_id
        self.article_number = article_number
        self.name = name
        self.description = description
        self.unit_price = unit_price
        self.stock = stock

    def is_low_stock(self, threshold: int = 5) -> bool:
        """Return True if stock is at or below the given warning threshold."""
        return self.stock <= threshold

    def get_display_label(self) -> str:
        """Return a readable label including price and current stock."""
        formatted_price = f"{self.unit_price:.2f}".replace(".", ",")
        return f"{self.article_number} - {self.name} ({formatted_price} EUR | Bestand: {self.stock})"


class OrderItem:
    """Represents a single article line item within a customer order."""

    def __init__(
        self,
        article_id: int,
        quantity: int,
        unit_price: float,
        article_number: str = "",
        article_name: str = "",
        item_id: Optional[int] = None,
        order_id: Optional[int] = None,
    ) -> None:
        self.item_id = item_id
        self.order_id = order_id
        self.article_id = article_id
        self.article_number = article_number
        self.article_name = article_name
        self.quantity = quantity
        self.unit_price = unit_price

    def calculate_subtotal(self) -> float:
        """Calculate the total price for this order line."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """Represents a customer order containing one or more order items."""

    def __init__(
        self,
        order_number: str,
        customer_id: int,
        order_date: str,
        status: str = "Offen",
        customer_name: str = "",
        items: Optional[list[OrderItem]] = None,
        total_price: float = 0.0,
        order_id: Optional[int] = None,
    ) -> None:
        self.order_id = order_id
        self.order_number = order_number
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.order_date = order_date
        self.status = status
        self.items: list[OrderItem] = items if items is not None else []
        self.total_price = total_price if items is None else self.calculate_total()

    def add_item(self, new_item: OrderItem) -> None:
        """Add an item or increase quantity if the same article already exists."""
        for existing_item in self.items:
            if existing_item.article_id == new_item.article_id:
                existing_item.quantity += new_item.quantity
                self.total_price = self.calculate_total()
                return
        self.items.append(new_item)
        self.total_price = self.calculate_total()

    def calculate_total(self) -> float:
        """Calculate and store the total price across all order items."""
        total = 0.0
        for item in self.items:
            total += item.calculate_subtotal()
        self.total_price = round(total, 2)
        return self.total_price
