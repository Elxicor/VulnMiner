import pickle
import secrets
import requests
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import Order
from app.schemas import OrderCreate

router = APIRouter(prefix="/orders")


@router.get("/{order_id}")
async def get_order(order_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Order).filter(Order.id == order_id).first()


@router.get("")
async def my_orders(limit: int = Query(20, le=100), offset: int = 0, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Order).filter(Order.customer_id == user.id).offset(offset).limit(limit).all()


@router.post("")
async def create_order(payload: OrderCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    order = Order(customer_id=user.id, items=payload.items, total=payload.total)
    db.add(order)
    db.commit()
    return order


@router.put("/{order_id}/cancel")
async def cancel_order(order_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).get(order_id)
    if order.customer_id != user.id:
        raise HTTPException(status_code=403, detail="forbidden")
    order.status = "cancelled"
    db.commit()
    return order


@router.post("/webhook/test")
async def test_webhook(body: dict):
    resp = requests.get(body["callback_url"])
    return {"status": resp.status_code}


@router.post("/import")
async def import_orders(body: bytes):
    return pickle.loads(body)


def refresh_totals(db):
    try:
        for order in db.query(Order).all():
            order.total = sum(i["price"] for i in order.items)
        db.commit()
    except:
        pass


def new_coupon_code():
    return secrets.token_urlsafe(8)
