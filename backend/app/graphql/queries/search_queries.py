from typing import Optional

import strawberry

from app.graphql.types.product import ProductType, ProductVariantType
from app.models.category import Category
from app.models.product import Product, ProductStatus
from app.models.vendor import Vendor


@strawberry.type
class SearchSuggestion:
    name: str
    slug: str
    image: str
    price: float


@strawberry.type
class FacetCount:
    label: str
    value: str
    count: int


@strawberry.type
class SearchFacets:
    categories: list[FacetCount]
    price_ranges: list[FacetCount]


@strawberry.type
class SearchResult:
    products: list[ProductType]
    total: int
    facets: SearchFacets


@strawberry.type
class SearchQueries:
    @strawberry.field
    async def search(
        self,
        query: str,
        category_id: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        page: int = 1,
        per_page: int = 20,
    ) -> SearchResult:
        match_stage: dict = {"$text": {"$search": query}, "status": ProductStatus.PUBLISHED.value}
        if category_id:
            from bson import ObjectId
            match_stage["category_id"] = ObjectId(category_id)
        if min_price is not None:
            match_stage.setdefault("price", {})["$gte"] = min_price
        if max_price is not None:
            match_stage.setdefault("price", {})["$lte"] = max_price

        pipeline = [
            {"$match": match_stage},
            {"$sort": {"score": {"$meta": "textScore"}, "rating": -1}},
            {
                "$facet": {
                    "products": [{"$skip": (page - 1) * per_page}, {"$limit": per_page}],
                    "total": [{"$count": "count"}],
                    "categories": [
                        {"$group": {"_id": "$category_id", "count": {"$sum": 1}}},
                    ],
                    "price_ranges": [
                        {
                            "$bucket": {
                                "groupBy": "$price",
                                "boundaries": [0, 25, 50, 100, 250, 500, 10000],
                                "default": "Other",
                                "output": {"count": {"$sum": 1}},
                            }
                        }
                    ],
                }
            },
        ]

        result = await Product.aggregate(pipeline).to_list()
        data = result[0] if result else {"products": [], "total": [], "categories": [], "price_ranges": []}

        raw_products = data["products"]
        total = data["total"][0]["count"] if data["total"] else 0

        # Resolve vendor/category names
        from bson import ObjectId
        vendor_ids = set()
        category_ids = set()
        for p in raw_products:
            if "vendor" in p and "$id" in p["vendor"]:
                vendor_ids.add(p["vendor"]["$id"])
            if "category_id" in p:
                category_ids.add(p["category_id"])

        vendors = {v.id: v.store_name for v in await Vendor.find({"_id": {"$in": list(vendor_ids)}}).to_list()}
        categories = {c.id: c.name for c in await Category.find({"_id": {"$in": list(category_ids)}}).to_list()}

        products = []
        for p in raw_products:
            vid = p.get("vendor", {}).get("$id")
            products.append(
                ProductType(
                    id=str(p["_id"]),
                    name=p["name"],
                    slug=p["slug"],
                    description=p.get("description", ""),
                    short_description=p.get("short_description", ""),
                    vendor_id=str(vid) if vid else "",
                    vendor_name=vendors.get(vid, "") if vid else "",
                    category_id=str(p.get("category_id", "")),
                    category_name=categories.get(p.get("category_id"), ""),
                    images=p.get("images", []),
                    price=p.get("price", 0),
                    compare_at_price=p.get("compare_at_price"),
                    variants=[
                        ProductVariantType(
                            name=v["name"], sku=v.get("sku", ""), price=v["price"],
                            compare_at_price=v.get("compare_at_price"),
                            stock=v.get("stock", 0), attributes=v.get("attributes", {}),
                        )
                        for v in p.get("variants", [])
                    ],
                    stock=p.get("stock", 0),
                    sku=p.get("sku", ""),
                    tags=p.get("tags", []),
                    status=p.get("status", "published"),
                    rating=p.get("rating", 0),
                    review_count=p.get("review_count", 0),
                    is_featured=p.get("is_featured", False),
                    created_at=p.get("created_at"),
                    updated_at=p.get("updated_at"),
                )
            )

        price_labels = {"0": "$0-25", "25": "$25-50", "50": "$50-100", "100": "$100-250", "250": "$250-500", "500": "$500+"}
        cat_facets = [
            FacetCount(label=categories.get(c["_id"], str(c["_id"])), value=str(c["_id"]), count=c["count"])
            for c in data["categories"]
        ]
        price_facets = [
            FacetCount(
                label=price_labels.get(str(int(pr.get("_id", 0))), str(pr.get("_id", ""))),
                value=str(pr.get("_id", "")),
                count=pr["count"],
            )
            for pr in data["price_ranges"]
        ]

        return SearchResult(
            products=products,
            total=total,
            facets=SearchFacets(categories=cat_facets, price_ranges=price_facets),
        )

    @strawberry.field
    async def search_suggestions(self, query: str, limit: int = 5) -> list[SearchSuggestion]:
        products = await Product.find(
            {"$text": {"$search": query}, "status": ProductStatus.PUBLISHED.value}
        ).sort([("score", {"$meta": "textScore"})]).limit(limit).to_list()

        return [
            SearchSuggestion(
                name=p.name,
                slug=p.slug,
                image=p.images[0] if p.images else "",
                price=p.price,
            )
            for p in products
        ]
