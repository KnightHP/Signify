from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.asset import Asset
from app.models.employee import Employee
from app.models.inventory import Inventory
from app.models.transaction import Transaction


DEMO_EMPLOYEES = [
    {
        "employee_code": "ADMIN-001",
        "full_name": "Aarav Mehta",
        "email": "aarav.mehta@example.com",
        "department": "Administration",
        "face_embedding_path": "data/faces/ADMIN-001.jpg",
    },
    {
        "employee_code": "EMP-1001",
        "full_name": "Nisha Rao",
        "email": "nisha.rao@example.com",
        "department": "Engineering",
        "face_embedding_path": "data/faces/EMP-1001.jpg",
    },
    {
        "employee_code": "EMP-1002",
        "full_name": "Rahul Sharma",
        "email": "rahul.sharma@example.com",
        "department": "Design",
        "face_embedding_path": "data/faces/EMP-1002.jpg",
    },
    {
        "employee_code": "EMP-1003",
        "full_name": "Priya Kapoor",
        "email": "priya.kapoor@example.com",
        "department": "Support",
        "face_embedding_path": "data/faces/EMP-1003.jpg",
    },
]


DEMO_ASSETS = [
    {
        "sku": "ACC-HEAD-001",
        "name": "Wireless Headphones",
        "category": "Accessories",
        "description": "Over-ear wireless headphones for calls and focused work.",
        "model_number": "WH-700",
        "checkout_limit_days": 7,
    },
    {
        "sku": "ACC-EAR-001",
        "name": "True Wireless Earphones",
        "category": "Accessories",
        "description": "Compact in-ear earbuds with charging case.",
        "model_number": "TWE-12",
        "checkout_limit_days": 5,
    },
    {
        "sku": "ACC-MOU-001",
        "name": "Wireless Mouse",
        "category": "Accessories",
        "description": "Ergonomic wireless mouse for office use.",
        "model_number": "WM-30",
        "checkout_limit_days": 14,
    },
    {
        "sku": "ACC-KBD-001",
        "name": "Mechanical Keyboard",
        "category": "Accessories",
        "description": "Mechanical keyboard with tactile switches.",
        "model_number": "MK-87",
        "checkout_limit_days": 14,
    },
    {
        "sku": "ACC-WEB-001",
        "name": "1080p Webcam",
        "category": "Accessories",
        "description": "Plug-and-play webcam for meetings and interviews.",
        "model_number": "CW-1080",
        "checkout_limit_days": 10,
    },
    {
        "sku": "LAP-THK-001",
        "name": "ThinkPad T14 Laptop",
        "category": "Laptops",
        "description": "Business laptop for engineering and admin workflows.",
        "model_number": "T14-G4",
        "checkout_limit_days": 30,
    },
    {
        "sku": "LAP-DLL-001",
        "name": "Dell Latitude Laptop",
        "category": "Laptops",
        "description": "Lightweight laptop for support and field work.",
        "model_number": "Latitude-5440",
        "checkout_limit_days": 30,
    },
    {
        "sku": "ACC-USB-001",
        "name": "USB-C Dock",
        "category": "Accessories",
        "description": "Docking station with display and charging ports.",
        "model_number": "DOCK-4P",
        "checkout_limit_days": 14,
    },
    {
        "sku": "ACC-HUB-001",
        "name": "HDMI Adapter",
        "category": "Accessories",
        "description": "Portable USB-C to HDMI adapter.",
        "model_number": "HDMI-C",
        "checkout_limit_days": 14,
    },
    {
        "sku": "ACC-CHG-001",
        "name": "65W USB-C Charger",
        "category": "Accessories",
        "description": "Fast charger for laptops and compatible devices.",
        "model_number": "CHG-65W",
        "checkout_limit_days": 14,
    },
]


DEMO_INVENTORY = {
    "ACC-HEAD-001": {"total": 12, "available": 9, "reserved": 1, "reorder_level": 4},
    "ACC-EAR-001": {"total": 30, "available": 24, "reserved": 2, "reorder_level": 10},
    "ACC-MOU-001": {"total": 20, "available": 16, "reserved": 1, "reorder_level": 8},
    "ACC-KBD-001": {"total": 14, "available": 11, "reserved": 0, "reorder_level": 5},
    "ACC-WEB-001": {"total": 10, "available": 8, "reserved": 1, "reorder_level": 4},
    "LAP-THK-001": {"total": 8, "available": 6, "reserved": 1, "reorder_level": 3},
    "LAP-DLL-001": {"total": 7, "available": 5, "reserved": 1, "reorder_level": 3},
    "ACC-USB-001": {"total": 6, "available": 4, "reserved": 1, "reorder_level": 2},
    "ACC-HUB-001": {"total": 18, "available": 14, "reserved": 2, "reorder_level": 6},
    "ACC-CHG-001": {"total": 25, "available": 21, "reserved": 0, "reorder_level": 10},
}


def seed_demo_data(session: Session) -> None:
    employees: dict[str, Employee] = {}
    for employee_data in DEMO_EMPLOYEES:
        employee = session.query(Employee).filter(Employee.employee_code == employee_data["employee_code"]).one_or_none()
        if employee is None:
            employee = Employee(**employee_data)
            session.add(employee)
            session.flush()
        else:
            employee = session.merge(Employee(id=employee.id, **employee_data))
        employees[employee.employee_code] = employee

    assets: dict[str, Asset] = {}
    for asset_data in DEMO_ASSETS:
        asset = session.query(Asset).filter(Asset.sku == asset_data["sku"]).one_or_none()
        if asset is None:
            asset = Asset(**asset_data)
            session.add(asset)
            session.flush()
        else:
            asset = session.merge(Asset(id=asset.id, **asset_data))
        assets[asset.sku] = asset

    for sku, inventory_data in DEMO_INVENTORY.items():
        existing_inventory = session.query(Inventory).filter(Inventory.asset_id == assets[sku].id).one_or_none()
        if existing_inventory is None:
            session.add(
                Inventory(
                    asset_id=assets[sku].id,
                    quantity_total=inventory_data["total"],
                    quantity_available=inventory_data["available"],
                    quantity_reserved=inventory_data["reserved"],
                    reorder_level=inventory_data["reorder_level"],
                )
            )
        else:
            existing_inventory.quantity_total = inventory_data["total"]
            existing_inventory.quantity_available = inventory_data["available"]
            existing_inventory.quantity_reserved = inventory_data["reserved"]
            existing_inventory.reorder_level = inventory_data["reorder_level"]

    sample_transactions = [
        {
            "transaction_number": "TXN-10001",
            "employee_code": "EMP-1001",
            "status": "fulfilled",
            "asset_snapshot": [
                {"sku": "ACC-MOU-001", "name": "Wireless Mouse", "quantity": 1},
                {"sku": "ACC-USB-001", "name": "USB-C Dock", "quantity": 1},
            ],
            "requested_quantity": 2,
            "fulfilled_quantity": 2,
        },
        {
            "transaction_number": "TXN-10002",
            "employee_code": "EMP-1002",
            "status": "fulfilled",
            "asset_snapshot": [
                {"sku": "ACC-HEAD-001", "name": "Wireless Headphones", "quantity": 1},
            ],
            "requested_quantity": 1,
            "fulfilled_quantity": 1,
        },
        {
            "transaction_number": "TXN-10003",
            "employee_code": "EMP-1003",
            "status": "fulfilled",
            "asset_snapshot": [
                {"sku": "ACC-EAR-001", "name": "True Wireless Earphones", "quantity": 1},
                {"sku": "ACC-CHG-001", "name": "65W USB-C Charger", "quantity": 1},
            ],
            "requested_quantity": 2,
            "fulfilled_quantity": 2,
        },
        {
            "transaction_number": "TXN-10004",
            "employee_code": "EMP-1001",
            "status": "fulfilled",
            "asset_snapshot": [
                {"sku": "LAP-THK-001", "name": "ThinkPad T14 Laptop", "quantity": 1},
            ],
            "requested_quantity": 1,
            "fulfilled_quantity": 1,
        },
    ]

    transactions: dict[str, Transaction] = {}
    for transaction_data in sample_transactions:
        transaction = (
            session.query(Transaction)
            .filter(Transaction.transaction_number == transaction_data["transaction_number"])
            .one_or_none()
        )
        if transaction is None:
            transaction = Transaction(
                transaction_number=transaction_data["transaction_number"],
                employee_id=employees[transaction_data["employee_code"]].id,
                status=transaction_data["status"],
                asset_snapshot=transaction_data["asset_snapshot"],
                requested_quantity=transaction_data["requested_quantity"],
                fulfilled_quantity=transaction_data["fulfilled_quantity"],
            )
            session.add(transaction)
            session.flush()
        else:
            transaction = session.merge(
                Transaction(
                    id=transaction.id,
                    transaction_number=transaction_data["transaction_number"],
                    employee_id=employees[transaction_data["employee_code"]].id,
                    status=transaction_data["status"],
                    asset_snapshot=transaction_data["asset_snapshot"],
                    requested_quantity=transaction_data["requested_quantity"],
                    fulfilled_quantity=transaction_data["fulfilled_quantity"],
                )
            )
        transactions[transaction.transaction_number] = transaction

    demo_logs = [
        {
            "employee_id": employees["ADMIN-001"].id,
            "transaction_id": transactions["TXN-10001"].id,
            "action": "asset_issued",
            "entity_type": "transaction",
            "entity_id": str(transactions["TXN-10001"].id),
            "message": "Issued mouse and dock to EMP-1001.",
        },
        {
            "employee_id": employees["ADMIN-001"].id,
            "transaction_id": transactions["TXN-10004"].id,
            "action": "asset_issued",
            "entity_type": "transaction",
            "entity_id": str(transactions["TXN-10004"].id),
            "message": "Issued laptop to EMP-1001.",
        },
        {
            "employee_id": employees["ADMIN-001"].id,
            "action": "inventory_seeded",
            "entity_type": "inventory",
            "entity_id": "demo-seed",
            "message": "Loaded demo assets, inventory counts, and sample employee issue records.",
        },
    ]
    for log_data in demo_logs:
        existing_log = (
            session.query(AuditLog)
            .filter(
                AuditLog.action == log_data["action"],
                AuditLog.entity_id == log_data["entity_id"],
                AuditLog.message == log_data["message"],
            )
            .one_or_none()
        )
        if existing_log is None:
            session.add(AuditLog(**log_data))
