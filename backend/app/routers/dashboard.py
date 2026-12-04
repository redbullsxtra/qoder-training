from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user
from ..database import get_db
from ..models import InventoryBatch, Product, Store, User
from ..schemas import DashboardSummary

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(_: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_stores = db.query(func.count(Store.id)).scalar() or 0
    total_batches = db.query(func.count(InventoryBatch.id)).scalar() or 0

    total_units, total_value = db.query(
        func.coalesce(func.sum(InventoryBatch.quantity), 0),
        func.coalesce(func.sum(InventoryBatch.quantity * InventoryBatch.unit_cost_thb), 0.0),
    ).filter(InventoryBatch.status == "in_stock").one()

    by_category = dict(
        db.query(Product.category, func.count(InventoryBatch.id))
        .join(InventoryBatch, InventoryBatch.product_id == Product.id)
        .group_by(Product.category)
        .all()
    )
    units_by_category = dict(
        db.query(Product.category, func.coalesce(func.sum(InventoryBatch.quantity), 0))
        .join(InventoryBatch, InventoryBatch.product_id == Product.id)
        .filter(InventoryBatch.status == "in_stock")
        .group_by(Product.category)
        .all()
    )

    store_rows = (
        db.query(
            Store.id,
            Store.code,
            Store.name,
            Store.province,
            func.count(InventoryBatch.id),
            func.coalesce(func.sum(InventoryBatch.quantity), 0),
        )
        .outerjoin(InventoryBatch, InventoryBatch.store_id == Store.id)
        .group_by(Store.id)
        .order_by(func.count(InventoryBatch.id).desc())
        .all()
    )
    batches_by_store = [
        {
            "store_id": r[0],
            "code": r[1],
            "name": r[2],
            "province": r[3],
            "batch_count": r[4],
            "total_units": r[5],
        }
        for r in store_rows
    ]

    recent = (
        db.query(InventoryBatch)
        .options(joinedload(InventoryBatch.product), joinedload(InventoryBatch.store))
        .order_by(InventoryBatch.id.desc())
        .limit(10)
        .all()
    )

    return DashboardSummary(
        total_products=total_products,
        total_stores=total_stores,
        total_batches=total_batches,
        total_units=int(total_units),
        total_inventory_value_thb=round(float(total_value), 2),
        batches_by_category=by_category,
        units_by_category=units_by_category,
        batches_by_store=batches_by_store,
        recent_batches=recent,
    )