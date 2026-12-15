"""Initial sample data for testing the Fahrrad Koch GmbH application."""

from database import DatabaseManager
from models import Article, Customer, Order, OrderItem


def seed_sample_data(db: DatabaseManager) -> None:
    """Populate the database with realistic sample records if it is currently empty."""
    has_customers = len(db.get_all_customers()) > 0
    has_articles = len(db.get_all_articles()) > 0
    has_orders = len(db.get_all_orders()) > 0
    if has_customers or has_articles or has_orders:
        return

    sample_customers = [
        Customer(
            customer_number="K-1001",
            first_name="Anna",
            last_name="Schmidt",
            address="Hauptstraße 14, 91074 Herzogenaurach",
            email="anna.schmidt@beispiel.de",
            phone="09132 458910",
        ),
        Customer(
            customer_number="K-1002",
            first_name="Lukas",
            last_name="Weber",
            address="Erlanger Weg 7, 91056 Erlangen",
            email="lukas.weber@beispiel.de",
            phone="09131 882340",
        ),
        Customer(
            customer_number="K-1003",
            first_name="Mia",
            last_name="Hoffmann",
            address="Bahnhofstraße 29, 90402 Nürnberg",
            email="mia.hoffmann@beispiel.de",
            phone="0911 334120",
        ),
        Customer(
            customer_number="K-1004",
            first_name="Jonas",
            last_name="Becker",
            address="Aurachgasse 3, 91074 Herzogenaurach",
            email="jonas.becker@beispiel.de",
            phone="0171 6549821",
        ),
        Customer(
            customer_number="K-1005",
            first_name="Laura",
            last_name="Fischer",
            address="Marktplatz 11, 90762 Fürth",
            email="laura.fischer@beispiel.de",
            phone="0911 781239",
        ),
    ]

    customer_ids: list[int] = []
    for customer in sample_customers:
        customer_ids.append(db.add_customer(customer))

    sample_articles = [
        Article(
            article_number="A-1001",
            name="E-Bike Trekking Pro 28 Zoll",
            description="Bosch Performance Line Motor, 625 Wh Akku, hydraulische Scheibenbremsen",
            unit_price=2899.00,
            stock=6,
        ),
        Article(
            article_number="A-1002",
            name="Mountainbike Trail X 29 Zoll",
            description="Aluminium-Hardtail, 12-Gang Schaltung, Federgabel 120 mm",
            unit_price=1149.00,
            stock=8,
        ),
        Article(
            article_number="A-1003",
            name="Cityrad Classic 28 Zoll",
            description="Tiefeinsteiger mit 8-Gang Nabenschaltung und Nabendynamo",
            unit_price=699.00,
            stock=10,
        ),
        Article(
            article_number="A-1004",
            name="Fahrradhelm AeroSafe M",
            description="Leichter In-Mold-Helm mit LED-Rücklicht, Größe M (54-58 cm)",
            unit_price=79.90,
            stock=15,
        ),
        Article(
            article_number="A-1005",
            name="Bügelschloss Titan Guard",
            description="Sicherheitslevel 15, gehärteter Spezialstahl inkl. Halterung",
            unit_price=64.95,
            stock=5,
        ),
        Article(
            article_number="A-1006",
            name="LED-Lichtset Vision USB",
            description="StVZO-zugelassenes Front- und Rücklicht, 60 Lux, per USB ladbar",
            unit_price=39.90,
            stock=18,
        ),
        Article(
            article_number="A-1007",
            name="Hydraulik-Bremsbeläge Set",
            description="Organische Scheibenbremsbeläge für gängige Bremssysteme",
            unit_price=18.50,
            stock=4,
        ),
        Article(
            article_number="A-1008",
            name="Gepäckträgertasche Tour 22L",
            description="Wasserdichte Fahrradtasche mit Schnellverschluss-System",
            unit_price=54.00,
            stock=12,
        ),
    ]

    articles_by_index: list[Article] = []
    for article in sample_articles:
        article.article_id = db.add_article(article)
        articles_by_index.append(article)

    sample_orders = [
        Order(
            order_number="B-1001",
            customer_id=customer_ids[0],
            order_date="2026-12-02",
            status="Abgeschlossen",
            items=[
                OrderItem(
                    article_id=articles_by_index[0].article_id,
                    quantity=1,
                    unit_price=articles_by_index[0].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[3].article_id,
                    quantity=1,
                    unit_price=articles_by_index[3].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[4].article_id,
                    quantity=1,
                    unit_price=articles_by_index[4].unit_price,
                ),
            ],
        ),
        Order(
            order_number="B-1002",
            customer_id=customer_ids[1],
            order_date="2026-12-08",
            status="In Bearbeitung",
            items=[
                OrderItem(
                    article_id=articles_by_index[1].article_id,
                    quantity=1,
                    unit_price=articles_by_index[1].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[5].article_id,
                    quantity=2,
                    unit_price=articles_by_index[5].unit_price,
                ),
            ],
        ),
        Order(
            order_number="B-1003",
            customer_id=customer_ids[2],
            order_date="2026-12-12",
            status="Offen",
            items=[
                OrderItem(
                    article_id=articles_by_index[2].article_id,
                    quantity=1,
                    unit_price=articles_by_index[2].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[7].article_id,
                    quantity=2,
                    unit_price=articles_by_index[7].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[6].article_id,
                    quantity=2,
                    unit_price=articles_by_index[6].unit_price,
                ),
            ],
        ),
        Order(
            order_number="B-1004",
            customer_id=customer_ids[3],
            order_date="2026-12-14",
            status="Offen",
            items=[
                OrderItem(
                    article_id=articles_by_index[3].article_id,
                    quantity=2,
                    unit_price=articles_by_index[3].unit_price,
                ),
                OrderItem(
                    article_id=articles_by_index[4].article_id,
                    quantity=1,
                    unit_price=articles_by_index[4].unit_price,
                ),
            ],
        ),
    ]

    for order in sample_orders:
        db.create_order(order)
