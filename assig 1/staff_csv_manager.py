import csv
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional


@dataclass
class StaffMember:
    emp_id: str
    name: str
    department: str
    salary: float


class StaffCSVRepository:
    HEADERS = ("emp_id", "name", "department", "salary")

    def __init__(self, filepath: str = "staff_records.csv") -> None:
        self.filepath = Path(filepath)
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        if not self.filepath.exists():
            with self.filepath.open(mode="w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=self.HEADERS)
                writer.writeheader()

    def _load_records(self) -> List[StaffMember]:
        records: List[StaffMember] = []
        with self.filepath.open(mode="r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                records.append(
                    StaffMember(
                        emp_id=row["emp_id"].strip(),
                        name=row["name"].strip(),
                        department=row["department"].strip(),
                        salary=float(row["salary"]),
                    )
                )
        return records

    def _save_records(self, records: List[StaffMember]) -> None:
        with self.filepath.open(mode="w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.HEADERS)
            writer.writeheader()
            for item in records:
                writer.writerow(asdict(item))

    def insert_staff(self, staff: StaffMember) -> bool:
        records = self._load_records()
        if any(r.emp_id == staff.emp_id for r in records):
            return False
        records.append(staff)
        self._save_records(records)
        return True

    def fetch_all(self) -> List[StaffMember]:
        return self._load_records()

    def find_by_id(self, emp_id: str) -> Optional[StaffMember]:
        target = emp_id.strip()
        return next((r for r in self._load_records() if r.emp_id == target), None)

    def modify_staff(
        self,
        emp_id: str,
        name: Optional[str] = None,
        department: Optional[str] = None,
        salary: Optional[float] = None,
    ) -> bool:
        records = self._load_records()
        updated = False
        for item in records:
            if item.emp_id == emp_id.strip():
                if name:
                    item.name = name
                if department:
                    item.department = department
                if salary is not None:
                    item.salary = salary
                updated = True
                break
        if updated:
            self._save_records(records)
        return updated

    def remove_staff(self, emp_id: str) -> bool:
        records = self._load_records()
        filtered = [r for r in records if r.emp_id != emp_id.strip()]
        if len(filtered) == len(records):
            return False
        self._save_records(filtered)
        return True


def launch_cli() -> None:
    repo = StaffCSVRepository()
    actions = {
        "1": "Register New Staff",
        "2": "Display All Staff",
        "3": "Lookup Staff by ID",
        "4": "Modify Staff Details",
        "5": "Remove Staff Record",
        "6": "Quit",
    }

    while True:
        print("\n=== Staff Directory CSV Manager ===")
        for key, label in actions.items():
            print(f"[{key}] {label}")

        option = input("Select option: ").strip()

        if option == "1":
            emp_id = input("Employee ID: ").strip()
            name = input("Full Name: ").strip()
            dept = input("Department: ").strip()
            try:
                salary = float(input("Annual/Monthly Salary: ").strip())
            except ValueError:
                print("Error: Salary must be a valid number.")
                continue
            if not emp_id or not name or not dept or salary < 0:
                print("Error: All fields are required and salary cannot be negative.")
                continue
            created = repo.insert_staff(StaffMember(emp_id, name, dept, salary))
            print("Saved successfully." if created else f"Duplicate ID '{emp_id}' rejected.")

        elif option == "2":
            staff_list = repo.fetch_all()
            if not staff_list:
                print("Directory is currently empty.")
                continue
            header = f"{'EMP ID':<10} | {'NAME':<22} | {'DEPARTMENT':<16} | {'SALARY':>12}"
            print("\n" + header)
            print("-" * len(header))
            for s in staff_list:
                print(f"{s.emp_id:<10} | {s.name:<22} | {s.department:<16} | {s.salary:>12,.2f}")

        elif option == "3":
            emp_id = input("Search Employee ID: ").strip()
            record = repo.find_by_id(emp_id)
            if record:
                print(f"Found -> ID: {record.emp_id}, Name: {record.name}, Dept: {record.department}, Salary: {record.salary:,.2f}")
            else:
                print(f"No entry matched ID '{emp_id}'.")

        elif option == "4":
            emp_id = input("Employee ID to update: ").strip()
            new_name = input("Updated Name (Enter to keep current): ").strip() or None
            new_dept = input("Updated Department (Enter to keep current): ").strip() or None
            raw_sal = input("Updated Salary (Enter to keep current): ").strip()
            new_sal: Optional[float] = None
            if raw_sal:
                try:
                    new_sal = float(raw_sal)
                    if new_sal < 0:
                        print("Error: Salary cannot be negative.")
                        continue
                except ValueError:
                    print("Error: Invalid numeric salary.")
                    continue
            ok = repo.modify_staff(emp_id, new_name, new_dept, new_sal)
            print("Record updated." if ok else f"No entry matched ID '{emp_id}'.")

        elif option == "5":
            emp_id = input("Employee ID to remove: ").strip()
            removed = repo.remove_staff(emp_id)
            print("Record removed." if removed else f"No entry matched ID '{emp_id}'.")

        elif option == "6":
            print("Session closed.")
            break

        else:
            print("Invalid selection. Enter a number between 1 and 6.")


if __name__ == "__main__":
    launch_cli()
