"""Application entry point for Fahrrad Koch GmbH management software."""

import os

from database import DatabaseManager
from seed_data import seed_sample_data
from ui.app import BicycleShopApp


def main() -> None:
    """Initialize the database, load sample data if empty, and launch the GUI."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "fahrrad_koch.db")

    db = DatabaseManager(db_path)
    seed_sample_data(db)

    app = BicycleShopApp(db)
    app.mainloop()


if __name__ == "__main__":
    main()
