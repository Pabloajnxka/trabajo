from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Boolean,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class BookingStatus(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"


class Destination(Base):
    __tablename__ = "destinations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    country: Mapped[str] = mapped_column(String(80), nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(80))
    city: Mapped[Optional[str]] = mapped_column(String(80))
    commune: Mapped[Optional[str]] = mapped_column(String(80))
    summary: Mapped[Optional[str]] = mapped_column(Text())
    hero_image_url: Mapped[Optional[str]] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    packages: Mapped[list["Package"]] = relationship(
        back_populates="destination", cascade="all, delete-orphan"
    )


class Package(Base):
    __tablename__ = "packages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    summary: Mapped[Optional[str]] = mapped_column(Text())
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    available_slots: Mapped[Optional[int]] = mapped_column(Integer)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    deposit_percent_default: Mapped[Optional[int]] = mapped_column(Integer)  # 20, 30, 50, 100 etc
    hero_image_url: Mapped[Optional[str]] = mapped_column(String(255))
    map_embed: Mapped[Optional[str]] = mapped_column(Text())
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    destination: Mapped["Destination"] = relationship(back_populates="packages")
    images: Mapped[list["PackageImage"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )
    details: Mapped[list["PackageDetail"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )
    faqs: Mapped[list["PackageFaq"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )
    bookings: Mapped[list["Booking"]] = relationship(back_populates="package")
    departures: Mapped[list["Departure"]] = relationship(back_populates="package", cascade="all, delete-orphan")
    extras: Mapped[list["Extra"]] = relationship("Extra", cascade="all, delete-orphan")
    activities: Mapped[list["Activity"]] = relationship(
        "Activity",
        secondary="package_activities",
        back_populates="packages",
    )


class PackageImage(Base):
    __tablename__ = "package_images"
    __table_args__ = (UniqueConstraint("package_id", "position"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id", ondelete="CASCADE"), nullable=False
    )
    url: Mapped[str] = mapped_column(String(255), nullable=False)
    alt_text: Mapped[Optional[str]] = mapped_column(String(180))
    position: Mapped[int] = mapped_column(Integer, default=1)

    package: Mapped["Package"] = relationship(back_populates="images")


class PackageDetail(Base):
    __tablename__ = "package_details"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=1)

    package: Mapped["Package"] = relationship(back_populates="details")


class PackageFaq(Base):
    __tablename__ = "package_faqs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id", ondelete="CASCADE"), nullable=False
    )
    question: Mapped[str] = mapped_column(String(200), nullable=False)
    answer: Mapped[str] = mapped_column(Text(), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=1)

    package: Mapped["Package"] = relationship(back_populates="faqs")


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False, unique=True, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(30))
    locale: Mapped[Optional[str]] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="customer")


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )
    travelers: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[BookingStatus] = mapped_column(
        SqlEnum(BookingStatus), default=BookingStatus.pending, nullable=False
    )
    total_amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    notes: Mapped[Optional[str]] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    package: Mapped["Package"] = relationship(back_populates="bookings")
    customer: Mapped["Customer"] = relationship(back_populates="bookings")


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id", ondelete="CASCADE"), nullable=False
    )
    package_title: Mapped[Optional[str]] = mapped_column(String(200))
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30))
    message: Mapped[str] = mapped_column(Text(), nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    package: Mapped["Package"] = relationship()


class Departure(Base):
    __tablename__ = "departures"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    capacity_total: Mapped[int] = mapped_column(Integer, nullable=False)
    capacity_reserved: Mapped[int] = mapped_column(Integer, default=0)
    price_cents: Mapped[Optional[int]] = mapped_column(Integer)  # puede sobrescribir el precio del package
    deposit_percent: Mapped[Optional[int]] = mapped_column(Integer)  # si es None usa el del package o 100%
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    package: Mapped["Package"] = relationship(back_populates="departures")


class SeatHoldStatus(str, Enum):
    active = "active"
    released = "released"
    converted = "converted"


class SeatHold(Base):
    __tablename__ = "seat_holds"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    departure_id: Mapped[int] = mapped_column(ForeignKey("departures.id", ondelete="CASCADE"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    buyer_name: Mapped[Optional[str]] = mapped_column(String(160))
    buyer_email: Mapped[Optional[str]] = mapped_column(String(180))
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[SeatHoldStatus] = mapped_column(SqlEnum(SeatHoldStatus), default=SeatHoldStatus.active)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    departure: Mapped["Departure"] = relationship()


class Extra(Base):
    __tablename__ = "extras"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    departure_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departures.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    per_person: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    package: Mapped["Package"] = relationship()


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    packages: Mapped[list["Package"]] = relationship(
        "Package",
        secondary="package_activities",
        back_populates="activities",
    )


class PackageActivity(Base):
    __tablename__ = "package_activities"
    __table_args__ = (UniqueConstraint("package_id", "activity_id"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[int] = mapped_column(ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    activity_id: Mapped[int] = mapped_column(ForeignKey("activities.id", ondelete="CASCADE"), nullable=False)


class PurchaseStatus(str, Enum):
    created = "created"
    approved = "approved"
    rejected = "rejected"
    error = "error"


class Purchase(Base):
    __tablename__ = "purchases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    package_id: Mapped[Optional[int]] = mapped_column(ForeignKey("packages.id", ondelete="SET NULL"))
    departure_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departures.id", ondelete="SET NULL"))
    hold_id: Mapped[Optional[int]] = mapped_column(ForeignKey("seat_holds.id", ondelete="SET NULL"))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    deposit_percent: Mapped[Optional[int]] = mapped_column(Integer)
    buyer_name: Mapped[Optional[str]] = mapped_column(String(160))
    buyer_email: Mapped[Optional[str]] = mapped_column(String(180))
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="CLP")
    status: Mapped[PurchaseStatus] = mapped_column(SqlEnum(PurchaseStatus), default=PurchaseStatus.created)
    token_ws: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
    buy_order: Mapped[Optional[str]] = mapped_column(String(26), unique=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(26))
    authorization_code: Mapped[Optional[str]] = mapped_column(String(30))
    response_code: Mapped[Optional[int]] = mapped_column(Integer)
    payment_type_code: Mapped[Optional[str]] = mapped_column(String(4))
    installments_number: Mapped[Optional[int]] = mapped_column(Integer)
    transaction_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    card_detail: Mapped[Optional[str]] = mapped_column(String(20))
    commerce_code: Mapped[Optional[str]] = mapped_column(String(15))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    package: Mapped["Package"] = relationship()
