import sqlite3

class LibraryManager:
    def __init__(self, database_name="library_catalog.db"):
        self.connection = sqlite3.connect(database_name)
        self.setup_schema()

    def setup_schema(self):
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    isbn INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    copies INTEGER DEFAULT 1,
                    price REAL
                )
            """)

    def insert_book(self, isbn, title, author, copies, price):
        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO books (isbn, title, author, copies, price) VALUES (?, ?, ?, ?, ?)",
                    (isbn, title, author, copies, price)
                )
            print("Book registered in catalog.")
        except sqlite3.IntegrityError:
            print(f"ISBN {isbn} is already registered.")

    def list_books(self):
        cursor = self.connection.execute("SELECT isbn, title, author, copies, price FROM books")
        records = cursor.fetchall()
        if not records:
            print("Catalog is currently empty.")
            return
        header = f"{'ISBN':<12} | {'Title':<22} | {'Author':<18} | {'Copies':<6} | {'Price':<8}"
        print("\n" + header)
        print("=" * len(header))
        for item in records:
            print(f"{item[0]:<12} | {item[1]:<22} | {item[2]:<18} | {item[3]:<6} | {item[4]:<8.2f}")

    def find_book(self, isbn):
        cursor = self.connection.execute("SELECT * FROM books WHERE isbn = ?", (isbn,))
        record = cursor.fetchone()
        if record:
            print(f"\nFound -> ISBN: {record[0]}, Title: {record[1]}, Author: {record[2]}, Copies: {record[3]}, Price: {record[4]}")
        else:
            print(f"No book matches ISBN {isbn}.")

    def modify_book(self, isbn, updates):
        if not updates:
            print("No changes provided.")
            return
        set_clause = ", ".join(f"{col} = ?" for col in updates.keys())
        params = list(updates.values()) + [isbn]
        with self.connection:
            cursor = self.connection.execute(f"UPDATE books SET {set_clause} WHERE isbn = ?", params)
        if cursor.rowcount > 0:
            print("Book details modified.")
        else:
            print(f"No book matches ISBN {isbn}.")

    def remove_book(self, isbn):
        with self.connection:
            cursor = self.connection.execute("DELETE FROM books WHERE isbn = ?", (isbn,))
        if cursor.rowcount > 0:
            print("Book removed from catalog.")
        else:
            print(f"No book matches ISBN {isbn}.")

    def shutdown(self):
        self.connection.close()


def read_number(label, num_type=int, allow_empty=False):
    while True:
        raw = input(label).strip()
        if allow_empty and raw == "":
            return None
        try:
            return num_type(raw)
        except ValueError:
            print("Invalid numeric input.")


def run_app():
    manager = LibraryManager()
    actions = {
        "1": "Register New Book",
        "2": "Display Catalog",
        "3": "Search by ISBN",
        "4": "Modify Book Info",
        "5": "Remove Book",
        "6": "Quit"
    }

    try:
        while True:
            print("\n=== Library Catalog System ===")
            for key, desc in actions.items():
                print(f"[{key}] {desc}")

            selection = input("Select option: ").strip()

            if selection == "1":
                isbn = read_number("ISBN (Numeric): ", int)
                title = input("Book Title: ").strip()
                author = input("Author Name: ").strip()
                copies = read_number("Available Copies: ", int)
                price = read_number("Book Price: ", float)
                manager.insert_book(isbn, title, author, copies, price)

            elif selection == "2":
                manager.list_books()

            elif selection == "3":
                isbn = read_number("Enter ISBN to lookup: ", int)
                manager.find_book(isbn)

            elif selection == "4":
                isbn = read_number("Enter ISBN to modify: ", int)
                updates = {}
                title = input("New Title (Enter to keep current): ").strip()
                if title:
                    updates["title"] = title
                author = input("New Author (Enter to keep current): ").strip()
                if author:
                    updates["author"] = author
                copies = read_number("New Copies (Enter to keep current): ", int, allow_empty=True)
                if copies is not None:
                    updates["copies"] = copies
                price = read_number("New Price (Enter to keep current): ", float, allow_empty=True)
                if price is not None:
                    updates["price"] = price
                manager.modify_book(isbn, updates)

            elif selection == "5":
                isbn = read_number("Enter ISBN to remove: ", int)
                manager.remove_book(isbn)

            elif selection == "6":
                print("Closing system.")
                break

            else:
                print("Option not recognized.")
    finally:
        manager.shutdown()


if __name__ == "__main__":
    run_app()