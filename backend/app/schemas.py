from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

CATEGORIES = ["fresh_chicken", "fresh_pork", "seafood", "frozen_food", "processed_food"]
STATUSES = ["in_stock", "sold_out", "withdrawn"]
ROLES = ["admin", "store_manager"]


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: str
    role: str
    store_id: int | None
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)
    full_name: str
    role: str = "store_manager"
    store_id: int | None = None


class ProductBase(BaseModel):
    sku: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=150)
    category: str
    unit: str
    price_thb: float = Field(gt=0)
    shelf_life_days: int = Field(gt=0)
    storage_type: str
    description: str = ""
    is_active: bool = True


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    unit: str | None = None
    price_thb: float | None = Field(default=None, gt=0)
    shelf_life_days: int | None = Field(default=None, gt=0)
    storage_type: str | None = None
    description: str | None = None
    is_active: bool | None = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class StoreBase(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=150)
    province: str
    region: str
    address: str = ""
    manager_name: str = ""
    phone: str = ""
    opened_date: date | None = None
    is_active: bool = True


class StoreCreate(StoreBase):
    pass


class StoreUpdate(BaseModel):
    name: str | None = None
    province: str | None = None
    region: str | None = None
    address: str | None = None
    manager_name: str | None = None
    phone: str | None = None
    opened_date: date | None = None
    is_active: bool | None = None


class StoreOut(StoreBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BatchBase(BaseModel):
    product_id: int
    store_id: int
    quantity: int = Field(ge=0)
    unit_cost_thb: float = Field(ge=0)
    manufacture_date: date
    expiry_date: date
    received_date: date
    status: str = "in_stock"
    notes: str = ""


class BatchCreate(BatchBase):
    batch_code: str | None = None


class BatchUpdate(BaseModel):
    quantity: int | None = Field(default=None, ge=0)
    unit_cost_thb: float | None = Field(default=None, ge=0)
    manufacture_date: date | None = None
    expiry_date: date | None = None
    received_date: date | None = None
    status: str | None = None
    notes: str | None = None


class BatchOut(BatchBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    batch_code: str
    created_at: datetime
    updated_at: datetime
    product: ProductOut
    store: StoreOut


class BatchPage(BaseModel):
    items: list[BatchOut]
    total: int
    page: int
    page_size: int


class DashboardSummary(BaseModel):
    total_products: int
    total_stores: int
    total_batches: int
    total_units: int
    total_inventory_value_thb: float
    batches_by_category: dict[str, int]
    units_by_category: dict[str, int]
    batches_by_store: list[dict]
    recent_batches: list[BatchOut]