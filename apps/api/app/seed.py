"""Seed the database with realistic demo data."""
import sys
import os
from datetime import datetime, timedelta
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.auth import User, RoleEnum
from app.models.inventory import Warehouse, Item, StockOnHand, InventoryTransaction
from app.models.procurement import Vendor, VendorItem, PurchaseOrder, PurchaseOrderLine
from app.models.sales import Customer, SalesOrder, SalesOrderLine
from app.models.logistics import Shipment, ShipmentEvent
from app.models.production import BOM, BOMLine, WorkOrder
from app.models.planning import PlanningRecommendation
from app.models.finance import Invoice
from app.auth import get_password_hash


def seed():
    db = SessionLocal()
    try:
        # Skip if already seeded
        if db.query(User).count() > 0:
            print("Database already seeded, skipping.")
            return

        print("Seeding database...")

        # --- Users ---
        users = [
            User(email="admin@scm.com", username="admin", hashed_password=get_password_hash("admin123"), role=RoleEnum.admin, is_active=True),
            User(email="planner@scm.com", username="planner", hashed_password=get_password_hash("planner123"), role=RoleEnum.planner, is_active=True),
            User(email="viewer@scm.com", username="viewer", hashed_password=get_password_hash("viewer123"), role=RoleEnum.viewer, is_active=True),
        ]
        db.add_all(users)
        db.flush()

        # --- Warehouses ---
        warehouses_data = [
            ("WH-EAST", "East Coast DC", "Newark, NJ"),
            ("WH-WEST", "West Coast DC", "Los Angeles, CA"),
            ("WH-CENT", "Central Hub", "Chicago, IL"),
            ("WH-SOUTH", "Southern DC", "Dallas, TX"),
            ("WH-INTL", "International Hub", "Miami, FL"),
        ]
        warehouses = []
        for code, name, loc in warehouses_data:
            wh = Warehouse(code=code, name=name, location=loc, is_active=True)
            db.add(wh)
            warehouses.append(wh)
        db.flush()

        # --- Items ---
        items_data = [
            ("SKU-001", "Industrial Pump Model A", "Heavy-duty centrifugal pump", "EA", 450.0, 20, 50, 10, 1, 14, "Pumps"),
            ("SKU-002", "Industrial Pump Model B", "High-pressure pump", "EA", 680.0, 15, 30, 8, 1, 21, "Pumps"),
            ("SKU-003", "Control Valve DN50", "Ball valve 50mm", "EA", 125.0, 50, 100, 25, 10, 10, "Valves"),
            ("SKU-004", "Control Valve DN100", "Ball valve 100mm", "EA", 210.0, 30, 60, 15, 5, 14, "Valves"),
            ("SKU-005", "PLC Controller Unit", "Programmable logic controller", "EA", 890.0, 10, 20, 5, 1, 30, "Electronics"),
            ("SKU-006", "Pressure Sensor 0-10bar", "Digital pressure sensor", "EA", 85.0, 100, 200, 50, 10, 7, "Sensors"),
            ("SKU-007", "Temperature Sensor PT100", "RTD temperature sensor", "EA", 65.0, 100, 200, 50, 10, 7, "Sensors"),
            ("SKU-008", "Steel Pipe 2 inch x 6m", "Schedule 40 steel pipe", "PC", 78.0, 200, 400, 100, 50, 14, "Piping"),
            ("SKU-009", "Steel Pipe 4 inch x 6m", "Schedule 40 steel pipe", "PC", 145.0, 100, 200, 50, 20, 14, "Piping"),
            ("SKU-010", "Pipe Fitting Elbow 2in", "90-degree elbow", "EA", 12.5, 500, 1000, 250, 100, 7, "Fittings"),
            ("SKU-011", "Pipe Fitting Tee 2in", "Equal tee fitting", "EA", 15.0, 400, 800, 200, 100, 7, "Fittings"),
            ("SKU-012", "Gasket Set Standard", "EPDM gasket assortment", "SET", 28.0, 300, 600, 150, 50, 5, "Seals"),
            ("SKU-013", "O-Ring Kit", "Nitrile O-ring assortment", "KIT", 18.5, 400, 800, 200, 50, 5, "Seals"),
            ("SKU-014", "Electric Motor 3kW", "3-phase induction motor", "EA", 520.0, 8, 15, 4, 1, 21, "Motors"),
            ("SKU-015", "Electric Motor 7.5kW", "3-phase induction motor", "EA", 950.0, 5, 10, 3, 1, 28, "Motors"),
            ("SKU-016", "Bearing SKF 6205", "Deep groove ball bearing", "EA", 22.0, 200, 400, 100, 50, 7, "Bearings"),
            ("SKU-017", "Bearing SKF 6306", "Deep groove ball bearing", "EA", 35.0, 150, 300, 75, 50, 7, "Bearings"),
            ("SKU-018", "Hydraulic Fluid 20L", "ISO 46 hydraulic oil", "DR", 55.0, 50, 100, 25, 10, 5, "Fluids"),
            ("SKU-019", "Lubricating Grease 5kg", "High-temp lithium grease", "TN", 42.0, 60, 120, 30, 10, 5, "Fluids"),
            ("SKU-020", "Safety Valve 1in", "Spring-loaded safety valve", "EA", 175.0, 30, 60, 15, 5, 14, "Valves"),
            ("SKU-021", "Flow Meter DN80", "Electromagnetic flow meter", "EA", 1250.0, 5, 10, 3, 1, 45, "Instruments"),
            ("SKU-022", "Level Transmitter", "Ultrasonic level transmitter", "EA", 780.0, 8, 15, 4, 1, 30, "Instruments"),
            ("SKU-023", "Cable Gland M20", "Stainless steel cable gland", "EA", 8.5, 500, 1000, 250, 100, 7, "Electrical"),
            ("SKU-024", "Terminal Block 10A", "DIN rail terminal block", "EA", 3.2, 1000, 2000, 500, 200, 5, "Electrical"),
            ("SKU-025", "Assembled Pump Station", "Complete pump skid assembly", "EA", 3500.0, 3, 5, 2, 1, 60, "Assemblies"),
        ]
        items = []
        for sku, name, desc, uom, cost, rop, roq, ss, moq, lt, cat in items_data:
            item = Item(
                sku=sku, name=name, description=desc, unit_of_measure=uom,
                unit_cost=cost, reorder_point=rop, reorder_qty=roq,
                safety_stock=ss, min_order_qty=moq, lead_time_days=lt,
                category=cat, is_active=True
            )
            db.add(item)
            items.append(item)
        db.flush()

        # --- Stock on Hand ---
        random.seed(42)
        for item in items:
            for wh in warehouses[:3]:  # Stock in first 3 warehouses
                base = item.reorder_qty * random.uniform(0.3, 2.5)
                qty = round(base, 1)
                soh = StockOnHand(
                    item_id=item.id,
                    warehouse_id=wh.id,
                    quantity_on_hand=qty,
                    quantity_reserved=round(qty * random.uniform(0, 0.2), 1),
                    quantity_in_transit=round(qty * random.uniform(0, 0.1), 1),
                )
                db.add(soh)
        db.flush()

        # --- Vendors ---
        vendors_data = [
            ("V-001", "Flowtech Industries", "orders@flowtech.com", "+1-800-FLOW-001", "123 Industrial Pkwy, Houston TX", 4.5),
            ("V-002", "ProControl Systems", "supply@procontrol.com", "+1-800-CTRL-002", "456 Tech Blvd, Detroit MI", 4.2),
            ("V-003", "MetalWorks Corp", "purchasing@metalworks.com", "+1-800-META-003", "789 Steel Ave, Pittsburgh PA", 3.8),
            ("V-004", "SensorTech GmbH", "sales@sensortech.de", "+49-800-SENS-004", "Industriestr. 12, Munich Germany", 4.7),
            ("V-005", "Pacific Bearings Ltd", "orders@pacbear.com", "+1-800-BEAR-005", "321 Harbor Dr, Seattle WA", 4.0),
            ("V-006", "ChemSupply Inc", "orders@chemsupply.com", "+1-800-CHEM-006", "654 Chemical Row, Baton Rouge LA", 3.5),
            ("V-007", "ElectroComponents SA", "sales@electrocomp.com", "+34-800-ELEC-007", "Carrer Industrial 45, Barcelona Spain", 4.3),
        ]
        vendors = []
        for code, name, email, phone, addr, rating in vendors_data:
            v = Vendor(code=code, name=name, contact_email=email, contact_phone=phone, address=addr, rating=rating, is_active=True)
            db.add(v)
            vendors.append(v)
        db.flush()

        # --- Vendor Items ---
        vendor_item_map = {
            0: [0, 1, 13, 14, 24],   # Flowtech: pumps, motors, assemblies
            1: [4, 5, 6, 21, 22],    # ProControl: PLCs, sensors, instruments
            2: [7, 8, 9, 10, 19],    # MetalWorks: pipes, fittings, valves
            3: [5, 6, 21, 22],       # SensorTech: sensors, instruments
            4: [15, 16],             # Pacific Bearings: bearings
            5: [17, 18],             # ChemSupply: fluids
            6: [22, 23],             # ElectroComponents: electrical
        }
        for vi, item_indices in vendor_item_map.items():
            for ii in item_indices:
                item = items[ii]
                vitem = VendorItem(
                    vendor_id=vendors[vi].id,
                    item_id=item.id,
                    vendor_sku=f"{vendors[vi].code}-{item.sku}",
                    unit_cost=round(item.unit_cost * random.uniform(0.8, 0.95), 2),
                    lead_time_days=item.lead_time_days + random.randint(-2, 5),
                    moq=item.min_order_qty,
                    is_preferred=(vi == 0 or ii < 10),
                )
                db.add(vitem)
        db.flush()

        # --- Customers ---
        customers_data = [
            ("C-001", "Acme Manufacturing Co", "procurement@acme.com", "+1-212-555-0100", "100 Factory Lane, Detroit MI"),
            ("C-002", "Global Energy Corp", "supply@globalenergy.com", "+1-713-555-0200", "200 Energy Plaza, Houston TX"),
            ("C-003", "Pacific Process Industries", "orders@ppi.com", "+1-415-555-0300", "300 Industrial Way, San Jose CA"),
            ("C-004", "Atlantic Chemical Works", "purchasing@acw.com", "+1-201-555-0400", "400 Chemical Dr, Philadelphia PA"),
            ("C-005", "MidWest Utilities", "supply@mwutil.com", "+1-312-555-0500", "500 Power St, Chicago IL"),
            ("C-006", "Southern Petrochemical", "orders@southpetro.com", "+1-504-555-0600", "600 Refinery Blvd, New Orleans LA"),
            ("C-007", "Nordic Industrial AS", "procurement@nordic-ind.no", "+47-800-NOR-007", "Industrivegen 10, Oslo Norway"),
            ("C-008", "Desert Minerals LLC", "supply@desertmin.com", "+1-602-555-0800", "800 Mine Rd, Phoenix AZ"),
        ]
        customers = []
        for code, name, email, phone, addr in customers_data:
            c = Customer(code=code, name=name, contact_email=email, contact_phone=phone, address=addr, is_active=True)
            db.add(c)
            customers.append(c)
        db.flush()

        # --- Purchase Orders ---
        now = datetime.utcnow()
        po_statuses = ["draft", "submitted", "approved", "received", "received", "approved", "submitted"]
        pos = []
        for i, vendor in enumerate(vendors):
            days_offset = random.randint(-30, 30)
            expected = now + timedelta(days=days_offset + 14)
            po = PurchaseOrder(
                po_number=f"PO-{i+1:05d}",
                vendor_id=vendor.id,
                warehouse_id=warehouses[i % len(warehouses)].id,
                status=po_statuses[i % len(po_statuses)],
                expected_delivery=expected,
                notes=f"Standard order from {vendor.name}",
                total_amount=0.0,
            )
            db.add(po)
            pos.append(po)
        db.flush()

        # Add PO lines
        total_by_po = {}
        for i, po in enumerate(pos):
            vendor_item_indices = vendor_item_map.get(i, [0, 1])
            line_total = 0.0
            for ii in vendor_item_indices[:3]:
                item = items[ii]
                qty = item.reorder_qty * random.uniform(1, 3)
                qty = round(qty, 0)
                cost = round(item.unit_cost * 0.88, 2)
                line = PurchaseOrderLine(
                    purchase_order_id=po.id,
                    item_id=item.id,
                    quantity_ordered=qty,
                    quantity_received=qty if po.status == "received" else 0.0,
                    unit_cost=cost,
                )
                db.add(line)
                line_total += qty * cost
            total_by_po[po.id] = line_total
            po.total_amount = round(line_total, 2)
        db.flush()

        # More POs to have 15+ total
        extra_po_data = [
            (0, 0, "submitted", 7),
            (1, 1, "approved", -5),
            (2, 2, "draft", 20),
            (3, 0, "received", -15),
            (4, 1, "approved", 10),
            (5, 2, "submitted", 5),
            (0, 3, "draft", 30),
            (1, 4, "approved", 8),
        ]
        for idx, (vi, wh_i, status, days) in enumerate(extra_po_data):
            expected = now + timedelta(days=days)
            po = PurchaseOrder(
                po_number=f"PO-{len(pos)+idx+1:05d}",
                vendor_id=vendors[vi].id,
                warehouse_id=warehouses[wh_i].id,
                status=status,
                expected_delivery=expected,
                total_amount=random.uniform(5000, 50000),
            )
            db.add(po)
            item = items[vendor_item_map.get(vi, [0])[0]]
            qty = item.reorder_qty * 2
            db.flush()
            db.add(PurchaseOrderLine(
                purchase_order_id=po.id,
                item_id=item.id,
                quantity_ordered=qty,
                quantity_received=qty if status == "received" else 0.0,
                unit_cost=round(item.unit_cost * 0.88, 2),
            ))
        db.flush()

        # --- Sales Orders ---
        so_statuses = ["pending", "confirmed", "picking", "shipped", "delivered", "pending", "confirmed", "shipped"]
        for i, customer in enumerate(customers):
            days_req = random.randint(7, 30)
            so = SalesOrder(
                so_number=f"SO-{i+1:05d}",
                customer_id=customer.id,
                warehouse_id=warehouses[i % 3].id,
                status=so_statuses[i % len(so_statuses)],
                required_date=now + timedelta(days=days_req),
                notes=f"Order from {customer.name}",
                total_amount=0.0,
            )
            db.add(so)
            db.flush()
            line_total = 0.0
            for j in range(random.randint(1, 4)):
                item = items[(i * 3 + j) % len(items)]
                qty = random.randint(5, 50)
                price = round(item.unit_cost * 1.35, 2)
                db.add(SalesOrderLine(
                    sales_order_id=so.id,
                    item_id=item.id,
                    quantity_ordered=qty,
                    quantity_allocated=qty if so.status in ["picking", "shipped", "delivered"] else 0,
                    quantity_shipped=qty if so.status in ["shipped", "delivered"] else 0,
                    unit_price=price,
                    is_backorder=False,
                ))
                line_total += qty * price
            so.total_amount = round(line_total, 2)

        # More SOs
        for i in range(12):
            customer = customers[i % len(customers)]
            so = SalesOrder(
                so_number=f"SO-{len(customers)+i+1:05d}",
                customer_id=customer.id,
                warehouse_id=warehouses[i % 3].id,
                status=random.choice(["pending", "confirmed", "shipped"]),
                required_date=now + timedelta(days=random.randint(3, 45)),
                total_amount=random.uniform(2000, 80000),
            )
            db.add(so)
            db.flush()
            item = items[i % len(items)]
            qty = random.randint(10, 100)
            price = round(item.unit_cost * 1.3, 2)
            db.add(SalesOrderLine(
                sales_order_id=so.id,
                item_id=item.id,
                quantity_ordered=qty,
                quantity_allocated=0,
                quantity_shipped=0,
                unit_price=price,
            ))
        db.flush()

        # --- Shipments ---
        carriers = ["FedEx Freight", "UPS Supply Chain", "DHL Express", "USPS Priority", "XPO Logistics"]
        shipment_data = [
            ("inbound", "purchase_order", "in_transit", -3, True),
            ("inbound", "purchase_order", "delivered", -10, True),
            ("outbound", "sales_order", "in_transit", 2, True),
            ("outbound", "sales_order", "delivered", -5, True),
            ("inbound", "purchase_order", "exception", -8, False),
            ("outbound", "sales_order", "delivered", -12, False),
            ("inbound", "purchase_order", "pending", 5, True),
            ("outbound", "sales_order", "in_transit", 1, True),
            ("inbound", "purchase_order", "delivered", -20, True),
            ("outbound", "sales_order", "delivered", -7, True),
            ("inbound", "purchase_order", "in_transit", -1, True),
            ("outbound", "sales_order", "exception", -4, False),
            ("inbound", "purchase_order", "delivered", -15, True),
            ("outbound", "sales_order", "in_transit", 3, True),
            ("inbound", "purchase_order", "delivered", -25, True),
        ]
        for idx, (direction, ref_type, status, promised_offset, on_time) in enumerate(shipment_data):
            promised = now + timedelta(days=promised_offset)
            actual = (now - timedelta(days=random.randint(1, 3))) if status == "delivered" else None
            s = Shipment(
                shipment_number=f"SHIP-{idx+1:05d}",
                direction=direction,
                reference_type=ref_type,
                reference_id=idx + 1,
                carrier=carriers[idx % len(carriers)],
                tracking_number=f"TRK{random.randint(1000000, 9999999)}",
                origin="Houston TX" if direction == "inbound" else "Chicago IL",
                destination="Newark NJ" if direction == "outbound" else "Chicago IL",
                status=status,
                promised_date=promised,
                actual_delivery=actual,
                is_on_time=on_time if status == "delivered" else None,
            )
            db.add(s)
            db.flush()
            if status in ["in_transit", "delivered"]:
                db.add(ShipmentEvent(
                    shipment_id=s.id,
                    event_type="departed",
                    location=s.origin,
                    description="Shipment departed origin facility",
                    occurred_at=now - timedelta(days=random.randint(2, 8)),
                ))
            if status == "delivered":
                db.add(ShipmentEvent(
                    shipment_id=s.id,
                    event_type="delivered",
                    location=s.destination,
                    description="Delivery confirmed",
                    occurred_at=actual,
                ))
        db.flush()

        # --- BOMs ---
        # Assembled Pump Station (SKU-025) requires pump + motor + valve + sensor
        bom = BOM(finished_item_id=items[24].id, version="2.0", is_active=True)
        db.add(bom)
        db.flush()
        bom_components = [
            (items[0].id, 2.0, "EA"),   # Pump Model A x2
            (items[13].id, 2.0, "EA"),  # Motor 3kW x2
            (items[2].id, 4.0, "EA"),   # Valve DN50 x4
            (items[5].id, 2.0, "EA"),   # Pressure Sensor x2
            (items[6].id, 2.0, "EA"),   # Temperature Sensor x2
            (items[11].id, 1.0, "SET"), # Gasket Set x1
            (items[7].id, 3.0, "PC"),   # Pipe 2in x3
        ]
        for cid, qty, uom in bom_components:
            db.add(BOMLine(bom_id=bom.id, component_item_id=cid, quantity_per=qty, unit_of_measure=uom))

        # Work Orders
        wo_statuses = ["planned", "in_progress", "completed", "planned", "in_progress"]
        for i, status in enumerate(wo_statuses):
            wo = WorkOrder(
                wo_number=f"WO-{i+1:05d}",
                bom_id=bom.id,
                warehouse_id=warehouses[i % 3].id,
                quantity_to_produce=random.randint(2, 10),
                quantity_produced=random.randint(0, 5) if status != "planned" else 0,
                status=status,
                planned_start=now - timedelta(days=random.randint(1, 10)),
                planned_end=now + timedelta(days=random.randint(5, 20)),
            )
            db.add(wo)
        db.flush()

        # --- Planning Recommendations ---
        rec_data = [
            ("po_draft", items[0].id, warehouses[0].id, vendors[0].id, 50.0, "critical"),
            ("po_draft", items[4].id, warehouses[1].id, vendors[1].id, 20.0, "high"),
            ("po_draft", items[14].id, warehouses[0].id, vendors[0].id, 10.0, "high"),
            ("transfer", items[2].id, warehouses[2].id, None, 100.0, "normal"),
            ("transfer", items[15].id, warehouses[1].id, None, 200.0, "normal"),
            ("po_draft", items[20].id, warehouses[0].id, vendors[1].id, 5.0, "critical"),
            ("supplier_late", items[1].id, None, vendors[2].id, None, "high"),
            ("safety_stock_update", items[5].id, warehouses[0].id, None, 150.0, "low"),
        ]
        for rec_type, item_id, wh_id, vendor_id, qty, urgency in rec_data:
            rec = PlanningRecommendation(
                recommendation_type=rec_type,
                item_id=item_id,
                warehouse_id=wh_id,
                vendor_id=vendor_id,
                quantity=qty,
                urgency=urgency,
                status="open",
                details={"auto_generated": True, "reason": f"{rec_type} recommendation"},
            )
            db.add(rec)
        db.flush()

        # --- Invoices ---
        invoice_data = [
            ("INV-001", "purchase_order", 1, vendors[0].id, None, 45000.0, "approved", 30),
            ("INV-002", "purchase_order", 2, vendors[1].id, None, 28500.0, "paid", -5),
            ("INV-003", "sales_order", 1, None, customers[0].id, 67200.0, "pending", 15),
            ("INV-004", "purchase_order", 3, vendors[2].id, None, 15600.0, "overdue", -10),
            ("INV-005", "sales_order", 2, None, customers[1].id, 92100.0, "approved", 20),
            ("INV-006", "purchase_order", 4, vendors[3].id, None, 38400.0, "paid", -20),
            ("INV-007", "sales_order", 3, None, customers[2].id, 54800.0, "pending", 10),
            ("INV-008", "purchase_order", 5, vendors[4].id, None, 22300.0, "approved", 25),
        ]
        for inv_num, ref_type, ref_id, vendor_id, cust_id, amount, status, due_offset in invoice_data:
            inv = Invoice(
                invoice_number=inv_num,
                reference_type=ref_type,
                reference_id=ref_id,
                vendor_id=vendor_id,
                customer_id=cust_id,
                amount=amount,
                status=status,
                due_date=now + timedelta(days=due_offset),
                landed_cost_freight=round(amount * 0.015, 2),
                landed_cost_duties=round(amount * 0.02, 2) if vendor_id else 0.0,
                landed_cost_insurance=round(amount * 0.005, 2),
            )
            db.add(inv)

        db.commit()
        print("✅ Database seeded successfully!")
        print("   Users: admin/admin123, planner/planner123, viewer/viewer123")
        print(f"   Warehouses: {len(warehouses_data)}")
        print(f"   Items: {len(items_data)}")
        print(f"   Vendors: {len(vendors_data)}")
        print(f"   Customers: {len(customers_data)}")

    except Exception as e:
        print(f"❌ Seed error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
