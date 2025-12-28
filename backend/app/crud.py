from sqlalchemy.orm import Session

from typing import Optional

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
