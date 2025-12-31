from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, get_db
from .mailer import send_email
from .payments import init_transaction, confirm_transaction

Base.metadata.create_all(bind=engine)  # swap for Alembic in production

app = FastAPI(title="Chile-Turismo.cl API", version="0.1.0")

# Permitir frontend local; ajustar dominios según despliegue
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3003",
        "http://127.0.0.1:3003",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def healthcheck():
    return {"status": "ok"}


@app.post("/destinations", response_model=schemas.DestinationRead, status_code=status.HTTP_201_CREATED)
def create_destination(payload: schemas.DestinationCreate, db: Session = Depends(get_db)):
    return crud.create_destination(db, payload)


@app.get("/destinations", response_model=list[schemas.DestinationRead])
def list_destinations(db: Session = Depends(get_db)):
    return crud.list_destinations(db)


@app.post("/packages", response_model=schemas.PackageRead, status_code=status.HTTP_201_CREATED)
def create_package(payload: schemas.PackageCreate, db: Session = Depends(get_db)):
    # Basic protection for duplicate slugs
    existing = db.query(models.Package).filter(models.Package.slug == payload.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Slug ya existe para otro paquete.",
        )
    return crud.create_package(db, payload)


@app.get("/packages", response_model=list[schemas.PackageRead])
def list_packages(db: Session = Depends(get_db)):
    return crud.list_packages(db)


@app.get("/packages/{package_id}", response_model=schemas.PackageRead)
def get_package(package_id: int, db: Session = Depends(get_db)):
    package = crud.get_package(db, package_id)
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paquete no encontrado.")
    return package


@app.get("/packages/{package_id}/departures", response_model=list[schemas.DepartureRead])
def list_departures(package_id: int, db: Session = Depends(get_db)):
    package = crud.get_package(db, package_id)
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paquete no encontrado.")
    return crud.list_departures(db, package_id)


@app.post("/departures/{departure_id}/hold", response_model=schemas.SeatHoldRead, status_code=status.HTTP_201_CREATED)
def create_hold(departure_id: int, payload: schemas.SeatHoldCreate, db: Session = Depends(get_db)):
    departure = crud.get_departure(db, departure_id)
    if not departure or not departure.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Salida no encontrada.")
    crud.cleanup_expired_holds(db, departure_id=departure_id)
    try:
        hold = crud.create_seat_hold(db, departure, payload.quantity, payload.buyer_name, payload.buyer_email)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    available = (departure.capacity_total or 0) - (departure.capacity_reserved or 0)
    deposit_percent = departure.deposit_percent if departure.deposit_percent is not None else departure.package.deposit_percent_default
    return schemas.SeatHoldRead(
        id=hold.id,
        departure_id=hold.departure_id,
        quantity=hold.quantity,
        expires_at=hold.expires_at,
        status=hold.status.value,
        capacity_available=available,
        deposit_percent=deposit_percent,
    )


@app.post("/customers", response_model=schemas.CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(payload: schemas.CustomerCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Customer).filter(models.Customer.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un cliente con ese correo.",
        )
    return crud.create_customer(db, payload)


@app.post("/bookings", response_model=schemas.BookingRead, status_code=status.HTTP_201_CREATED)
def create_booking(payload: schemas.BookingCreate, db: Session = Depends(get_db)):
    return crud.create_booking(db, payload)


@app.get("/bookings", response_model=list[schemas.BookingRead])
def list_bookings(db: Session = Depends(get_db)):
    return crud.list_bookings(db)


@app.post(
    "/packages/{package_id}/comments",
    response_model=schemas.CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    package_id: int,
    payload: schemas.CommentCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    package = crud.get_package(db, package_id)
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paquete no encontrado.")

    ip_address = request.client.host if request.client else None
    comment = crud.create_comment(db, package, payload, ip_address)

    # Enviar correo (best-effort)
    body = (
        f"Nuevo comentario para '{package.title}'\n"
        f"Nombre: {payload.name}\n"
        f"Email: {payload.email}\n"
        f"Teléfono: {payload.phone or 'N/A'}\n"
        f"Mensaje:\n{payload.message}\n"
        f"IP: {ip_address or 'desconocida'}\n"
    )
    error = send_email(
        subject=f"Comentario nuevo - {package.title}",
        body=body,
        to_address="turismo@cmsystem.cl",
    )
    if error:
        # No rompemos la creación si falla el correo
        print(f"[email] No se pudo enviar correo: {error}")

    return comment


@app.get("/packages/{package_id}/comments", response_model=list[schemas.CommentRead])
def list_comments(package_id: int, db: Session = Depends(get_db)):
    package = crud.get_package(db, package_id)
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paquete no encontrado.")
    return crud.list_comments(db, package_id)


@app.get("/packages/{package_id}/extras", response_model=list[schemas.ExtraRead])
def list_extras(package_id: int, departure_id: int | None = None, db: Session = Depends(get_db)):
    package = crud.get_package(db, package_id)
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paquete no encontrado.")
    return crud.list_extras(db, package_id, departure_id)


@app.get("/activities", response_model=list[schemas.ActivityRead])
def list_activities(db: Session = Depends(get_db)):
    return db.query(models.Activity).order_by(models.Activity.name.asc()).all()


@app.post("/payments/webpay/init", response_model=schemas.PurchaseInitResponse)
def webpay_init(payload: schemas.PurchaseInit, db: Session = Depends(get_db)):
    return init_transaction(db, payload)


@app.post("/payments/webpay/confirm", response_model=schemas.PurchaseRead)
def webpay_confirm(payload: schemas.PurchaseConfirm, db: Session = Depends(get_db)):
    return confirm_transaction(db, payload.token_ws)


@app.get("/payments/{purchase_id}", response_model=schemas.PurchaseRead)
def get_purchase(purchase_id: int, db: Session = Depends(get_db)):
    purchase = db.query(models.Purchase).filter(models.Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compra no encontrada.")
    return purchase
