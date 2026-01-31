def is_expired(expiry_year):
    """Check if a material is expired based on expiry year."""
    from datetime import datetime
    current_year = datetime.now().year
    return expiry_year < current_year
# -------------------------------
# PharmaMini Class
# -------------------------------
class PharmaMini:
    def __init__(self):
        # Inventory dictionary
        self.inventory = {}

        # Batches dictionary
        self.batches = {}
        self.next_batch_id = 1

    # ---------------- Inventory ----------------
    def add_material(self, name, batch, expiry_year, qty):
        """Add a new material to inventory."""
        if is_expired(expiry_year):
            print("Cannot add expired material")
            return

        key = name + "_" + batch
        self.inventory[key] = {
            "name": name,
            "batch": batch,
            "expiry": expiry_year,
            "qty": qty
        }
        print(f"Added {name}, batch {batch}, qty {qty}")

    def view_inventory(self):
        """Show all materials in stock."""
        if not self.inventory:
            print("No materials in stock.")
            return

        for v in self.inventory.values():
            print(f"{v['name']} | Batch {v['batch']} | Qty {v['qty']} | Exp {v['expiry']}")

    # ---------------- Batches ----------------
    def create_batch(self, product, material_name, material_batch, qty_needed, planned_output):
        """Create a new production batch if enough material is available."""
        key = material_name + "_" + material_batch

        if key not in self.inventory:
            print("Material not found in inventory!")
            return

        if self.inventory[key]["qty"] < qty_needed:
            print("Not enough material in stock!")
            return

        self.inventory[key]["qty"] -= qty_needed

        batch_id = self.next_batch_id
        self.next_batch_id += 1

        self.batches[batch_id] = {
            "product": product,
            "planned": planned_output,
            "produced": None,
            "qc": None
        }

        print(f"Created batch {batch_id} for {product}")

    def record_yield(self, batch_id, produced):
        """Record produced quantity for a batch."""
        if batch_id not in self.batches:
            print("Batch not found")
            return

        self.batches[batch_id]["produced"] = produced
        print(f"Batch {batch_id} yield recorded: {produced}")

    def run_qc(self, batch_id):
        """Run QC check (pass if produced > 0)."""
        if batch_id not in self.batches:
            print("Batch not found")
            return

        b = self.batches[batch_id]
        if b["produced"] and b["produced"] > 0:
            b["qc"] = "Passed"
        else:
            b["qc"] = "Failed"

        print(f"QC result for batch {batch_id}: {b['qc']}")

    def view_batches(self):
        """Show all production batches."""
        if not self.batches:
            print("No batches created yet.")
            return

        for bid, b in self.batches.items():
            print(f"Batch {bid} | Product {b['product']} | Planned {b['planned']} | "
                  f"Produced {b['produced']} | QC {b['qc']}")


# -------------------------------
# CLI Menu
# -------------------------------
def main():
    p = PharmaMini()

    while True:
        print("\n--- Pharma Mini (Basic) ---")
        print("1. Add Material")
        print("2. View Inventory")
        print("3. Create Batch")
        print("4. Record Yield")
        print("5. Run QC")
        print("6. View Batches")
        print("7. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Material name: ")
            batch = input("Batch: ")
            expiry = int(input("Expiry year (YYYY): "))
            qty = int(input("Quantity: "))
            p.add_material(name, batch, expiry, qty)

        elif choice == "2":
            p.view_inventory()

        elif choice == "3":
            prod = input("Product name: ")
            mname = input("Material name: ")
            mbatch = input("Material batch: ")
            need = int(input("Qty needed: "))
            planned = int(input("Planned output: "))
            p.create_batch(prod, mname, mbatch, need, planned)

        elif choice == "4":
            bid = int(input("Batch ID: "))
            prod = int(input("Produced qty: "))
            p.record_yield(bid, prod)

        elif choice == "5":
            bid = int(input("Batch ID: "))
            p.run_qc(bid)

        elif choice == "6":
            p.view_batches()

        elif choice == "7":
            print("Goodbye!")
            break

        else:
            print("Invalid choice, try again.")


# Run the program
if __name__ == "__main__":
    main()
