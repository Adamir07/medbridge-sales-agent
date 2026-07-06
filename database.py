import sqlite3
import random
import logging
from typing import List, Dict, Any, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class InventoryDatabase:
    """Handles connections and queries to the SQLite vehicle inventory."""

    def __init__(self, db_path: str = "inventory.db"):
        self.db_path = db_path
        self._initialize_db()

    def _initialize_db(self) -> None:
        """Initializes the database schema and seeds it if empty."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS vehicles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        make TEXT COLLATE NOCASE,
                        model TEXT COLLATE NOCASE,
                        price REAL,
                        year INTEGER,
                        color TEXT COLLATE NOCASE
                    )
                """)
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_make ON vehicles(make)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_model ON vehicles(model)")
                
                # Check if empty, seed if necessary
                cursor.execute("SELECT COUNT(*) FROM vehicles")
                if cursor.fetchone()[0] == 0:
                    self._seed_dummy_data(conn)
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    def _seed_dummy_data(self, conn: sqlite3.Connection) -> None:
        """Seeds the database with a simulated subset of Craigslist vehicles."""
        logger.info("Seeding dummy vehicle inventory...")
        makes_models = {
            "Honda": ["Civic", "Accord", "CR-V", "Pilot"],
            "Toyota": ["Camry", "Corolla", "RAV4", "Highlander", "Tacoma"],
            "Ford": ["F-150", "Mustang", "Explorer", "Escape"],
            "Chevrolet": ["Silverado", "Malibu", "Equinox", "Tahoe"],
            "BMW": ["3 Series", "5 Series", "X3", "X5"]
        }
        colors = ["Red", "Blue", "Black", "White", "Silver", "Gray"]
        
        vehicles = []
        for _ in range(200):
            make = random.choice(list(makes_models.keys()))
            model = random.choice(makes_models[make])
            price = round(random.uniform(5000, 55000), 2)
            year = random.randint(2010, 2024)
            color = random.choice(colors)
            vehicles.append((make, model, price, year, color))
            
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT INTO vehicles (make, model, price, year, color) VALUES (?, ?, ?, ?, ?)",
            vehicles
        )
        conn.commit()
        logger.info(f"Seeded 200 vehicles successfully.")

    def search(self, 
               make: Optional[str] = None, 
               model: Optional[str] = None, 
               max_price: Optional[float] = None, 
               year: Optional[int] = None, 
               color: Optional[str] = None) -> List[Dict[str, Any]]:
        """Queries the inventory based on provided parameters."""
        query = "SELECT make, model, price, year, color FROM vehicles WHERE 1=1"
        params = []

        if make:
            query += " AND make LIKE ?"
            params.append(f"%{make}%")
        if model:
            query += " AND model LIKE ?"
            params.append(f"%{model}%")
        if max_price is not None:
            query += " AND price <= ?"
            params.append(max_price)
        if year is not None:
            query += " AND year = ?"
            params.append(year)
        if color:
            query += " AND color LIKE ?"
            params.append(f"%{color}%")

        query += " LIMIT 20" # Limit results to avoid massive JSON payloads

        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(query, params)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database query failed: {e}")
            raise
