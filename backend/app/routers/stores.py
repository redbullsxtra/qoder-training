from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..auth import get_current_user, require_admin
from ..database import get_db
from ..models import InventoryBatch, Store, User
from ..schemas import StoreCreate, StoreOut, StoreUpdate

router = APIRouter(prefix="/api/stores", tags=["stores"])


@router.get("", response_model=list[StoreOut])
def list_stores(
    q: str | None = None,
    region: str | None = None,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Store)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Store.name.ilike(like), Store.code.ilike(like), Store.province.ilike(like))
        )
    if region:
        query = query.filter(Store.region == region)
    return query.order_by(Store.id).all()


@router.get("/{store_id}", response_model=StoreOut)
def get_store(store_id: int, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    store = db.get(Store, store_id)
    if store is None:
        raise HTTPException(404, "Store not found")
    return store


@router.post("", response_model=StoreOut, status_code=201)
def create_store(body: StoreCreate, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(Store).filter(Store.code == body.code).first():
        raise HTTPException(409, "Store code already exists")
    store = Store(**body.model_dump())
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


@router.put("/{store_id}", response_model=StoreOut)
def update_store(
    store_id: int,
    body: StoreUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    store = db.get(Store, store_id)
    if store is None:
        raise HTTPException(404, "Store not found")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(store, key, value)
    db.commit()
    db.refresh(store)
    return store


@router.delete("/{store_id}", status_code=204)
def delete_store(store_id: int, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    store = db.get(Store, store_id)
    if store is None:
        raise HTTPException(404, "Store not found")
    if db.query(InventoryBatch).filter(InventoryBatch.store_id == store_id).count() > 0:
        raise HTTPException(409, "Cannot delete a store that has inventory batches")
    db.delete(store)
    db.commit()