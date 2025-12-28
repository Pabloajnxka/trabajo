import uuid
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from transbank.common.integration_type import IntegrationType
from transbank.common.options import WebpayOptions
from transbank.webpay.webpay_plus.transaction import Transaction

from .config import settings
from . import models, schemas


def peso_amount_from_cents(amount_cents: int, currency: str) -> int:
    # Webpay espera CLP en pesos (sin centavos). Si no es CLP, se asume ya en base 1.
    if currency == "CLP":
        return int(amount_cents / 100)
    return int(amount_cents)


def init_transaction(db: Session, payload: schemas.PurchaseInit) -> schemas.PurchaseInitResponse:
    if payload.currency != "CLP":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Webpay demo solo acepta CLP.",
        )

    buy_order = uuid.uuid4().hex[:26]
    session_id = uuid.uuid4().hex[:26]
    amount = peso_amount_from_cents(payload.amount_cents, payload.currency)
    return_base = payload.return_url or settings.webpay_return_base
    return_url = f"{return_base}?purchase_id={{purchase_id}}"

    purchase = models.Purchase(
        package_id=payload.package_id,
        buyer_name=payload.buyer_name,
        buyer_email=payload.buyer_email,
        amount_cents=payload.amount_cents,
        currency=payload.currency,
        status=models.PurchaseStatus.created,
        buy_order=buy_order,
        session_id=session_id,
    )
    db.add(purchase)
    db.commit()
    db.refresh(purchase)

    tx = Transaction(
        WebpayOptions(
            commerce_code=settings.webpay_commerce_code,
            api_key=settings.webpay_api_key,
            integration_type=IntegrationType.TEST,
        )
    )
    resp = tx.create(
        buy_order=buy_order,
        session_id=session_id,
        amount=amount,
        return_url=return_url.format(purchase_id=purchase.id),
    )

    if not resp.get("token") or not resp.get("url"):
        raise HTTPException(status_code=500, detail="No se pudo iniciar la transacción Webpay")

    purchase.token_ws = resp["token"]
    db.commit()

    return schemas.PurchaseInitResponse(id=purchase.id, token=resp["token"], url=resp["url"])


def confirm_transaction(db: Session, token_ws: str) -> models.Purchase:
    purchase = (
        db.query(models.Purchase)
        .filter(models.Purchase.token_ws == token_ws)
        .first()
    )
    if not purchase:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compra no encontrada para token")

    tx = Transaction(
        WebpayOptions(
            commerce_code=settings.webpay_commerce_code,
            api_key=settings.webpay_api_key,
            integration_type=IntegrationType.TEST,
        )
    )
    resp = tx.commit(token_ws)

    purchase.response_code = resp.get("response_code")
    purchase.authorization_code = resp.get("authorization_code")
    purchase.payment_type_code = resp.get("payment_type_code")
    purchase.installments_number = resp.get("installments_number")
    purchase.transaction_date = (
        datetime.fromisoformat(resp["transaction_date"]) if resp.get("transaction_date") else None
    )
    if resp.get("card_detail"):
        purchase.card_detail = resp["card_detail"].get("card_number")
    purchase.commerce_code = resp.get("commerce_code")
    purchase.amount_cents = int(resp.get("amount", 0) * 100)

    if resp.get("response_code") == 0:
        purchase.status = models.PurchaseStatus.approved
    else:
        purchase.status = models.PurchaseStatus.rejected

    db.commit()
    db.refresh(purchase)
    return purchase
