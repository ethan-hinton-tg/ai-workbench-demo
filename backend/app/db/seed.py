"""Populate the sales database with realistic CPG demo data.

We are a CPG (Consumer Packaged Goods) manufacturer selling wholesale to
retail chains.  Data covers 5 years of order history with seasonality,
year-on-year revenue growth, and retailer-specific category preferences.

Run from the backend/ directory:
    uv run python -m app.db.seed
    uv run python -m app.db.seed --reset   # drop & re-seed
"""

import math
import random
import sys
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db.database import new_session, init_db, get_engine
from app.db.models import Base, Customer, Order, Product, Region

random.seed(42)

# ── Reference data ────────────────────────────────────────────────────────────

REGIONS = [
    ("North England", "GB"),
    ("South England", "GB"),
    ("Scotland & Wales", "GB"),
    ("Northeast US", "US"),
    ("Southeast US", "US"),
    ("Midwest US", "US"),
    ("West US", "US"),
    ("France", "FR"),
    ("Germany", "DE"),
    ("Australia", "AU"),
]

# (retailer name, region name, contact email)
RETAILERS = [
    # UK
    ("Tesco", "South England", "orders@procurement.tesco.com"),
    ("Sainsbury's", "South England", "orders@buying.sainsburys.co.uk"),
    ("Asda", "North England", "orders@trading.asda.com"),
    ("Morrisons", "North England", "orders@buying.morrisons.com"),
    ("Waitrose", "South England", "orders@suppliers.waitrose.com"),
    ("Co-op", "North England", "orders@trading.coop.co.uk"),
    ("Ocado", "South England", "orders@wholesale.ocado.com"),
    ("Marks & Spencer", "South England", "orders@foodtech.marksandspencer.com"),
    ("Iceland Foods", "North England", "orders@buying.iceland.co.uk"),
    ("Aldi UK", "North England", "orders@buying.aldi.co.uk"),
    ("Lidl UK", "South England", "orders@buying.lidl.co.uk"),
    ("Boots", "North England", "orders@trading.boots.com"),
    # US
    ("Walmart", "Midwest US", "orders@vendors.walmart.com"),
    ("Target", "Midwest US", "orders@partners.target.com"),
    ("Kroger", "Midwest US", "orders@suppliers.kroger.com"),
    ("Costco", "West US", "orders@buying.costco.com"),
    ("Whole Foods Market", "West US", "orders@suppliers.wholefoodsmarket.com"),
    ("Publix", "Southeast US", "orders@procurement.publix.com"),
    ("CVS Health", "Northeast US", "orders@vendors.cvshealth.com"),
    ("Walgreens", "Midwest US", "orders@suppliers.walgreens.com"),
    ("Trader Joe's", "West US", "orders@buying.traderjoes.com"),
    ("HEB", "Southeast US", "orders@purchasing.heb.com"),
    ("Albertsons", "West US", "orders@vendors.albertsons.com"),
    ("Meijer", "Midwest US", "orders@buying.meijer.com"),
    # France
    ("Carrefour", "France", "orders@achats.carrefour.fr"),
    ("E. Leclerc", "France", "orders@fournisseurs.leclerc.fr"),
    ("Intermarché", "France", "orders@achats.intermarche.fr"),
    ("Auchan", "France", "orders@acheteurs.auchan.fr"),
    # Germany
    ("REWE", "Germany", "orders@einkauf.rewe.de"),
    ("Edeka", "Germany", "orders@lieferanten.edeka.de"),
    ("Aldi Süd", "Germany", "orders@lieferanten.aldi-sued.de"),
    ("dm-drogerie markt", "Germany", "orders@einkauf.dm.de"),
    ("Penny", "Germany", "orders@einkauf.penny.de"),
    # Australia
    ("Woolworths AU", "Australia", "orders@suppliers.woolworths.com.au"),
    ("Coles", "Australia", "orders@buying.coles.com.au"),
    ("IGA", "Australia", "orders@trading.iga.com.au"),
    ("Chemist Warehouse", "Australia", "orders@buying.chemistwarehouse.com.au"),
    ("Aldi Australia", "Australia", "orders@buying.aldi.com.au"),
]

# (name, category, wholesale unit price £, peak months or None, description)
PRODUCTS = [
    # Snacks
    ("Ridge & Crisp Original 150g",        "Snacks",        0.48, [10,11,12,1,2],    "Classic salted potato crisps, cases of 48."),
    ("Ridge & Crisp BBQ 150g",             "Snacks",        0.48, [10,11,12,1,2],    "Smoky BBQ flavour crisps, cases of 48."),
    ("Ridge & Crisp Sweet Chilli 150g",    "Snacks",        0.50, [10,11,12,1,2],    "Sweet chilli crisps, cases of 48."),
    ("Golden Crunch Popcorn 80g",          "Snacks",        0.55, [10,11,12,1,6,7],  "Lightly salted popcorn, cases of 24."),
    ("Chewy Bites Granola Bar 40g",        "Snacks",        0.35, [1,2,3,9],         "Oat & honey granola bar, cases of 96."),
    ("Chewy Bites Choc Chip Bar 40g",      "Snacks",        0.38, [1,2,3,9,10,11],   "Chocolate chip granola bar, cases of 96."),
    # Confectionery
    ("Velvet Milk Chocolate 45g",          "Confectionery", 0.40, [10,11,12,2,3,4],  "Premium milk chocolate bar, cases of 60."),
    ("Velvet Dark 70% Chocolate 45g",      "Confectionery", 0.45, [10,11,12,2,3,4],  "70% cocoa dark chocolate bar, cases of 60."),
    ("Rainbow Fruit Gummies 150g",         "Confectionery", 0.60, [10,11,12,6,7,8],  "Mixed fruit gummy sweets, cases of 36."),
    # Beverages
    ("FizzUp Cola 330ml",                  "Beverages",     0.30, [5,6,7,8,9],       "Classic cola carbonated drink, cases of 24."),
    ("FizzUp Zero Cola 330ml",             "Beverages",     0.30, [5,6,7,8,9],       "Zero-sugar cola, cases of 24."),
    ("FizzUp Lemonade 330ml",              "Beverages",     0.28, [5,6,7,8,9],       "Sparkling lemonade, cases of 24."),
    ("Sunrise Orange Juice 1L",            "Beverages",     0.90, [1,2,3,4,12],      "Freshly squeezed orange juice, cases of 12."),
    ("PureFlow Still Water 500ml",         "Beverages",     0.18, [5,6,7,8],         "Natural spring water, cases of 24."),
    ("BoltEnergy Drink 250ml",             "Beverages",     0.65, [4,5,6,7,8,9,10],  "Caffeine & B-vitamin energy drink, cases of 24."),
    # Personal Care
    ("Silkwave Shampoo 400ml",             "Personal Care", 2.10, [1,3,9,10,11,12],  "Moisture-rich shampoo for all hair types."),
    ("Silkwave Conditioner 400ml",         "Personal Care", 2.20, [1,3,9,10,11,12],  "Deep conditioning treatment."),
    ("FreshGuard 48hr Deodorant 250ml",    "Personal Care", 1.85, [4,5,6,7,8],       "48-hour anti-perspirant deodorant spray."),
    ("GlowDerm Daily Moisturiser 200ml",   "Personal Care", 3.40, [10,11,12,1,2,3],  "SPF 15 daily moisturiser for normal to dry skin."),
    # Household
    ("CleanBurst Bio Washing Powder 2kg",  "Household",     3.20, [1,2,3,4,9,10],    "Biological washing powder, 40-wash capacity."),
    ("CleanBurst Liquid Capsules 30ct",    "Household",     4.10, [1,2,3,4,9,10],    "Concentrated liquid detergent capsules."),
    ("SprayShine Multi-Surface 750ml",     "Household",     1.40, [3,4,9,10],        "Anti-bacterial multi-surface cleaner."),
    # Baby & Child
    ("TenderCare Baby Wipes 72ct",         "Baby & Child",  1.20, None,              "Fragrance-free sensitive baby wipes."),
    ("TenderCare Nappies Size 3 48ct",     "Baby & Child",  5.60, None,              "Ultra-absorbent nappies for 6–10 kg babies."),
    ("TenderCare Nappies Size 4 40ct",     "Baby & Child",  5.80, None,              "Ultra-absorbent nappies for 9–14 kg babies."),
    # Pet Care
    ("PawFeast Chicken Dog Food 1kg",      "Pet Care",      2.40, None,              "Complete balanced dry food for adult dogs."),
    ("PawFeast Salmon Cat Food 400g",      "Pet Care",      1.60, None,              "Grain-free wet food for adult cats."),
]

ORDER_STATUSES = ["completed"] * 8 + ["shipped"] + ["cancelled"]

# Retailer types that skew toward certain categories
_PHARMACY = {"Boots", "CVS Health", "Walgreens", "Chemist Warehouse", "dm-drogerie markt"}
_DISCOUNT  = {"Aldi UK", "Lidl UK", "Aldi Süd", "Penny", "Aldi Australia"}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _seasonal_weight(month: int, peaks: list[int] | None) -> float:
    if not peaks:
        return 1.0
    return 1.9 if month in peaks else 0.65


def _growth_factor(order_date: datetime, base_date: datetime) -> float:
    """Compound ~8 % annual revenue growth."""
    years = (order_date - base_date).days / 365.25
    return math.pow(1.08, years)


# ── Main seeder ───────────────────────────────────────────────────────────────

def seed(reset: bool = False) -> None:
    init_db()
    db: Session = new_session()

    try:
        if db.query(Region).count() > 0:
            if not reset:
                print("Database already seeded — skipping.  Pass --reset to re-seed.")
                return
            # Truncate all tables in dependency order
            print("Resetting existing data…")
            for tbl in reversed(Base.metadata.sorted_tables):
                db.execute(tbl.delete())
            db.commit()

        # ── Regions ──────────────────────────────────────────────────────────
        region_map: dict[str, Region] = {}
        for name, country in REGIONS:
            r = Region(region_name=name, country=country)
            db.add(r)
            region_map[name] = r
        db.flush()

        # ── Products ─────────────────────────────────────────────────────────
        # product_objs stores (Product ORM obj, peak_months list | None)
        product_objs: list[tuple[Product, list[int] | None]] = []
        for name, category, price, peaks, desc in PRODUCTS:
            p = Product(
                product_name=name,
                category=category,
                unit_price=round(price, 2),
                description=desc,
            )
            db.add(p)
            product_objs.append((p, peaks))
        db.flush()

        # ── Retailers (customers) ─────────────────────────────────────────────
        base_date = datetime.now() - timedelta(days=5 * 365)
        customer_objs: list[Customer] = []
        for retailer_name, region_name, email in RETAILERS:
            c = Customer(
                customer_name=retailer_name,
                email=email,
                region_id=region_map[region_name].region_id,
                created_at=base_date - timedelta(days=random.randint(30, 730)),
            )
            db.add(c)
            customer_objs.append(c)
        db.flush()

        # Build per-retailer category weights (some chains buy more of certain cats)
        all_categories = list({p.category for p, _ in product_objs})
        retailer_cat_weights: dict[int, dict[str, float]] = {}
        for c in customer_objs:
            w: dict[str, float] = {cat: random.uniform(0.6, 1.8) for cat in all_categories}
            if c.customer_name in _PHARMACY:
                w["Personal Care"] = 4.0
                w["Baby & Child"]  = 3.0
                w["Snacks"]        = 0.3
                w["Beverages"]     = 0.4
            if c.customer_name in _DISCOUNT:
                w["Household"]  = 2.5
                w["Beverages"]  = 2.2
                w["Snacks"]     = 2.0
            retailer_cat_weights[c.customer_id] = w

        # ── Orders ─────────────────────────────────────────────────────────────
        # ~7 000 orders across 5 years; quantities are wholesale (units/case multiples)
        end_date  = datetime.now()
        n_orders  = 7_000
        days_span = (end_date - base_date).days

        for _ in range(n_orders):
            order_date = base_date + timedelta(days=random.randint(0, days_span))
            customer   = random.choice(customer_objs)
            cat_w      = retailer_cat_weights[customer.customer_id]

            # Weight products by retailer preference × seasonality
            weights = [
                cat_w.get(prod.category, 1.0) * _seasonal_weight(order_date.month, peaks)
                for prod, peaks in product_objs
            ]
            (product, _) = random.choices(product_objs, weights=weights, k=1)[0]

            # Quantity grows with the business; base 500–4 000 units, scaled by growth
            base_qty = random.randint(500, 4_000)
            qty = max(200, int(base_qty * _growth_factor(order_date, base_date)))

            db.add(Order(
                customer_id=customer.customer_id,
                product_id=product.product_id,
                quantity=qty,
                total_amount=round(product.unit_price * qty, 2),
                order_date=order_date,
                status=random.choice(ORDER_STATUSES),
            ))

        db.commit()
        print(
            f"✓ Seeded: {len(REGIONS)} regions, {len(RETAILERS)} retailers, "
            f"{len(PRODUCTS)} products, {n_orders:,} orders (5-year history)."
        )

    finally:
        db.close()


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
