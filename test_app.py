"""Unit tests for models, validators, database operations, and stock logic."""

import os
import tempfile
import unittest

from database import DatabaseManager
from models import Article, Customer, Order, OrderItem
from seed_data import seed_sample_data
from validators import (
    format_currency,
    validate_article_fields,
    validate_customer_fields,
    validate_date_iso,
)


class TestShopApplication(unittest.TestCase):
    """Tests core functionality without launching the GUI."""

    def setUp(self) -> None:
        self.temp_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.temp_file.close()
        self.db = DatabaseManager(self.temp_file.name)
        seed_sample_data(self.db)

    def tearDown(self) -> None:
        self.db.close()
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

    def test_seed_data_loaded(self) -> None:
        """Sample data should populate customers, articles, and orders once."""
        seed_sample_data(self.db)  # Calling twice must not duplicate rows
        self.assertEqual(len(self.db.get_all_customers()), 5)
        self.assertEqual(len(self.db.get_all_articles()), 8)
        self.assertEqual(len(self.db.get_all_orders()), 4)

    def test_customer_crud_and_search(self) -> None:
        """Customers can be created, searched, updated, and deleted."""
        customer = Customer(
            customer_number="K-9999",
            first_name="Max",
            last_name="Mustermann",
            address="Teststraße 1, 91074 Herzogenaurach",
            email="max@beispiel.de",
            phone="09132 99999",
        )
        customer_id = self.db.add_customer(customer)
        found = self.db.get_all_customers("Mustermann")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].customer_id, customer_id)

        found[0].last_name = "Musterfrau"
        self.db.update_customer(found[0])
        updated = self.db.get_customer_by_id(customer_id)
        self.assertIsNotNone(updated)
        self.assertEqual(updated.last_name, "Musterfrau")

        self.db.delete_customer(customer_id)
        self.assertIsNone(self.db.get_customer_by_id(customer_id))

    def test_order_stock_management_and_total_calculation(self) -> None:
        """Orders calculate totals automatically and adjust article stock safely."""
        customer = self.db.get_all_customers()[0]
        article = self.db.get_all_articles("Cityrad")[0]
        initial_stock = article.stock

        order = Order(
            order_number="B-9001",
            customer_id=customer.customer_id,
            order_date="2026-12-15",
            status="Offen",
            items=[
                OrderItem(
                    article_id=article.article_id,
                    quantity=2,
                    unit_price=article.unit_price,
                )
            ],
        )
        order_id = self.db.create_order(order)
        created = self.db.get_order_by_id(order_id)
        self.assertIsNotNone(created)
        self.assertAlmostEqual(created.total_price, round(article.unit_price * 2, 2))
        self.assertEqual(self.db.get_article_by_id(article.article_id).stock, initial_stock - 2)

        # Updating quantity from 2 to 1 restores 1 unit to stock
        created.items[0].quantity = 1
        self.db.update_order(created)
        self.assertEqual(self.db.get_article_by_id(article.article_id).stock, initial_stock - 1)

        # Deleting the order restores the remaining unit
        self.db.delete_order(order_id)
        self.assertEqual(self.db.get_article_by_id(article.article_id).stock, initial_stock)

    def test_insufficient_stock_raises_value_error(self) -> None:
        """Creating an order exceeding stock should fail without changing stock."""
        customer = self.db.get_all_customers()[0]
        article = self.db.get_all_articles()[0]
        initial_stock = article.stock

        bad_order = Order(
            order_number="B-9002",
            customer_id=customer.customer_id,
            order_date="2026-12-15",
            status="Offen",
            items=[
                OrderItem(
                    article_id=article.article_id,
                    quantity=initial_stock + 50,
                    unit_price=article.unit_price,
                )
            ],
        )
        with self.assertRaises(ValueError):
            self.db.create_order(bad_order)
        self.assertEqual(self.db.get_article_by_id(article.article_id).stock, initial_stock)

    def test_validators_and_formatting(self) -> None:
        """Validation helpers reject bad inputs and format currency cleanly."""
        self.assertTrue(
            validate_customer_fields("K-1", "Max", "Test", "Weg 1", "max@test.de", "09132 12345")[0]
        )
        self.assertFalse(
            validate_customer_fields("K-1", "Max", "Test", "Weg 1", "ungueltig", "09132 12345")[0]
        )
        self.assertTrue(validate_article_fields("A-1", "Helm", "49,90", "5")[0])
        self.assertFalse(validate_article_fields("A-1", "Helm", "-5", "5")[0])
        self.assertTrue(validate_date_iso("2026-12-15")[0])
        self.assertFalse(validate_date_iso("15.12.2026")[0])
        self.assertEqual(format_currency(1299.5), "1.299,50 €")


if __name__ == "__main__":
    unittest.main()
