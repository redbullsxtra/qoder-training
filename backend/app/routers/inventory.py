import secrets
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user
from ..database import get_db
from ..models import InventoryBatch, Product, Store, User
from ..schemas import STATUSES, BatchCreate, BatchOut, BatchPage, BatchUpdate

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


def _generate_batch_code() -> str:
    return f"B-{datetime.utcnow():%Y%m%d}-{secrets.token_hex(3).upper()}"


def _validate_dates(manufacture: date, expiry: date, received: date):
    if expiry <= manufacture:
        raise HTTPException(422, "expiry_date must be after manufacture_date")
    if received < manufacture:
        raise HTTPException(422, "received_date cannot be before manufacture_date")


def _check_store_permission(user: User, store_id: int):
    if user.role == "store_manager" and user.store_id != store_id:
        raise HTTPException(403, "Store managers may only manage inventory of their own store")


@router.get("", response_model=BatchPage)
def list_batches(
    q: str | None = None,
    store_id: int | None = None,
    product_id: int | None = None,
    category: str | None = None,
    status: str | None = None,
    expiry_from: date | None = None,
    expiry_to: date | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(InventoryBatch).join(Product).join(Store)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                InventoryBatch.batch_code.ilike(like),
                Product.name.ilike(like),
                Product.sku.ilike(like),
            )
        )
    if store_id is not None:
        query = query.filter(InventoryBatch.store_id == store_id)
    if product_id is not None:
        query = query.filter(InventoryBatch.product_id == product_id)
    if category:
        query = query.filter(Product.category == category)
    if status:
        query = query.filter(InventoryBatch.status == status)
    if expiry_from:
        query = query.filter(InventoryBatch.expiry_date >= expiry_from)
    if expiry_to:
        query = query.filter(InventoryBatch.expiry_date <= expiry_to)

    total = query.count()
    items = (
        query.options(joinedload(InventoryBatch.product), joinedload(InventoryBatch.store))
        .order_by(InventoryBatch.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return BatchPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{batch_id}", response_model=BatchOut)
def get_batch(batch_id: int, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    batch = db.get(InventoryBatch, batch_id)
    if batch is None:
        raise HTTPException(404, "Batch not found")
    return batch


@router.post("", response_model=BatchOut, status_code=201)
def create_batch(body: BatchCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.get(Product, body.product_id) is None:
        raise HTTPException(422, "Unknown product_id")
    if db.get(Store, body.store_id) is None:
        raise HTTPException(422, "Unknown store_id")
    if body.status not in STATUSES:
        raise HTTPException(422, f"status must be one of {STATUSES}")
    _check_store_permission(user, body.store_id)
    _validate_dates(body.manufacture_date, body.expiry_date, body.received_date)

    data = body.model_dump()
    data["batch_code"] = body.batch_code or _generate_batch_code()
    if db.query(InventoryBatch).filter(InventoryBatch.batch_code == data["batch_code"]).first():
        raise HTTPException(409, "Batch code already exists")
    batch = InventoryBatch(**data)
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


@router.put("/{batch_id}", response_model=BatchOut)
def update_batch(
    batch_id: int,
    body: BatchUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    batch = db.get(InventoryBatch, batch_id)
    if batch is None:
        raise HTTPException(404, "Batch not found")
    _check_store_permission(user, batch.store_id)
    data = body.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in STATUSES:
        raise HTTPException(422, f"status must be one of {STATUSES}")
    for key, value in data.items():
        setattr(batch, key, value)
    _validate_dates(batch.manufacture_date, batch.expiry_date, batch.received_date)
    batch.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(batch)
    return batch


@router.delete("/{batch_id}", status_code=204)
def delete_batch(batch_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    batch = db.get(InventoryBatch, batch_id)
    if batch is None:
        raise HTTPException(404, "Batch not found")
    _check_store_permission(user, batch.store_id)
    db.delete(batch)
    db.commit()