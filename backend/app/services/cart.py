import json
from typing import Optional

import redis.asyncio as redis
from bson import ObjectId

from app.config import settings
from app.graphql.types.cart import CartItemType, CartType
from app.models.product import Product

CART_TTL = 30 * 24 * 3600  # 30 days


class CartService:
    def __init__(self):
        self._redis: Optional[redis.Redis] = None

    async def _get_redis(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(settings.redis_url, decode_responses=True)
        return self._redis

    def _key(self, user_id: str) -> str:
        return f"cart:{user_id}"

    def _item_key(self, product_id: str, variant_name: str) -> str:
        return f"{product_id}:{variant_name}" if variant_name else product_id

    async def get_cart(self, user_id: str) -> CartType:
        r = await self._get_redis()
        raw = await r.hgetall(self._key(user_id))
        items = []
        subtotal = 0.0

        for key, val in raw.items():
            data = json.loads(val)
            product = await Product.get(ObjectId(data["product_id"]))
            if not product:
                continue
            price = product.price
            # Find variant price if applicable
            if data.get("variant_name"):
                for v in product.variants:
                    if v.name == data["variant_name"]:
                        price = v.price
                        break
            item = CartItemType(
                product_id=str(product.id),
                product_name=product.name,
                product_image=product.images[0] if product.images else "",
                variant_name=data.get("variant_name", ""),
                price=price,
                quantity=data["quantity"],
                stock=product.stock,
            )
            items.append(item)
            subtotal += price * data["quantity"]

        return CartType(items=items, subtotal=round(subtotal, 2), item_count=sum(i.quantity for i in items))

    async def add_item(self, user_id: str, product_id: str, quantity: int, variant_name: str = "") -> CartType:
        r = await self._get_redis()
        key = self._key(user_id)
        item_key = self._item_key(product_id, variant_name)

        existing = await r.hget(key, item_key)
        if existing:
            data = json.loads(existing)
            data["quantity"] += quantity
        else:
            data = {"product_id": product_id, "quantity": quantity, "variant_name": variant_name}

        await r.hset(key, item_key, json.dumps(data))
        await r.expire(key, CART_TTL)
        return await self.get_cart(user_id)

    async def update_quantity(self, user_id: str, product_id: str, quantity: int, variant_name: str = "") -> CartType:
        r = await self._get_redis()
        key = self._key(user_id)
        item_key = self._item_key(product_id, variant_name)

        if quantity <= 0:
            await r.hdel(key, item_key)
        else:
            data = {"product_id": product_id, "quantity": quantity, "variant_name": variant_name}
            await r.hset(key, item_key, json.dumps(data))
            await r.expire(key, CART_TTL)

        return await self.get_cart(user_id)

    async def remove_item(self, user_id: str, product_id: str, variant_name: str = "") -> CartType:
        r = await self._get_redis()
        item_key = self._item_key(product_id, variant_name)
        await r.hdel(self._key(user_id), item_key)
        return await self.get_cart(user_id)

    async def clear(self, user_id: str):
        r = await self._get_redis()
        await r.delete(self._key(user_id))
