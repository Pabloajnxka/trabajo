from sqlalchemy.orm import Session

from typing import Optional
from datetime import datetime, timedelta

from . import models, schemas


def create_destination(db: Session, payload: schemas.DestinationCreate) -> models.Destination:
    destination = models.Destination(**payload.model_dump())
    db.add(destination)
    db.commit()
    db.refresh(destination)
    return destination


def list_destinations(db: Session) -> list[models.Destination]:
    return db.query(models.Destination).order_by(models.Destination.created_at.desc()).all()


def create_package(db: Session, payload: schemas.PackageCreate) -> models.Package:
    images = payload.images
    details = payload.details
    faqs = payload.faqs
    package_data = payload.model_dump(exclude={"images", "details", "faqs"})
    package = models.Package(**package_data)
    db.add(package)
    db.flush()  # assign package.id for images

    for img in images:
        package.images.append(models.PackageImage(**img.model_dump()))

    for d in details:
        package.details.append(models.PackageDetail(**d.model_dump()))

    for f in faqs:
        package.faqs.append(models.PackageFaq(**f.model_dump()))

    db.commit()
    db.refresh(package)
    return package


def list_packages(db: Session) -> list[models.Package]:
    return (
        db.query(models.Package)
        .filter(models.Package.is_active.is_(True))
        .order_by(models.Package.created_at.desc())
        .all()
    )


def get_package(db: Session, package_id: int) -> Optional[models.Package]:
    return db.query(models.Package).filter(models.Package.id == package_id).first()


def create_customer(db: Session, payload: schemas.CustomerCreate) -> models.Customer:
    customer = models.Customer(**payload.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def create_booking(db: Session, payload: schemas.BookingCreate) -> models.Booking:
    booking = models.Booking(**payload.model_dump())
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def list_bookings(db: Session) -> list[models.Booking]:
    return (
        db.query(models.Booking)
        .order_by(models.Booking.created_at.desc())
        .all()
    )


from typing import Optional
def create_comment(
    db: Session,
    package: models.Package,
    payload: schemas.CommentCreate,
    ip_address: Optional[str],
) -> models.Comment:
    comment = models.Comment(
        package_id=package.id,
        package_title=package.title,
        ip_address=ip_address,
        **payload.model_dump(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def list_comments(db: Session, package_id: int) -> list[models.Comment]:
    return (
        db.query(models.Comment)
        .filter(models.Comment.package_id == package_id)
        .order_by(models.Comment.created_at.desc())
        .all()
    )


def list_extras(db: Session, package_id: int, departure_id: Optional[int] = None) -> list[models.Extra]:
    query = db.query(models.Extra).filter(models.Extra.package_id == package_id)
    if departure_id is not None:
        query = query.filter(models.Extra.departure_id == departure_id)
    else:
        query = query.filter(models.Extra.departure_id.is_(None))
    return query.order_by(models.Extra.created_at.asc()).all()


def create_extra(db: Session, payload: schemas.ExtraCreate) -> models.Extra:
    extra = models.Extra(**payload.model_dump())
    db.add(extra)
    db.commit()
    db.refresh(extra)
    return extra


def get_or_create_activity(db: Session, name: str) -> models.Activity:
    act = db.query(models.Activity).filter(models.Activity.name == name).first()
    if act:
        return act
    act = models.Activity(name=name)
    db.add(act)
    db.commit()
    db.refresh(act)
    return act


def get_departure(db: Session, departure_id: int) -> Optional[models.Departure]:
    return db.query(models.Departure).filter(models.Departure.id == departure_id).first()


def list_departures(db: Session, package_id: int) -> list[models.Departure]:
    cleanup_expired_holds(db, package_id=package_id)
    return (
        db.query(models.Departure)
        .filter(models.Departure.package_id == package_id, models.Departure.is_active.is_(True))
        .order_by(models.Departure.start_date.asc())
        .all()
    )


def cleanup_expired_holds(db: Session, departure_id: Optional[int] = None, package_id: Optional[int] = None):
    now = datetime.utcnow()
    query = db.query(models.SeatHold).join(models.Departure)
    query = query.filter(models.SeatHold.status == models.SeatHoldStatus.active, models.SeatHold.expires_at < now)
    if departure_id:
        query = query.filter(models.SeatHold.departure_id == departure_id)
    if package_id:
        query = query.filter(models.Departure.package_id == package_id)
    expired = query.all()
    for hold in expired:
        hold.status = models.SeatHoldStatus.released
        dep = hold.departure
        dep.capacity_reserved = max(0, (dep.capacity_reserved or 0) - hold.quantity)
    if expired:
        db.commit()


def create_seat_hold(db: Session, departure: models.Departure, quantity: int, buyer_name: Optional[str], buyer_email: Optional[str]) -> models.SeatHold:
    cleanup_expired_holds(db, departure_id=departure.id)
    available = (departure.capacity_total or 0) - (departure.capacity_reserved or 0)
    if quantity > available:
        raise ValueError("No hay cupos suficientes para esta salida.")
    hold = models.SeatHold(
        departure_id=departure.id,
        quantity=quantity,
        buyer_name=buyer_name,
        buyer_email=buyer_email,
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    )
    departure.capacity_reserved = (departure.capacity_reserved or 0) + quantity
    db.add(hold)
    db.commit()
    db.refresh(hold)
    return hold


def get_seat_hold(db: Session, hold_id: int) -> Optional[models.SeatHold]:
    return db.query(models.SeatHold).filter(models.SeatHold.id == hold_id).first()


def release_hold(db: Session, hold: models.SeatHold):
    if hold.status != models.SeatHoldStatus.active:
        return
    hold.status = models.SeatHoldStatus.released
    dep = hold.departure
    dep.capacity_reserved = max(0, (dep.capacity_reserved or 0) - hold.quantity)
    db.commit()


def mark_hold_converted(db: Session, hold: models.SeatHold):
    if hold.status == models.SeatHoldStatus.active:
        hold.status = models.SeatHoldStatus.converted
        db.commit()
