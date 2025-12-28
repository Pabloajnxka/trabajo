from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import BookingStatus


class DestinationBase(BaseModel):
    name: str
    country: str
    region: Optional[str] = None
    city: Optional[str] = None
    commune: Optional[str] = None
    summary: Optional[str] = None
    hero_image_url: Optional[str] = None
    is_active: bool = True


class DestinationCreate(DestinationBase):
    pass


class DestinationRead(DestinationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PackageImage(BaseModel):
    url: str
    alt_text: Optional[str] = None
    position: int = 1


class PackageDetail(BaseModel):
    name: str
    title: str
    position: int = 1


class PackageFaq(BaseModel):
    question: str
    answer: str
    position: int = 1


class PackageBase(BaseModel):
    destination_id: int
    title: str
    slug: str = Field(description="Unique, URL friendly identifier")
    summary: Optional[str] = None
    price_cents: int = Field(ge=0)
    currency: str = "USD"
    available_slots: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    deposit_percent_default: Optional[int] = None
    is_active: bool = True
    hero_image_url: Optional[str] = None
    map_embed: Optional[str] = None
    images: List[PackageImage] = []
    details: List[PackageDetail] = []
    faqs: List[PackageFaq] = []


class PackageCreate(PackageBase):
    pass


class PackageRead(PackageBase):
    id: int
    created_at: datetime
    updated_at: datetime
    destination: Optional[DestinationRead] = None
    extras: Optional[List["ExtraRead"]] = None
    activities: Optional[List["ActivityRead"]] = None

    model_config = ConfigDict(from_attributes=True)


class CustomerBase(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    locale: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerRead(CustomerBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookingBase(BaseModel):
    package_id: int
    customer_id: int
    travelers: int = 1
    status: BookingStatus = BookingStatus.pending
    total_amount_cents: int
    currency: str = "USD"
    notes: Optional[str] = None


class BookingCreate(BookingBase):
    pass


class BookingRead(BookingBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommentBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    message: str


class CommentCreate(CommentBase):
    pass


class CommentRead(CommentBase):
    id: int
    package_id: int
    package_title: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DepartureBase(BaseModel):
    package_id: int
    start_date: datetime
    end_date: Optional[datetime] = None
    capacity_total: int
    price_cents: Optional[int] = None
    deposit_percent: Optional[int] = None
    is_active: bool = True


class DepartureCreate(DepartureBase):
    pass


class DepartureRead(DepartureBase):
    id: int
    capacity_reserved: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SeatHoldCreate(BaseModel):
    quantity: int = Field(gt=0)
    buyer_name: Optional[str] = None
    buyer_email: Optional[EmailStr] = None


class SeatHoldRead(BaseModel):
    id: int
    departure_id: int
    quantity: int
    expires_at: datetime
    status: str
    capacity_available: int
    deposit_percent: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class ExtraBase(BaseModel):
    package_id: int
    departure_id: Optional[int] = None
    name: str
    price_cents: int
    per_person: bool = True


class ExtraCreate(ExtraBase):
    pass


class ExtraRead(ExtraBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ActivityRead(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class PurchaseInit(BaseModel):
    package_id: Optional[int] = None
    departure_id: Optional[int] = None
    hold_id: Optional[int] = None
    quantity: int = 1
    amount_cents: int
    currency: str = "CLP"
    buyer_name: Optional[str] = None
    buyer_email: Optional[EmailStr] = None
    return_url: Optional[str] = None  # opcional, usa base por defecto


class PurchaseInitResponse(BaseModel):
    id: int
    token: str
    url: str


class PurchaseConfirm(BaseModel):
    token_ws: str


class PurchaseRead(BaseModel):
    id: int
    package_id: Optional[int] = None
    departure_id: Optional[int] = None
    hold_id: Optional[int] = None
    quantity: int = 1
    deposit_percent: Optional[int] = None
    amount_cents: int
    currency: str
    status: str
    token_ws: Optional[str] = None
    buy_order: Optional[str] = None
    session_id: Optional[str] = None
    authorization_code: Optional[str] = None
    response_code: Optional[int] = None
    payment_type_code: Optional[str] = None
    installments_number: Optional[int] = None
    transaction_date: Optional[datetime] = None
    card_detail: Optional[str] = None
    commerce_code: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
