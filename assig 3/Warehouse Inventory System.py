import sqlite3
import pandas as pd

class InventorySystem:
    def __init__(self, db_path="warehouse_stock.db"):
        self.db_path = db_path
        self.table_name = "products"
        self.setup_database()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def setup_database(self):
        with self.connect() as conn:
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.table_name} (
                    item_code INTEGER PRIMARY KEY,
                    item_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    stock_qty INTEGER NOT NULL,
                    unit_price REAL NOT NULL
                )
            """)

    def insert_item(self):
        try:
            code = int(input("Item Code: "))
            name = input("Item Name: ").strip()
            category = input("Category: ").strip()
            qty = int(input("Stock Quantity: "))
            price = float(input("Unit Price: "))

            record = pd.DataFrame([{
                "item_code": code,
                "item_name": name,
                "category": category,
                "stock_qty": qty,
                "unit_price": price
            }])

            with self.connect() as conn:
                record.to_sql(self.table_name, conn, if_exists="append", index=False)
            print("Product saved to inventory.\n")
        except sqlite3.IntegrityError:
            print("Error: An item with this code already exists.\n")
        except ValueError:
            print("Error: Invalid input type entered.\n")

    def display_inventory(self):
        with self.connect() as conn:
            data = pd.read_sql_query(f"SELECT * FROM {self.table_name}", conn)

        if data.empty:
            print("Inventory is currently empty.\n")
        else:
            print("\n" + data.to_string(index=False) + "\n")

    def modify_item(self):
        try:
            code = int(input("Enter Item Code to modify: "))
            with self.connect() as conn:
                check = pd.read_sql_query(
                    f"SELECT 1 FROM {self.table_name} WHERE item_code = ?",
                    conn,
                    params=(code,)
                )
                if check.empty:
                    print("Item not found.\n")
                    return

                name = input("New Item Name: ").strip()
                category = input("New Category: ").strip()
                qty = int(input("New Stock Quantity: "))
                price = float(input("New Unit Price: "))

                conn.execute(
                    f"""UPDATE {self.table_name}
                        SET item_name = ?, category = ?, stock_qty = ?, unit_price = ?
                        WHERE item_code = ?""",
                    (name, category, qty, price, code)
                )
            print("Product details updated.\n")
        except ValueError:
            print("Error: Invalid input type entered.\n")

    def remove_item(self):
        try:
            code = int(input("Enter Item Code to remove: "))
            with self.connect() as conn:
                cursor = conn.execute(
                    f"DELETE FROM {self.table_name} WHERE item_code = ?",
                    (code,)
                )
                if cursor.rowcount == 0:
                    print("Item not found.\n")
                else:
                    print("Product removed from inventory.\n")
        except ValueError:
            print("Error: Invalid Item Code.\n")

    def run(self):
        actions = {
            "1": self.insert_item,
            "2": self.display_inventory,
            "3": self.modify_item,
            "4": self.remove_item
        }

        while True:
            print("=== Warehouse Inventory Manager ===")
            print("[1] Register New Product")
            print("[2] Show All Stock")
            print("[3] Edit Product Details")
            print("[4] Remove Product")
            print("[5] Quit")

            selection = input("Select option: ").strip()

            if selection == "5":
                print("Session closed.")
                break
            elif selection in actions:
                actions[selection]()
            else:
                print("Invalid option. Please enter 1-5.\n")

if __name__ == "__main__":
    app = InventorySystem()
    app.run()