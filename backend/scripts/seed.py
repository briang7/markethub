"""
MarketHub Seed Script
Populates the database with realistic demo data.
Run: docker compose exec backend python -m scripts.seed
"""

import asyncio
import random
import string
from datetime import datetime, timedelta

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.config import settings
from app.models.category import Category
from app.models.order import Order, OrderItem, OrderStatus, ShippingAddress
from app.models.product import Product, ProductStatus, ProductVariant
from app.models.review import Review
from app.models.user import Address, User, UserRole
from app.models.vendor import Vendor, VendorStatus
from app.models.wishlist import Wishlist
from app.services.auth import hash_password

# ──── Demo data ────

CATEGORIES = [
    {"name": "Electronics", "slug": "electronics", "icon": "cpu-chip", "children": [
        {"name": "Headphones", "slug": "headphones", "icon": ""},
        {"name": "Smart Home", "slug": "smart-home", "icon": ""},
        {"name": "Accessories", "slug": "accessories", "icon": ""},
    ]},
    {"name": "Fashion", "slug": "fashion", "icon": "sparkles", "children": [
        {"name": "Men's Clothing", "slug": "mens-clothing", "icon": ""},
        {"name": "Women's Clothing", "slug": "womens-clothing", "icon": ""},
        {"name": "Shoes", "slug": "shoes", "icon": ""},
    ]},
    {"name": "Home & Garden", "slug": "home-garden", "icon": "home-modern", "children": [
        {"name": "Furniture", "slug": "furniture", "icon": ""},
        {"name": "Kitchen", "slug": "kitchen", "icon": ""},
        {"name": "Decor", "slug": "decor", "icon": ""},
    ]},
    {"name": "Sports & Outdoors", "slug": "sports", "icon": "trophy", "children": [
        {"name": "Fitness", "slug": "fitness", "icon": ""},
        {"name": "Camping", "slug": "camping", "icon": ""},
    ]},
    {"name": "Books & Media", "slug": "books", "icon": "book-open", "children": [
        {"name": "Fiction", "slug": "fiction", "icon": ""},
        {"name": "Non-Fiction", "slug": "non-fiction", "icon": ""},
    ]},
    {"name": "Art & Crafts", "slug": "art", "icon": "paint-brush", "children": [
        {"name": "Paintings", "slug": "paintings", "icon": ""},
        {"name": "Handmade", "slug": "handmade", "icon": ""},
    ]},
    {"name": "Food & Beverages", "slug": "food", "icon": "cake", "children": [
        {"name": "Gourmet", "slug": "gourmet", "icon": ""},
        {"name": "Organic", "slug": "organic", "icon": ""},
    ]},
]

VENDORS = [
    {"store_name": "TechVault", "slug": "techvault", "description": "Premium electronics and gadgets curated for tech enthusiasts. We source the latest innovations from around the world."},
    {"store_name": "EcoWear", "slug": "ecowear", "description": "Sustainable fashion made from organic and recycled materials. Look good while doing good for the planet."},
    {"store_name": "HomeNest", "slug": "homenest", "description": "Beautiful home furnishings and decor to make your space uniquely yours. Handpicked designs from artisan makers."},
    {"store_name": "ActiveEdge", "slug": "activeedge", "description": "Performance gear for athletes and outdoor adventurers. Tested in the field by our team of enthusiasts."},
    {"store_name": "CraftHouse", "slug": "crafthouse", "description": "Handcrafted artisan goods from skilled makers worldwide. Each piece tells a story of tradition and craftsmanship."},
]

PRODUCTS = [
    # TechVault products
    {"name": "Wireless Noise-Cancelling Headphones", "slug": "wireless-noise-cancelling-headphones", "vendor_idx": 0, "cat": "headphones", "price": 199.99, "compare": 249.99, "stock": 45, "desc": "Experience crystal-clear audio with our flagship noise-cancelling headphones. Features 40-hour battery life, premium drivers, and ultra-comfortable memory foam ear cushions.", "short": "Premium ANC headphones with 40hr battery", "tags": ["wireless", "noise-cancelling", "premium"], "featured": True, "variants": [
        {"name": "Midnight Black", "sku": "WNC-BLK", "price": 199.99, "stock": 20, "attrs": {"color": "Black"}},
        {"name": "Arctic White", "sku": "WNC-WHT", "price": 199.99, "stock": 15, "attrs": {"color": "White"}},
        {"name": "Navy Blue", "sku": "WNC-BLU", "price": 209.99, "stock": 10, "attrs": {"color": "Blue"}},
    ]},
    {"name": "Smart Home Hub Pro", "slug": "smart-home-hub-pro", "vendor_idx": 0, "cat": "smart-home", "price": 149.99, "compare": 199.99, "stock": 30, "desc": "Control your entire smart home from one sleek device. Compatible with 500+ smart devices, features a 7-inch touchscreen, and works with all major voice assistants.", "short": "Central smart home controller with touchscreen", "tags": ["smart-home", "hub", "voice-control"], "featured": True, "variants": []},
    {"name": "Ultra-Slim Laptop Stand", "slug": "ultra-slim-laptop-stand", "vendor_idx": 0, "cat": "accessories", "price": 49.99, "compare": None, "stock": 100, "desc": "Ergonomic aluminum laptop stand that elevates your screen to eye level. Folds flat for portability. Compatible with all laptops 11-17 inches.", "short": "Foldable aluminum ergonomic laptop stand", "tags": ["ergonomic", "laptop", "aluminum"], "featured": False, "variants": []},
    {"name": "Wireless Charging Pad Trio", "slug": "wireless-charging-pad-trio", "vendor_idx": 0, "cat": "accessories", "price": 59.99, "compare": 79.99, "stock": 60, "desc": "Charge three devices simultaneously with this sleek wireless charging pad. Supports Qi and MagSafe, with intelligent power distribution.", "short": "3-in-1 wireless charger for all your devices", "tags": ["wireless-charging", "qi", "magsafe"], "featured": False, "variants": []},
    {"name": "Smart Security Camera 4K", "slug": "smart-security-camera-4k", "vendor_idx": 0, "cat": "smart-home", "price": 89.99, "compare": None, "stock": 40, "desc": "4K resolution security camera with AI-powered motion detection, night vision, and two-way audio. Cloud and local storage options available.", "short": "AI-powered 4K security camera", "tags": ["security", "camera", "4k", "ai"], "featured": True, "variants": []},
    {"name": "Portable Bluetooth Speaker", "slug": "portable-bluetooth-speaker", "vendor_idx": 0, "cat": "electronics", "price": 79.99, "compare": 99.99, "stock": 55, "desc": "Waterproof portable speaker with 360-degree sound. 20-hour battery, IPX7 rated, and floats on water. Perfect for outdoor adventures.", "short": "Waterproof 360° speaker, 20hr battery", "tags": ["bluetooth", "speaker", "waterproof", "portable"], "featured": False, "variants": [
        {"name": "Ocean Blue", "sku": "PBS-BLU", "price": 79.99, "stock": 20, "attrs": {"color": "Blue"}},
        {"name": "Forest Green", "sku": "PBS-GRN", "price": 79.99, "stock": 20, "attrs": {"color": "Green"}},
        {"name": "Sunset Orange", "sku": "PBS-ORG", "price": 79.99, "stock": 15, "attrs": {"color": "Orange"}},
    ]},
    # EcoWear products
    {"name": "Organic Cotton Premium T-Shirt", "slug": "organic-cotton-tee", "vendor_idx": 1, "cat": "mens-clothing", "price": 34.99, "compare": None, "stock": 200, "desc": "100% GOTS-certified organic cotton t-shirt. Pre-shrunk, heavyweight 220gsm fabric with a relaxed fit. Dyed with natural plant-based dyes.", "short": "Heavyweight organic cotton tee, natural dyes", "tags": ["organic", "cotton", "sustainable"], "featured": True, "variants": [
        {"name": "S - Natural", "sku": "OCT-S-NAT", "price": 34.99, "stock": 40, "attrs": {"size": "S", "color": "Natural"}},
        {"name": "M - Natural", "sku": "OCT-M-NAT", "price": 34.99, "stock": 50, "attrs": {"size": "M", "color": "Natural"}},
        {"name": "L - Natural", "sku": "OCT-L-NAT", "price": 34.99, "stock": 50, "attrs": {"size": "L", "color": "Natural"}},
        {"name": "XL - Natural", "sku": "OCT-XL-NAT", "price": 34.99, "stock": 30, "attrs": {"size": "XL", "color": "Natural"}},
    ]},
    {"name": "Recycled Denim Jacket", "slug": "recycled-denim-jacket", "vendor_idx": 1, "cat": "mens-clothing", "price": 129.99, "compare": 159.99, "stock": 35, "desc": "Classic denim jacket made from 80% recycled cotton and 20% recycled polyester. Features brass buttons, adjustable waist tabs, and two chest pockets.", "short": "Classic jacket from 80% recycled cotton", "tags": ["recycled", "denim", "sustainable", "jacket"], "featured": False, "variants": []},
    {"name": "Bamboo Fiber Dress", "slug": "bamboo-fiber-dress", "vendor_idx": 1, "cat": "womens-clothing", "price": 89.99, "compare": None, "stock": 60, "desc": "Flowing midi dress crafted from silky bamboo fiber. Naturally antibacterial, moisture-wicking, and incredibly soft against the skin.", "short": "Silky bamboo fiber midi dress", "tags": ["bamboo", "dress", "sustainable", "women"], "featured": True, "variants": [
        {"name": "S - Sage", "sku": "BFD-S-SAG", "price": 89.99, "stock": 15, "attrs": {"size": "S", "color": "Sage"}},
        {"name": "M - Sage", "sku": "BFD-M-SAG", "price": 89.99, "stock": 20, "attrs": {"size": "M", "color": "Sage"}},
        {"name": "L - Sage", "sku": "BFD-L-SAG", "price": 89.99, "stock": 15, "attrs": {"size": "L", "color": "Sage"}},
    ]},
    {"name": "Cork Leather Sneakers", "slug": "cork-leather-sneakers", "vendor_idx": 1, "cat": "shoes", "price": 109.99, "compare": None, "stock": 40, "desc": "Innovative sneakers made with cork leather uppers and recycled rubber soles. Lightweight, water-resistant, and cruelty-free.", "short": "Vegan cork leather sneakers", "tags": ["vegan", "cork", "sneakers", "sustainable"], "featured": False, "variants": []},
    {"name": "Hemp Canvas Tote", "slug": "hemp-canvas-tote", "vendor_idx": 1, "cat": "womens-clothing", "price": 44.99, "compare": None, "stock": 80, "desc": "Durable tote bag woven from organic hemp canvas. Features reinforced handles, interior pocket, and magnetic snap closure.", "short": "Organic hemp canvas everyday tote", "tags": ["hemp", "tote", "bag", "organic"], "featured": False, "variants": []},
    {"name": "Merino Wool Beanie", "slug": "merino-wool-beanie", "vendor_idx": 1, "cat": "accessories", "price": 29.99, "compare": None, "stock": 90, "desc": "Ultra-soft merino wool beanie that's naturally temperature-regulating and odor-resistant. Double-layered for extra warmth.", "short": "Soft merino wool double-layer beanie", "tags": ["merino", "wool", "beanie", "winter"], "featured": False, "variants": []},
    # HomeNest products
    {"name": "Mid-Century Walnut Coffee Table", "slug": "mid-century-walnut-coffee-table", "vendor_idx": 2, "cat": "furniture", "price": 349.99, "compare": 449.99, "stock": 12, "desc": "Handcrafted coffee table in solid American walnut with tapered legs. Features a hidden storage drawer and a natural oil finish that highlights the wood grain.", "short": "Solid walnut coffee table with hidden storage", "tags": ["furniture", "walnut", "mid-century", "table"], "featured": True, "variants": []},
    {"name": "Ceramic Pour-Over Coffee Set", "slug": "ceramic-pour-over-set", "vendor_idx": 2, "cat": "kitchen", "price": 64.99, "compare": None, "stock": 50, "desc": "Artisan-crafted ceramic pour-over coffee dripper with matching carafe. Features a micro-hole filter for clean, full-bodied coffee without paper filters.", "short": "Handmade ceramic pour-over dripper + carafe", "tags": ["coffee", "ceramic", "kitchen", "artisan"], "featured": False, "variants": []},
    {"name": "Handwoven Moroccan Rug 5x8", "slug": "moroccan-rug-5x8", "vendor_idx": 2, "cat": "decor", "price": 289.99, "compare": 399.99, "stock": 8, "desc": "Authentic hand-woven Moroccan Berber rug in natural wool. Each rug is unique, featuring traditional geometric patterns passed down through generations.", "short": "Authentic Berber hand-woven wool rug", "tags": ["rug", "moroccan", "handwoven", "wool"], "featured": True, "variants": []},
    {"name": "Minimalist Ceramic Planter Set", "slug": "ceramic-planter-set", "vendor_idx": 2, "cat": "decor", "price": 39.99, "compare": None, "stock": 70, "desc": "Set of 3 minimalist ceramic planters in graduated sizes. Features drainage holes and matching saucers. Available in matte white or terracotta.", "short": "Set of 3 minimalist ceramic planters", "tags": ["planter", "ceramic", "minimalist", "decor"], "featured": False, "variants": [
        {"name": "Matte White", "sku": "CP-WHT", "price": 39.99, "stock": 35, "attrs": {"color": "White"}},
        {"name": "Terracotta", "sku": "CP-TER", "price": 39.99, "stock": 35, "attrs": {"color": "Terracotta"}},
    ]},
    {"name": "Japanese Cast Iron Teapot", "slug": "cast-iron-teapot", "vendor_idx": 2, "cat": "kitchen", "price": 74.99, "compare": None, "stock": 25, "desc": "Traditional Japanese tetsubin cast iron teapot with enamel interior. Retains heat beautifully and adds trace iron to your tea. Includes stainless steel infuser.", "short": "Traditional Japanese tetsubin teapot", "tags": ["teapot", "cast-iron", "japanese", "tea"], "featured": False, "variants": []},
    {"name": "Live Edge Wooden Shelf", "slug": "live-edge-shelf", "vendor_idx": 2, "cat": "furniture", "price": 129.99, "compare": 159.99, "stock": 20, "desc": "Floating shelf crafted from a single piece of live-edge acacia wood. Each piece is unique with natural bark edges. Includes hidden mounting hardware.", "short": "Live-edge acacia floating shelf", "tags": ["shelf", "live-edge", "wood", "floating"], "featured": False, "variants": []},
    # ActiveEdge products
    {"name": "Carbon Fiber Trekking Poles", "slug": "carbon-fiber-trekking-poles", "vendor_idx": 3, "cat": "camping", "price": 89.99, "compare": 119.99, "stock": 35, "desc": "Ultralight carbon fiber trekking poles weighing just 190g each. Features quick-lock adjustment, cork grips, and carbide tips. Collapses to 24 inches.", "short": "Ultralight 190g carbon fiber poles", "tags": ["trekking", "camping", "carbon-fiber", "ultralight"], "featured": True, "variants": []},
    {"name": "Smart Fitness Tracker Pro", "slug": "fitness-tracker-pro", "vendor_idx": 3, "cat": "fitness", "price": 149.99, "compare": 179.99, "stock": 50, "desc": "Advanced fitness tracker with built-in GPS, heart rate monitoring, SpO2 sensor, and 14-day battery life. Water-resistant to 50m with AMOLED display.", "short": "GPS fitness tracker with 14-day battery", "tags": ["fitness", "tracker", "gps", "health"], "featured": True, "variants": [
        {"name": "Black/Silver", "sku": "FTP-BLK", "price": 149.99, "stock": 25, "attrs": {"color": "Black/Silver"}},
        {"name": "Rose Gold", "sku": "FTP-RSG", "price": 159.99, "stock": 15, "attrs": {"color": "Rose Gold"}},
    ]},
    {"name": "Yoga Mat Premium Cork", "slug": "yoga-mat-cork", "vendor_idx": 3, "cat": "fitness", "price": 69.99, "compare": None, "stock": 40, "desc": "Premium yoga mat with natural cork surface and TPE base. Antimicrobial, non-slip even when wet, and 6mm thick for joint support. Comes with carrying strap.", "short": "Natural cork yoga mat, antimicrobial", "tags": ["yoga", "cork", "fitness", "mat"], "featured": False, "variants": []},
    {"name": "Ultralight Backpacking Tent 2P", "slug": "ultralight-tent-2p", "vendor_idx": 3, "cat": "camping", "price": 249.99, "compare": 329.99, "stock": 15, "desc": "2-person backpacking tent weighing only 1.2kg. Features silnylon fly, breathable mesh body, two doors, and two vestibules. Sets up in under 3 minutes.", "short": "1.2kg 2-person backpacking tent", "tags": ["tent", "camping", "ultralight", "backpacking"], "featured": False, "variants": []},
    {"name": "Stainless Steel Water Bottle", "slug": "steel-water-bottle", "vendor_idx": 3, "cat": "fitness", "price": 34.99, "compare": None, "stock": 120, "desc": "Triple-insulated stainless steel water bottle. Keeps drinks cold 24 hours or hot 12 hours. BPA-free, leak-proof cap, and powder-coated finish.", "short": "Triple-insulated 24hr cold bottle", "tags": ["water-bottle", "insulated", "stainless", "eco"], "featured": False, "variants": [
        {"name": "32oz - Midnight", "sku": "SWB-32-MID", "price": 34.99, "stock": 40, "attrs": {"size": "32oz", "color": "Midnight"}},
        {"name": "32oz - Sage", "sku": "SWB-32-SAG", "price": 34.99, "stock": 40, "attrs": {"size": "32oz", "color": "Sage"}},
        {"name": "24oz - Coral", "sku": "SWB-24-COR", "price": 29.99, "stock": 40, "attrs": {"size": "24oz", "color": "Coral"}},
    ]},
    # CraftHouse products
    {"name": "Handcrafted Leather Wallet", "slug": "handcrafted-leather-wallet", "vendor_idx": 4, "cat": "handmade", "price": 59.99, "compare": None, "stock": 30, "desc": "Full-grain vegetable-tanned leather bifold wallet, hand-stitched with waxed linen thread. Features 8 card slots, 2 note compartments, and an ID window. Ages beautifully with a unique patina.", "short": "Hand-stitched full-grain leather wallet", "tags": ["leather", "wallet", "handcrafted", "artisan"], "featured": True, "variants": [
        {"name": "Cognac", "sku": "HLW-COG", "price": 59.99, "stock": 15, "attrs": {"color": "Cognac"}},
        {"name": "Dark Brown", "sku": "HLW-DBR", "price": 59.99, "stock": 15, "attrs": {"color": "Dark Brown"}},
    ]},
    {"name": "Blown Glass Vase Collection", "slug": "blown-glass-vase", "vendor_idx": 4, "cat": "paintings", "price": 79.99, "compare": 99.99, "stock": 20, "desc": "Hand-blown glass vase with swirling color patterns. Each piece is one-of-a-kind, created by master glassblowers using traditional techniques.", "short": "One-of-a-kind hand-blown glass vase", "tags": ["glass", "vase", "handblown", "art"], "featured": False, "variants": []},
    {"name": "Beeswax Candle Gift Set", "slug": "beeswax-candle-set", "vendor_idx": 4, "cat": "handmade", "price": 44.99, "compare": None, "stock": 50, "desc": "Set of 4 hand-poured beeswax candles with essential oil blends: Lavender Fields, Cedar Forest, Citrus Grove, and Vanilla Bean. 50+ hour burn time each.", "short": "4 essential oil beeswax candles, 50hr burn", "tags": ["candles", "beeswax", "essential-oils", "gift"], "featured": False, "variants": []},
    {"name": "Hand-Thrown Ceramic Mug Set", "slug": "ceramic-mug-set", "vendor_idx": 4, "cat": "handmade", "price": 54.99, "compare": None, "stock": 35, "desc": "Set of 2 hand-thrown stoneware mugs with unique glaze patterns. Each mug holds 12oz and features a comfortable handle. Microwave and dishwasher safe.", "short": "Set of 2 hand-thrown stoneware mugs", "tags": ["ceramic", "mug", "handthrown", "stoneware"], "featured": False, "variants": []},
    {"name": "Watercolor Landscape Print", "slug": "watercolor-landscape-print", "vendor_idx": 4, "cat": "paintings", "price": 39.99, "compare": None, "stock": 100, "desc": "Giclée print of an original watercolor landscape on archival cotton paper. Signed by the artist. Available in multiple sizes.", "short": "Signed giclée print on archival paper", "tags": ["art", "watercolor", "print", "landscape"], "featured": False, "variants": [
        {"name": "8x10", "sku": "WLP-8X10", "price": 39.99, "stock": 40, "attrs": {"size": "8x10"}},
        {"name": "11x14", "sku": "WLP-11X14", "price": 59.99, "stock": 35, "attrs": {"size": "11x14"}},
        {"name": "16x20", "sku": "WLP-16X20", "price": 89.99, "stock": 25, "attrs": {"size": "16x20"}},
    ]},
    {"name": "Macramé Wall Hanging", "slug": "macrame-wall-hanging", "vendor_idx": 4, "cat": "handmade", "price": 69.99, "compare": 89.99, "stock": 18, "desc": "Handcrafted macramé wall hanging made from natural cotton cord. Features intricate knotwork patterns and wooden dowel hanger. Approximately 24x36 inches.", "short": "Natural cotton macramé, 24x36 inches", "tags": ["macrame", "wall-art", "cotton", "handmade"], "featured": False, "variants": []},
]

FIRST_NAMES = ["Alice", "Bob", "Carol", "David", "Emma", "Frank", "Grace", "Henry", "Iris", "Jack"]
LAST_NAMES = ["Johnson", "Smith", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]

REVIEW_TITLES = [
    "Absolutely love it!", "Great quality", "Exceeded expectations", "Good value",
    "Solid purchase", "Highly recommend", "Better than expected", "Worth every penny",
    "Nice product", "Very satisfied", "Perfect gift", "Would buy again",
]

REVIEW_COMMENTS = [
    "I've been using this for a few weeks now and I'm very impressed with the quality. Exactly what I was looking for.",
    "Great product! The quality is excellent and it arrived quickly. Would definitely recommend to friends.",
    "This exceeded my expectations. The attention to detail is remarkable. Five stars!",
    "Good value for the price. It does exactly what it's supposed to do. Happy with my purchase.",
    "I bought this as a gift and the recipient loved it. The packaging was beautiful too.",
    "Solid construction and beautiful design. You can tell this was made with care.",
    "After comparing many options, I'm glad I chose this one. Superior quality all around.",
    "Fast shipping and the product matches the description perfectly. Very happy customer!",
    "The craftsmanship is outstanding. You can really feel the difference in quality.",
    "This has quickly become one of my favorite purchases. Looks even better in person.",
]

STREET_ADDRESSES = [
    "123 Oak Street", "456 Maple Avenue", "789 Pine Boulevard",
    "321 Cedar Lane", "654 Birch Way", "987 Elm Court",
    "147 Willow Drive", "258 Ash Place", "369 Spruce Road",
]
CITIES = ["Portland", "Austin", "Denver", "Seattle", "Nashville", "Charlotte", "San Diego", "Minneapolis"]
STATES = ["OR", "TX", "CO", "WA", "TN", "NC", "CA", "MN"]
ZIPS = ["97201", "73301", "80202", "98101", "37201", "28202", "92101", "55401"]


async def seed():
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.mongodb_db]
    await init_beanie(
        database=db,
        document_models=[User, Vendor, Category, Product, Order, Review, Wishlist],
    )

    # Clear existing data
    for model in [Review, Order, Wishlist, Product, Vendor, Category, User]:
        await model.delete_all()
    print("Cleared existing data.")

    # ──── Categories ────
    cat_map: dict[str, Category] = {}
    for top in CATEGORIES:
        parent = Category(
            name=top["name"],
            slug=top["slug"],
            icon=top["icon"],
            image=f"https://picsum.photos/seed/{top['slug']}/400/300",
        )
        await parent.insert()
        cat_map[top["slug"]] = parent
        for child in top.get("children", []):
            c = Category(
                name=child["name"],
                slug=child["slug"],
                parent_id=parent.id,
                image=f"https://picsum.photos/seed/{child['slug']}/400/300",
            )
            await c.insert()
            cat_map[child["slug"]] = c
    print(f"Created {len(cat_map)} categories.")

    # ──── Users (buyers) ────
    password_hash = hash_password("password123")
    buyers = []
    for i in range(10):
        user = User(
            email=f"{FIRST_NAMES[i].lower()}.{LAST_NAMES[i].lower()}@example.com",
            hashed_password=password_hash,
            first_name=FIRST_NAMES[i],
            last_name=LAST_NAMES[i],
            role=UserRole.BUYER,
            address=Address(
                street=STREET_ADDRESSES[i % len(STREET_ADDRESSES)],
                city=CITIES[i % len(CITIES)],
                state=STATES[i % len(STATES)],
                zip_code=ZIPS[i % len(ZIPS)],
            ),
        )
        await user.insert()
        buyers.append(user)
    print(f"Created {len(buyers)} buyer accounts.")

    # ──── Vendor users + vendors ────
    vendor_users = []
    vendors = []
    vendor_names = ["Alex", "Morgan", "Taylor", "Jordan", "Casey"]
    vendor_lasts = ["Rivera", "Chen", "Nakamura", "Okafor", "Lindberg"]
    for i, vd in enumerate(VENDORS):
        user = User(
            email=f"{vendor_names[i].lower()}@{vd['slug']}.com",
            hashed_password=password_hash,
            first_name=vendor_names[i],
            last_name=vendor_lasts[i],
            role=UserRole.SELLER,
        )
        await user.insert()
        vendor_users.append(user)

        vendor = Vendor(
            user=user,
            store_name=vd["store_name"],
            slug=vd["slug"],
            description=vd["description"],
            logo=f"https://api.dicebear.com/7.x/initials/svg?seed={vd['store_name']}",
            banner=f"https://picsum.photos/seed/{vd['slug']}-banner/1200/400",
            status=VendorStatus.ACTIVE,
            rating=round(random.uniform(4.0, 5.0), 1),
        )
        await vendor.insert()
        vendors.append(vendor)
    print(f"Created {len(vendors)} vendors.")

    # ──── Products ────
    # Build a mapping from product to vendor for order creation
    product_vendor_map: dict[str, Vendor] = {}
    products = []
    for pd in PRODUCTS:
        cat = cat_map.get(pd["cat"])
        if not cat:
            # Try parent category
            for top in CATEGORIES:
                if pd["cat"] == top["slug"]:
                    cat = cat_map[top["slug"]]
                    break
            if not cat:
                cat = list(cat_map.values())[0]

        product = Product(
            name=pd["name"],
            slug=pd["slug"],
            description=pd["desc"],
            short_description=pd["short"],
            vendor=vendors[pd["vendor_idx"]],
            category_id=cat.id,
            images=[f"https://picsum.photos/seed/{pd['slug']}-{j}/600/600" for j in range(4)],
            price=pd["price"],
            compare_at_price=pd.get("compare"),
            variants=[
                ProductVariant(
                    name=v["name"], sku=v["sku"], price=v["price"],
                    stock=v["stock"], attributes=v["attrs"],
                )
                for v in pd.get("variants", [])
            ],
            stock=pd["stock"],
            sku=pd["slug"].upper()[:10],
            tags=pd["tags"],
            status=ProductStatus.PUBLISHED,
            is_featured=pd.get("featured", False),
            created_at=datetime.utcnow() - timedelta(days=random.randint(1, 90)),
        )
        await product.insert()
        products.append(product)
        product_vendor_map[str(product.id)] = vendors[pd["vendor_idx"]]
    print(f"Created {len(products)} products.")

    # ──── Orders ────
    statuses = [OrderStatus.DELIVERED, OrderStatus.DELIVERED, OrderStatus.DELIVERED,
                OrderStatus.SHIPPED, OrderStatus.SHIPPED, OrderStatus.PROCESSING,
                OrderStatus.PAID, OrderStatus.PENDING]
    orders = []
    for i in range(50):
        buyer = random.choice(buyers)
        num_items = random.randint(1, 4)
        order_products = random.sample(products, min(num_items, len(products)))

        items = []
        for p in order_products:
            qty = random.randint(1, 3)
            items.append(OrderItem(
                product_id=p.id,
                product_name=p.name,
                product_image=p.images[0] if p.images else "",
                variant_name=p.variants[0].name if p.variants else "",
                vendor_id=product_vendor_map[str(p.id)].id,
                quantity=qty,
                price=p.price,
                total=round(p.price * qty, 2),
            ))

        subtotal = sum(item.total for item in items)
        shipping = 9.99 if subtotal < 100 else 0
        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + shipping + tax, 2)
        status = random.choice(statuses)

        addr_idx = random.randint(0, len(CITIES) - 1)
        order = Order(
            user_id=buyer.id,
            order_number="MH-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8)),
            items=items,
            subtotal=subtotal,
            shipping_cost=shipping,
            tax=tax,
            total=total,
            status=status,
            shipping_address=ShippingAddress(
                first_name=buyer.first_name,
                last_name=buyer.last_name,
                street=STREET_ADDRESSES[addr_idx % len(STREET_ADDRESSES)],
                city=CITIES[addr_idx],
                state=STATES[addr_idx],
                zip_code=ZIPS[addr_idx],
            ),
            tracking_number=f"1Z999AA1{''.join(random.choices(string.digits, k=10))}" if status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED] else "",
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 60)),
        )
        await order.insert()
        orders.append(order)

        # Update vendor stats
        for item in items:
            for v in vendors:
                if v.id == item.vendor_id:
                    v.total_sales += item.quantity
                    v.total_revenue += item.total
    print(f"Created {len(orders)} orders.")

    # Save updated vendor stats
    for v in vendors:
        await v.save()

    # ──── Reviews ────
    delivered_orders = [o for o in orders if o.status == OrderStatus.DELIVERED]
    reviews_created = 0
    reviewed = set()
    for order in delivered_orders:
        for item in order.items:
            key = (order.user_id, item.product_id)
            if key in reviewed:
                continue
            if random.random() < 0.7:  # 70% leave reviews
                rating = random.choices([5, 4, 3, 5, 4], k=1)[0]  # Skewed positive
                buyer = next((b for b in buyers if b.id == order.user_id), None)
                if not buyer:
                    continue
                review = Review(
                    user_id=order.user_id,
                    user_name=f"{buyer.first_name} {buyer.last_name}",
                    product_id=item.product_id,
                    order_id=order.id,
                    rating=rating,
                    title=random.choice(REVIEW_TITLES),
                    comment=random.choice(REVIEW_COMMENTS),
                    created_at=order.created_at + timedelta(days=random.randint(2, 14)),
                )
                await review.insert()
                reviewed.add(key)
                reviews_created += 1
    print(f"Created {reviews_created} reviews.")

    # Update product ratings from reviews
    for product in products:
        reviews = await Review.find(Review.product_id == product.id).to_list()
        if reviews:
            product.review_count = len(reviews)
            product.rating = round(sum(r.rating for r in reviews) / len(reviews), 1)
            await product.save()
    print("Updated product ratings.")

    # ──── Wishlists ────
    for buyer in buyers:
        if random.random() < 0.6:
            wishlist_products = random.sample(products, random.randint(2, 6))
            wishlist = Wishlist(
                user_id=buyer.id,
                product_ids=[p.id for p in wishlist_products],
            )
            await wishlist.insert()
    print("Created wishlists.")

    print("\n✅ Seed complete!")
    print(f"\n📋 Demo Accounts (password: password123)")
    print(f"   Buyers:  {buyers[0].email}, {buyers[1].email}, ...")
    print(f"   Sellers: {vendor_users[0].email}, {vendor_users[1].email}, ...")
    print(f"\n📊 Data Summary:")
    print(f"   {len(cat_map)} categories, {len(products)} products, {len(vendors)} vendors")
    print(f"   {len(buyers)} buyers, {len(orders)} orders, {reviews_created} reviews")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
