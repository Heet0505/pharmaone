import csv
import datetime
import os
import uuid

DATA_DIR = "data"
INVENTORY_CSV = os.path.join(DATA_DIR, "inventory.csv")
BATCHES_CSV = os.path.join(DATA_DIR, "batches.csv")
AUDIT_LOG = os.path.join(DATA_DIR, "audit_log.txt")

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def now_str():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def parse_date(d):
    return datetime.datetime.strptime(d, "%d-%m-%Y")

def audit_log(message):
    ensure_data_dir()
    with open(AUDIT_LOG, "a") as f:
        f.write(f"[{now_str()}] {message}\n")
    print("[AUDIT]", message)

class PharmaMini:
    def __init__(self):
        self.inventory = {}   # key: material||batch -> dict
        self.batches = {}     # key: batch_id -> dict

    # ---------------- Inventory ----------------
    def add_material(self, name, batch, expiry, qty, unit="kg"):
        try:
            exp_date = parse_date(expiry)
            if exp_date < datetime.datetime.now():
                audit_log(f"Rejected expired material {name} batch {batch}")
                print(" Cannot add expired material")
                return
        except:
            print(" Invalid date format (use dd-mm-yyyy)")
            return
        key = f"{name}||{batch}"
        self.inventory[key] = {
            "name": name, "batch": batch, "expiry": expiry,
            "qty": float(qty), "unit": unit, "last_update": now_str()
        }
        print(f" Added {name} batch {batch} qty {qty}{unit}")

    def view_inventory(self):
        if not self.inventory:
            print("No materials in stock.")
            return
        for v in self.inventory.values():
            print(f"{v['name']} | Batch {v['batch']} | Qty {v['qty']} {v['unit']} | Exp {v['expiry']}")

    # ---------------- Batches ----------------
    def create_batch(self, product, bom, planned_qty):
        # bom = list of {"name":..., "batch":..., "qty":...}
        for item in bom:
            key = f"{item['name']}||{item['batch']}"
            if key not in self.inventory or self.inventory[key]["qty"] < item["qty"]:
                audit_log(f"Batch creation failed: {item}")
                print(" Not enough material for", item['name'])
                return
        # consume materials
        for item in bom:
            key = f"{item['name']}||{item['batch']}"
            self.inventory[key]["qty"] -= item["qty"]
        batch_id = f"BATCH-{str(uuid.uuid4())[:6]}"
        self.batches[batch_id] = {
            "product": product, "planned": planned_qty,
            "produced": None, "qc": None, "status": "Created",
            "created": now_str()
        }
        print(f" Created production batch {batch_id} for {product}")
        return batch_id

    def record_yield(self, batch_id, produced):
        if batch_id in self.batches:
            self.batches[batch_id]["produced"] = produced
            self.batches[batch_id]["status"] = "Ready for QC"
            print(f"Recorded yield {produced} units for {batch_id}")

    # ---------------- QC + Packaging ----------------
    def run_qc(self, batch_id):
        if batch_id not in self.batches: return
        b = self.batches[batch_id]
        if not b["produced"] or b["produced"] <= 0:
            b["qc"] = False
            b["status"] = "QC Failed"
            audit_log(f"QC failed {batch_id}")
        else:
            b["qc"] = True
            b["status"] = "QC Passed"
            audit_log(f"QC passed {batch_id}")
        print(f"QC result {batch_id}: {b['status']}")

    def package_batch(self, batch_id, pack_size):
        if batch_id not in self.batches: return
        b = self.batches[batch_id]
        if not b["qc"]:
            print(" Must pass QC first")
            return
        produced = b["produced"]
        packs = produced // pack_size
        print(f"Packaged {produced} units into {packs} packs of {pack_size}")

    # ---------------- Save / Load ----------------
    def save_inventory(self):
        ensure_data_dir()
        with open(INVENTORY_CSV, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["Name","Batch","Expiry","Qty","Unit","Last"])
            for v in self.inventory.values():
                w.writerow([v["name"], v["batch"], v["expiry"], v["qty"], v["unit"], v["last_update"]])
        print("Inventory saved.")

    def save_batches(self):
        ensure_data_dir()
        with open(BATCHES_CSV, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["BatchID","Product","Planned","Produced","QC","Status"])
            for bid,v in self.batches.items():
                w.writerow([bid,v["product"],v["planned"],v["produced"],v["qc"],v["status"]])
        print("Batches saved.")

# ---------------- CLI ----------------
def main():
    p = PharmaMini()
    ensure_data_dir()
    while True:
        print("\n--- Pharma Mini System ---")
        print("1. Add Material\n2. View Inventory\n3. Create Batch\n4. Record Yield\n5. Run QC\n6. Package\n7. Save & Exit")
        c = input("Choice: ")
        if c=="1":
            p.add_material(input("Name: "), input("Batch: "), input("Expiry (dd-mm-yyyy): "), float(input("Qty: ")))
        elif c=="2": p.view_inventory()
        elif c=="3":
            prod = input("Product: ")
            bom=[]; 
            while True:
                n=input("Material name(blank to end): ")
                if not n: break
                bom.append({"name":n,"batch":input("Batch:"),"qty":float(input("Qty:"))})
            p.create_batch(prod,bom,int(input("Planned output: ")))
        elif c=="4": p.record_yield(input("BatchID:"), int(input("Produced:")))
        elif c=="5": p.run_qc(input("BatchID:"))
        elif c=="6": p.package_batch(input("BatchID:"), int(input("Pack size:")))
        elif c=="7":
            p.save_inventory(); p.save_batches()
            print("Goodbye!"); break
        else: print("Invalid choice")

if __name__=="__main__":
    main()

