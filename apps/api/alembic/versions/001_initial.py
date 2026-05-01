"""Initial schema

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # users
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String, unique=True, nullable=False),
        sa.Column("username", sa.String, unique=True, nullable=False),
        sa.Column("hashed_password", sa.String, nullable=False),
        sa.Column(
            "role",
            sa.Enum("admin", "planner", "viewer", name="roleenum"),
            default="viewer",
        ),
        sa.Column("is_active", sa.Boolean, default=True),
    )

    # warehouses
    op.create_table(
        "warehouses",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String, unique=True, nullable=False),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("location", sa.String),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # items
    op.create_table(
        "items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("sku", sa.String, unique=True, nullable=False),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("unit_of_measure", sa.String, default="EA"),
        sa.Column("unit_cost", sa.Float, default=0.0),
        sa.Column("reorder_point", sa.Float, default=0.0),
        sa.Column("reorder_qty", sa.Float, default=0.0),
        sa.Column("safety_stock", sa.Float, default=0.0),
        sa.Column("min_order_qty", sa.Float, default=1.0),
        sa.Column("lead_time_days", sa.Integer, default=7),
        sa.Column("category", sa.String),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # inventory_transactions
    op.create_table(
        "inventory_transactions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column(
            "transaction_type",
            sa.Enum(
                "receipt",
                "issue",
                "transfer_in",
                "transfer_out",
                "adjustment",
                "production_input",
                "production_output",
                name="transactiontypeenum",
            ),
            nullable=False,
        ),
        sa.Column("quantity", sa.Float, nullable=False),
        sa.Column("reference_type", sa.String),
        sa.Column("reference_id", sa.Integer),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # stock_on_hand
    op.create_table(
        "stock_on_hand",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("quantity_on_hand", sa.Float, default=0.0),
        sa.Column("quantity_reserved", sa.Float, default=0.0),
        sa.Column("quantity_in_transit", sa.Float, default=0.0),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # transfers
    op.create_table(
        "transfers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("from_warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("to_warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("quantity", sa.Float, nullable=False),
        sa.Column("status", sa.String, default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # vendors
    op.create_table(
        "vendors",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String, unique=True, nullable=False),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("contact_email", sa.String),
        sa.Column("contact_phone", sa.String),
        sa.Column("address", sa.Text),
        sa.Column("rating", sa.Float, default=3.0),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # vendor_items
    op.create_table(
        "vendor_items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("vendor_id", sa.Integer, sa.ForeignKey("vendors.id"), nullable=False),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("vendor_sku", sa.String),
        sa.Column("unit_cost", sa.Float, nullable=False),
        sa.Column("lead_time_days", sa.Integer, default=7),
        sa.Column("moq", sa.Float, default=1.0),
        sa.Column("is_preferred", sa.Boolean, default=False),
    )

    # purchase_orders
    op.create_table(
        "purchase_orders",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("po_number", sa.String, unique=True, nullable=False),
        sa.Column("vendor_id", sa.Integer, sa.ForeignKey("vendors.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("status", sa.String, default="draft"),
        sa.Column("total_amount", sa.Float, default=0.0),
        sa.Column("expected_delivery", sa.DateTime(timezone=True)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # purchase_order_lines
    op.create_table(
        "purchase_order_lines",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("purchase_order_id", sa.Integer, sa.ForeignKey("purchase_orders.id"), nullable=False),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("quantity_ordered", sa.Float, nullable=False),
        sa.Column("quantity_received", sa.Float, default=0.0),
        sa.Column("unit_cost", sa.Float, nullable=False),
    )

    # receipts
    op.create_table(
        "receipts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("purchase_order_id", sa.Integer, sa.ForeignKey("purchase_orders.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("notes", sa.Text),
    )

    # customers
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String, unique=True, nullable=False),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("contact_email", sa.String),
        sa.Column("contact_phone", sa.String),
        sa.Column("address", sa.Text),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # sales_orders
    op.create_table(
        "sales_orders",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("so_number", sa.String, unique=True, nullable=False),
        sa.Column("customer_id", sa.Integer, sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("status", sa.String, default="pending"),
        sa.Column("total_amount", sa.Float, default=0.0),
        sa.Column("required_date", sa.DateTime(timezone=True)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # sales_order_lines
    op.create_table(
        "sales_order_lines",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("sales_order_id", sa.Integer, sa.ForeignKey("sales_orders.id"), nullable=False),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("quantity_ordered", sa.Float, nullable=False),
        sa.Column("quantity_allocated", sa.Float, default=0.0),
        sa.Column("quantity_shipped", sa.Float, default=0.0),
        sa.Column("unit_price", sa.Float, nullable=False),
        sa.Column("is_backorder", sa.Boolean, default=False),
    )

    # shipments
    op.create_table(
        "shipments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("shipment_number", sa.String, unique=True, nullable=False),
        sa.Column("direction", sa.String, nullable=False),
        sa.Column("reference_type", sa.String),
        sa.Column("reference_id", sa.Integer),
        sa.Column("carrier", sa.String),
        sa.Column("tracking_number", sa.String),
        sa.Column("origin", sa.String),
        sa.Column("destination", sa.String),
        sa.Column("status", sa.String, default="pending"),
        sa.Column("promised_date", sa.DateTime(timezone=True)),
        sa.Column("actual_delivery", sa.DateTime(timezone=True)),
        sa.Column("is_on_time", sa.Boolean),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # shipment_events
    op.create_table(
        "shipment_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("shipment_id", sa.Integer, sa.ForeignKey("shipments.id"), nullable=False),
        sa.Column("event_type", sa.String, nullable=False),
        sa.Column("location", sa.String),
        sa.Column("description", sa.Text),
        sa.Column("occurred_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # boms
    op.create_table(
        "boms",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("finished_item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("version", sa.String, default="1.0"),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # bom_lines
    op.create_table(
        "bom_lines",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("bom_id", sa.Integer, sa.ForeignKey("boms.id"), nullable=False),
        sa.Column("component_item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("quantity_per", sa.Float, nullable=False),
        sa.Column("unit_of_measure", sa.String, default="EA"),
    )

    # work_orders
    op.create_table(
        "work_orders",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("wo_number", sa.String, unique=True, nullable=False),
        sa.Column("bom_id", sa.Integer, sa.ForeignKey("boms.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id"), nullable=False),
        sa.Column("quantity_to_produce", sa.Float, nullable=False),
        sa.Column("quantity_produced", sa.Float, default=0.0),
        sa.Column("status", sa.String, default="planned"),
        sa.Column("planned_start", sa.DateTime(timezone=True)),
        sa.Column("planned_end", sa.DateTime(timezone=True)),
        sa.Column("actual_start", sa.DateTime(timezone=True)),
        sa.Column("actual_end", sa.DateTime(timezone=True)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # forecasts
    op.create_table(
        "forecasts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id")),
        sa.Column("method", sa.String, nullable=False),
        sa.Column("horizon_days", sa.Integer, nullable=False),
        sa.Column("forecast_data", sa.JSON),
        sa.Column("mae", sa.Float),
        sa.Column("rmse", sa.Float),
        sa.Column("mape", sa.Float),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # planning_recommendations
    op.create_table(
        "planning_recommendations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("recommendation_type", sa.String, nullable=False),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("items.id"), nullable=False),
        sa.Column("warehouse_id", sa.Integer, sa.ForeignKey("warehouses.id")),
        sa.Column("vendor_id", sa.Integer, sa.ForeignKey("vendors.id")),
        sa.Column("quantity", sa.Float),
        sa.Column("urgency", sa.String, default="normal"),
        sa.Column("status", sa.String, default="open"),
        sa.Column("details", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # invoices
    op.create_table(
        "invoices",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("invoice_number", sa.String, unique=True, nullable=False),
        sa.Column("reference_type", sa.String),
        sa.Column("reference_id", sa.Integer),
        sa.Column("vendor_id", sa.Integer, sa.ForeignKey("vendors.id")),
        sa.Column("customer_id", sa.Integer, sa.ForeignKey("customers.id")),
        sa.Column("amount", sa.Float, nullable=False),
        sa.Column("status", sa.String, default="pending"),
        sa.Column("due_date", sa.DateTime(timezone=True)),
        sa.Column("paid_at", sa.DateTime(timezone=True)),
        sa.Column("landed_cost_freight", sa.Float, default=0.0),
        sa.Column("landed_cost_duties", sa.Float, default=0.0),
        sa.Column("landed_cost_insurance", sa.Float, default=0.0),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade():
    op.drop_table("invoices")
    op.drop_table("planning_recommendations")
    op.drop_table("forecasts")
    op.drop_table("work_orders")
    op.drop_table("bom_lines")
    op.drop_table("boms")
    op.drop_table("shipment_events")
    op.drop_table("shipments")
    op.drop_table("sales_order_lines")
    op.drop_table("sales_orders")
    op.drop_table("customers")
    op.drop_table("receipts")
    op.drop_table("purchase_order_lines")
    op.drop_table("purchase_orders")
    op.drop_table("vendor_items")
    op.drop_table("vendors")
    op.drop_table("transfers")
    op.drop_table("stock_on_hand")
    op.drop_table("inventory_transactions")
    op.drop_table("items")
    op.drop_table("warehouses")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS roleenum")
    op.execute("DROP TYPE IF EXISTS transactiontypeenum")
