from datetime import datetime, timedelta

import strawberry
from bson import ObjectId
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.models.order import Order
from app.models.product import Product
from app.models.review import Review
from app.models.vendor import Vendor


@strawberry.type
class RevenuePoint:
    date: str
    revenue: float
    orders: int


@strawberry.type
class OrderStatusCount:
    status: str
    count: int


@strawberry.type
class TopProduct:
    product_id: str
    name: str
    revenue: float
    units_sold: int


@strawberry.type
class VendorAnalytics:
    total_revenue: float
    total_orders: int
    total_products: int
    average_rating: float
    revenue_chart: list[RevenuePoint]
    order_status_breakdown: list[OrderStatusCount]
    top_products: list[TopProduct]
    recent_reviews_count: int


@strawberry.type
class AnalyticsQueries:
    @strawberry.field
    async def vendor_analytics(
        self, info: Info[Context, None], vendor_id: PyObjectId
    ) -> VendorAnalytics | None:
        user = info.context.user
        if not user:
            return None

        vendor = await Vendor.get(ObjectId(str(vendor_id)))
        if not vendor or str(vendor.user.ref.id) != str(user.id):
            return None

        # Total products
        total_products = await Product.find({"vendor.$id": vendor.id}).count()

        # Orders containing this vendor's items
        orders = await Order.find({"items.vendor_id": vendor.id}).to_list()
        total_orders = len(orders)

        # Revenue calculation
        total_revenue = 0.0
        product_sales: dict[str, dict] = {}
        for order in orders:
            for item in order.items:
                if item.vendor_id == vendor.id:
                    total_revenue += item.total
                    pid = str(item.product_id)
                    if pid not in product_sales:
                        product_sales[pid] = {"name": item.product_name, "revenue": 0, "units": 0}
                    product_sales[pid]["revenue"] += item.total
                    product_sales[pid]["units"] += item.quantity

        # Revenue chart (last 30 days)
        now = datetime.utcnow()
        revenue_chart = []
        for i in range(30):
            day = now - timedelta(days=29 - i)
            day_str = day.strftime("%Y-%m-%d")
            day_revenue = 0.0
            day_orders = 0
            for order in orders:
                if order.created_at.strftime("%Y-%m-%d") == day_str:
                    for item in order.items:
                        if item.vendor_id == vendor.id:
                            day_revenue += item.total
                    day_orders += 1
            revenue_chart.append(RevenuePoint(date=day_str, revenue=round(day_revenue, 2), orders=day_orders))

        # Order status breakdown
        status_counts: dict[str, int] = {}
        for order in orders:
            status_counts[order.status.value] = status_counts.get(order.status.value, 0) + 1
        order_status_breakdown = [
            OrderStatusCount(status=s, count=c) for s, c in status_counts.items()
        ]

        # Top products
        top_products = sorted(product_sales.items(), key=lambda x: x[1]["revenue"], reverse=True)[:5]
        top_products_list = [
            TopProduct(
                product_id=pid,
                name=data["name"],
                revenue=round(data["revenue"], 2),
                units_sold=data["units"],
            )
            for pid, data in top_products
        ]

        # Recent reviews
        product_ids = [p.id for p in await Product.find({"vendor.$id": vendor.id}).to_list()]
        recent_reviews = await Review.find(
            {"product_id": {"$in": product_ids}, "created_at": {"$gte": now - timedelta(days=30)}}
        ).count()

        return VendorAnalytics(
            total_revenue=round(total_revenue, 2),
            total_orders=total_orders,
            total_products=total_products,
            average_rating=vendor.rating,
            revenue_chart=revenue_chart,
            order_status_breakdown=order_status_breakdown,
            top_products=top_products_list,
            recent_reviews_count=recent_reviews,
        )
