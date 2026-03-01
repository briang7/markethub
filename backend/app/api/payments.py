import stripe
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.config import settings
from app.middleware.auth import get_current_user
from app.models.order import Order

router = APIRouter(prefix="/payments", tags=["payments"])

stripe.api_key = settings.stripe_secret_key


class CreatePaymentIntentRequest(BaseModel):
    order_id: str


class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str


@router.post("/create-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(data: CreatePaymentIntentRequest, request: Request):
    user = await get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")

    from bson import ObjectId
    order = await Order.get(ObjectId(data.order_id))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if str(order.user_id) != str(user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    intent = stripe.PaymentIntent.create(
        amount=int(order.total * 100),
        currency="usd",
        metadata={"order_id": str(order.id), "order_number": order.order_number},
    )

    order.stripe_payment_intent_id = intent.id
    await order.save()

    return PaymentIntentResponse(
        client_secret=intent.client_secret,
        payment_intent_id=intent.id,
    )
