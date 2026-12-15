"""SQLite database manager for customers, articles, orders, and dashboard metrics."""

import sqlite3
from typing import Optional

from models import Article, Customer, Order, OrderItem


CANCELLED_STATUS = "Storniert"

NUMBER_CONFIG: dict[str, tuple[str, str, str]] = {
    "customer": ("customers", "customer_number", "K"),
    "article": ("articles", "article_number", "A"),
    "order": ("orders", "order_number", "B"),
}


class DatabaseManager:
    """Handles all SQLite connections, schema setup, and CRUD operations."""

    def __init__(self, db_path: str = "fahrrad_koch.db") -> None:
        self.db_path = db_path
        self.connection = sqlite3.connect(self.db_path)
        self.connection.execute("PRAGMA foreign_keys = ON;")
        self.create_tables()

    def close(self) -> None:
        """Close the database connection."""
        self.connection.close()

    def create_tables(self) -> None:
        """Create required database tables with primary and foreign keys."""
        with self.connection:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_number TEXT NOT NULL UNIQUE,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    address TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT NOT NULL
                );
                """
            )
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    article_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    article_number TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    unit_price REAL NOT NULL,
                    stock INTEGER NOT NULL
                );
                """
            )
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_number TEXT NOT NULL UNIQUE,
                    customer_id INTEGER NOT NULL,
                    order_date TEXT NOT NULL,
                    status TEXT NOT NULL,
                    total_price REAL NOT NULL,
                    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
                );
                """
            )
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS order_items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    article_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders (order_id) ON DELETE CASCADE,
                    FOREIGN KEY (article_id) REFERENCES articles (article_id)
                );
                """
            )

    def generate_next_number(self, entity_type: str) -> str:
        """Generate the next unique business number (e.g. K-1001, A-1001, B-1001)."""
        table_name, column_name, prefix = NUMBER_CONFIG[entity_type]
        cursor = self.connection.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        counter = cursor.fetchone()[0] + 1001

        while True:
            candidate = f"{prefix}-{counter}"
            cursor.execute(
                f"SELECT 1 FROM {table_name} WHERE {column_name} = ?;",
                (candidate,),
            )
            if cursor.fetchone() is None:
                return candidate
            counter += 1

    # ------------------------------------------------------------------
    # Customer CRUD
    # ------------------------------------------------------------------

    def add_customer(self, customer: Customer) -> int:
        """Insert a new customer and return its generated primary key."""
        with self.connection:
            cursor = self.connection.execute(
                """
                INSERT INTO customers (
                    customer_number, first_name, last_name, address, email, phone
                )
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    customer.customer_number,
                    customer.first_name,
                    customer.last_name,
                    customer.address,
                    customer.email,
                    customer.phone,
                ),
            )
            return int(cursor.lastrowid)

    def get_all_customers(self, search_term: str = "") -> list[Customer]:
        """Fetch all customers or filter them by a search term."""
        cursor = self.connection.cursor()
        cleaned = search_term.strip()
        if cleaned:
            pattern = f"%{cleaned}%"
            cursor.execute(
                """
                SELECT customer_id, customer_number, first_name, last_name, address, email, phone
                FROM customers
                WHERE customer_number LIKE ?
                   OR first_name LIKE ?
                   OR last_name LIKE ?
                   OR address LIKE ?
                   OR email LIKE ?
                   OR phone LIKE ?
                ORDER BY last_name, first_name;
                """,
                (pattern, pattern, pattern, pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT customer_id, customer_number, first_name, last_name, address, email, phone
                FROM customers
                ORDER BY last_name, first_name;
                """
            )

        customers: list[Customer] = []
        for row in cursor.fetchall():
            customers.append(self._row_to_customer(row))
        return customers

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """Fetch a single customer by primary key."""
        cursor = self.connection.execute(
            """
            SELECT customer_id, customer_number, first_name, last_name, address, email, phone
            FROM customers
            WHERE customer_id = ?;
            """,
            (customer_id,),
        )
        row = cursor.fetchone()
        return self._row_to_customer(row) if row else None

    def update_customer(self, customer: Customer) -> None:
        """Update an existing customer's fields."""
        with self.connection:
            self.connection.execute(
                """
                UPDATE customers
                SET customer_number = ?,
                    first_name = ?,
                    last_name = ?,
                    address = ?,
                    email = ?,
                    phone = ?
                WHERE customer_id = ?;
                """,
                (
                    customer.customer_number,
                    customer.first_name,
                    customer.last_name,
                    customer.address,
                    customer.email,
                    customer.phone,
                    customer.customer_id,
                ),
            )

    def customer_has_orders(self, customer_id: int) -> bool:
        """Check whether any orders reference this customer."""
        cursor = self.connection.execute(
            "SELECT 1 FROM orders WHERE customer_id = ? LIMIT 1;",
            (customer_id,),
        )
        return cursor.fetchone() is not None

    def delete_customer(self, customer_id: int) -> None:
        """Delete a customer by primary key."""
        with self.connection:
            self.connection.execute(
                "DELETE FROM customers WHERE customer_id = ?;",
                (customer_id,),
            )

    # ------------------------------------------------------------------
    # Article CRUD
    # ------------------------------------------------------------------

    def add_article(self, article: Article) -> int:
        """Insert a new article and return its generated primary key."""
        with self.connection:
            cursor = self.connection.execute(
                """
                INSERT INTO articles (
                    article_number, name, description, unit_price, stock
                )
                VALUES (?, ?, ?, ?, ?);
                """,
                (
                    article.article_number,
                    article.name,
                    article.description,
                    article.unit_price,
                    article.stock,
                ),
            )
            return int(cursor.lastrowid)

    def get_all_articles(self, search_term: str = "") -> list[Article]:
        """Fetch all articles or filter them by a search term."""
        cursor = self.connection.cursor()
        cleaned = search_term.strip()
        if cleaned:
            pattern = f"%{cleaned}%"
            cursor.execute(
                """
                SELECT article_id, article_number, name, description, unit_price, stock
                FROM articles
                WHERE article_number LIKE ?
                   OR name LIKE ?
                   OR description LIKE ?
                ORDER BY name;
                """,
                (pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT article_id, article_number, name, description, unit_price, stock
                FROM articles
                ORDER BY name;
                """
            )

        articles: list[Article] = []
        for row in cursor.fetchall():
            articles.append(self._row_to_article(row))
        return articles

    def get_article_by_id(self, article_id: int) -> Optional[Article]:
        """Fetch a single article by primary key."""
        cursor = self.connection.execute(
            """
            SELECT article_id, article_number, name, description, unit_price, stock
            FROM articles
            WHERE article_id = ?;
            """,
            (article_id,),
        )
        row = cursor.fetchone()
        return self._row_to_article(row) if row else None

    def update_article(self, article: Article) -> None:
        """Update an existing article's fields."""
        with self.connection:
            self.connection.execute(
                """
                UPDATE articles
                SET article_number = ?,
                    name = ?,
                    description = ?,
                    unit_price = ?,
                    stock = ?
                WHERE article_id = ?;
                """,
                (
                    article.article_number,
                    article.name,
                    article.description,
                    article.unit_price,
                    article.stock,
                    article.article_id,
                ),
            )

    def article_has_orders(self, article_id: int) -> bool:
        """Check whether any order items reference this article."""
        cursor = self.connection.execute(
            "SELECT 1 FROM order_items WHERE article_id = ? LIMIT 1;",
            (article_id,),
        )
        return cursor.fetchone() is not None

    def delete_article(self, article_id: int) -> None:
        """Delete an article by primary key."""
        with self.connection:
            self.connection.execute(
                "DELETE FROM articles WHERE article_id = ?;",
                (article_id,),
            )

    # ------------------------------------------------------------------
    # Order CRUD (with automatic stock management)
    # ------------------------------------------------------------------

    def get_order_items(self, order_id: int) -> list[OrderItem]:
        """Load all line items belonging to an order."""
        cursor = self.connection.execute(
            """
            SELECT oi.item_id, oi.order_id, oi.article_id, oi.quantity, oi.unit_price,
                   a.article_number, a.name
            FROM order_items AS oi
            JOIN articles AS a ON oi.article_id = a.article_id
            WHERE oi.order_id = ?
            ORDER BY oi.item_id;
            """,
            (order_id,),
        )
        items: list[OrderItem] = []
        for row in cursor.fetchall():
            items.append(
                OrderItem(
                    item_id=row[0],
                    order_id=row[1],
                    article_id=row[2],
                    quantity=row[3],
                    unit_price=row[4],
                    article_number=row[5],
                    article_name=row[6],
                )
            )
        return items

    def get_all_orders(self, search_term: str = "") -> list[Order]:
        """Fetch all orders with customer names and line items."""
        cursor = self.connection.cursor()
        cleaned = search_term.strip()
        base_query = """
            SELECT o.order_id, o.order_number, o.customer_id, o.order_date, o.status, o.total_price,
                   c.first_name || ' ' || c.last_name AS customer_name
            FROM orders AS o
            JOIN customers AS c ON o.customer_id = c.customer_id
        """
        if cleaned:
            pattern = f"%{cleaned}%"
            cursor.execute(
                base_query
                + """
                WHERE o.order_number LIKE ?
                   OR o.order_date LIKE ?
                   OR o.status LIKE ?
                   OR c.first_name LIKE ?
                   OR c.last_name LIKE ?
                   OR c.customer_number LIKE ?
                ORDER BY o.order_date DESC, o.order_id DESC;
                """,
                (pattern, pattern, pattern, pattern, pattern, pattern),
            )
        else:
            cursor.execute(base_query + " ORDER BY o.order_date DESC, o.order_id DESC;")

        orders: list[Order] = []
        for row in cursor.fetchall():
            order_id = row[0]
            items = self.get_order_items(order_id)
            orders.append(
                Order(
                    order_id=order_id,
                    order_number=row[1],
                    customer_id=row[2],
                    order_date=row[3],
                    status=row[4],
                    total_price=row[5],
                    customer_name=row[6],
                    items=items,
                )
            )
        return orders

    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """Fetch a single order including its customer name and items."""
        cursor = self.connection.execute(
            """
            SELECT o.order_id, o.order_number, o.customer_id, o.order_date, o.status, o.total_price,
                   c.first_name || ' ' || c.last_name AS customer_name
            FROM orders AS o
            JOIN customers AS c ON o.customer_id = c.customer_id
            WHERE o.order_id = ?;
            """,
            (order_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        items = self.get_order_items(order_id)
        return Order(
            order_id=row[0],
            order_number=row[1],
            customer_id=row[2],
            order_date=row[3],
            status=row[4],
            total_price=row[5],
            customer_name=row[6],
            items=items,
        )

    def create_order(self, order: Order) -> int:
        """Create a new order, save its items, and update article stock."""
        order.calculate_total()
        with self.connection:
            if order.status != CANCELLED_STATUS:
                self._validate_stock_for_items(order.items)

            cursor = self.connection.execute(
                """
                INSERT INTO orders (order_number, customer_id, order_date, status, total_price)
                VALUES (?, ?, ?, ?, ?);
                """,
                (
                    order.order_number,
                    order.customer_id,
                    order.order_date,
                    order.status,
                    order.total_price,
                ),
            )
            order_id = int(cursor.lastrowid)
            self._insert_order_items(order_id, order.items)

            if order.status != CANCELLED_STATUS:
                self._adjust_stock(order.items, direction=-1)

            return order_id

    def update_order(self, order: Order) -> None:
        """Update an order, replace its items, and adjust stock accordingly."""
        if order.order_id is None:
            raise ValueError("Bestell-ID fehlt für die Aktualisierung.")

        order.calculate_total()
        with self.connection:
            cursor = self.connection.execute(
                "SELECT status FROM orders WHERE order_id = ?;",
                (order.order_id,),
            )
            existing_row = cursor.fetchone()
            if existing_row is None:
                raise ValueError("Die ausgewählte Bestellung existiert nicht mehr.")

            previous_status = existing_row[0]
            previous_items = self.get_order_items(order.order_id)

            # Restore stock from previous items before checking the new items
            if previous_status != CANCELLED_STATUS:
                self._adjust_stock(previous_items, direction=1)

            if order.status != CANCELLED_STATUS:
                self._validate_stock_for_items(order.items)

            self.connection.execute(
                """
                UPDATE orders
                SET order_number = ?,
                    customer_id = ?,
                    order_date = ?,
                    status = ?,
                    total_price = ?
                WHERE order_id = ?;
                """,
                (
                    order.order_number,
                    order.customer_id,
                    order.order_date,
                    order.status,
                    order.total_price,
                    order.order_id,
                ),
            )
            self.connection.execute(
                "DELETE FROM order_items WHERE order_id = ?;",
                (order.order_id,),
            )
            self._insert_order_items(order.order_id, order.items)

            if order.status != CANCELLED_STATUS:
                self._adjust_stock(order.items, direction=-1)

    def delete_order(self, order_id: int) -> None:
        """Delete an order and restore article stock if it was not cancelled."""
        with self.connection:
            cursor = self.connection.execute(
                "SELECT status FROM orders WHERE order_id = ?;",
                (order_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return

            previous_status = row[0]
            if previous_status != CANCELLED_STATUS:
                items = self.get_order_items(order_id)
                self._adjust_stock(items, direction=1)

            self.connection.execute(
                "DELETE FROM orders WHERE order_id = ?;",
                (order_id,),
            )

    # ------------------------------------------------------------------
    # Dashboard summary
    # ------------------------------------------------------------------

    def get_dashboard_summary(self, low_stock_threshold: int = 5) -> dict:
        """Collect key business metrics, low-stock warnings, and recent orders."""
        cursor = self.connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM customers;")
        customer_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM articles;")
        article_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM orders;")
        order_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COALESCE(SUM(total_price), 0.0) FROM orders WHERE status != ?;",
            (CANCELLED_STATUS,),
        )
        total_revenue = float(cursor.fetchone()[0])

        cursor.execute(
            """
            SELECT article_id, article_number, name, description, unit_price, stock
            FROM articles
            WHERE stock <= ?
            ORDER BY stock ASC, name ASC;
            """,
            (low_stock_threshold,),
        )
        low_stock_articles = [self._row_to_article(row) for row in cursor.fetchall()]

        recent_orders = self.get_all_orders()[:6]

        return {
            "customer_count": customer_count,
            "article_count": article_count,
            "order_count": order_count,
            "total_revenue": round(total_revenue, 2),
            "low_stock_articles": low_stock_articles,
            "recent_orders": recent_orders,
        }

    # ------------------------------------------------------------------
    # Internal helper methods
    # ------------------------------------------------------------------

    def _validate_stock_for_items(self, items: list[OrderItem]) -> None:
        """Ensure sufficient stock exists for every item in an order."""
        for item in items:
            cursor = self.connection.execute(
                "SELECT name, stock FROM articles WHERE article_id = ?;",
                (item.article_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError("Ein ausgewählter Artikel existiert nicht mehr.")
            article_name, available_stock = row[0], row[1]
            if item.quantity > available_stock:
                raise ValueError(
                    f"Nicht genügend Lagerbestand für '{article_name}'. "
                    f"Verfügbar: {available_stock}, angefordert: {item.quantity}."
                )

    def _insert_order_items(self, order_id: int, items: list[OrderItem]) -> None:
        """Insert all line items for a given order."""
        for item in items:
            self.connection.execute(
                """
                INSERT INTO order_items (order_id, article_id, quantity, unit_price)
                VALUES (?, ?, ?, ?);
                """,
                (order_id, item.article_id, item.quantity, item.unit_price),
            )

    def _adjust_stock(self, items: list[OrderItem], direction: int) -> None:
        """Add (direction=1) or subtract (direction=-1) item quantities from stock."""
        for item in items:
            self.connection.execute(
                """
                UPDATE articles
                SET stock = stock + ?
                WHERE article_id = ?;
                """,
                (item.quantity * direction, item.article_id),
            )

    @staticmethod
    def _row_to_customer(row: tuple) -> Customer:
        """Convert a database tuple into a Customer object."""
        return Customer(
            customer_id=row[0],
            customer_number=row[1],
            first_name=row[2],
            last_name=row[3],
            address=row[4],
            email=row[5],
            phone=row[6],
        )

    @staticmethod
    def _row_to_article(row: tuple) -> Article:
        """Convert a database tuple into an Article object."""
        return Article(
            article_id=row[0],
            article_number=row[1],
            name=row[2],
            description=row[3],
            unit_price=row[4],
            stock=row[5],
        )
