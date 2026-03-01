import stripe
from fastapi import APIRouter, HTTPException, Request

from app.config import settings
from app.models.order import Order, OrderStatus
from app.models.vendor import Vendor

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

stripe.api_key = settings.stripe_secret_key


@router.post("/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        pi_id = payment_intent["id"]

        order = await Order.find_one(Order.stripe_payment_intent_id == pi_id)
        if order:
            order.status = OrderStatus.PAID
            await order.save()

            # Update vendor stats
            for item in order.items:
                vendor = await Vendor.get(item.vendor_id)
                if vendor:
                    vendor.total_sales += item.quantity
                    vendor.total_revenue += item.total
                    await vendor.save()

    elif event["type"] == "payment_intent.payment_failed":
        payment_intent = event["data"]["object"]
        pi_id = payment_intent["id"]

        order = await Order.find_one(Order.stripe_payment_intent_id == pi_id)
        if order:
            order.status = OrderStatus.CANCELLED
            await order.save()

    return {"received": True}
