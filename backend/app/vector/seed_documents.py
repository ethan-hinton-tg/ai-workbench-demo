"""Seed the vector store with ~50 Hartwell Consumer Brands documents.

Run from the backend/ directory:
    uv run python -m app.vector.seed_documents
    uv run python -m app.vector.seed_documents --reset   # wipe & re-seed
"""

import sys

from app.vector.store import get_collection

# ---------------------------------------------------------------------------
# Document corpus
# Each entry: (id, content, metadata)
# ---------------------------------------------------------------------------

DOCUMENTS: list[tuple[str, str, dict]] = [

    # ── Company Information ──────────────────────────────────────────────────

    ("company_overview", """
Hartwell Consumer Brands — Company Overview

Hartwell Consumer Brands is a leading British consumer packaged goods (CPG) manufacturer
headquartered in Leeds, United Kingdom. Founded in 1987, the company produces and distributes
a broad portfolio of everyday branded products spanning snacks, confectionery, beverages,
personal care, household cleaning, baby care, and pet care categories.

With manufacturing sites in Leeds, Birmingham, and Cork (Ireland), plus a logistics hub in
Rotterdam serving continental Europe, Hartwell sells wholesale to over 500 retail partners
across the United Kingdom, United States, France, Germany, and Australia. Annual group revenue
for FY2025 was £2.34 billion, representing 9% year-on-year growth. The company employs
approximately 8,400 people globally.

Hartwell's brand portfolio includes Ridge & Crisp (crisps/chips), Velvet (chocolate),
FizzUp (carbonated soft drinks), Chewy Bites (cereal bars), Silkwave (hair care), FreshGuard
(deodorant), GlowDerm (skincare), CleanBurst (laundry detergent), TenderCare (baby and infant
products), and PawFeast (pet nutrition). The company is listed on the London Stock Exchange
under the ticker HCB.L.
""", {"type": "company_info", "category": "overview", "year": 2025}),

    ("company_history", """
Hartwell Consumer Brands — Company History

Hartwell was founded in 1987 by Margaret and David Hartwell in a converted mill in Morley,
West Yorkshire, initially producing private-label crisps and snack foods for northern
supermarkets. The company's first branded product, Ridge & Crisp Original, launched in 1991
and quickly became a staple in UK convenience stores.

Key milestones:
- 1991: Ridge & Crisp Original launches nationwide in the UK.
- 1996: Acquisition of Velvet Confections, bringing the Velvet chocolate brand into the portfolio.
- 2001: Expansion into household cleaning with the launch of CleanBurst.
- 2004: First international sales into France and Germany via European distribution partners.
- 2008: IPO on the London Stock Exchange, raising £180m.
- 2012: US market entry through a distribution partnership with US Midwest distributors.
- 2015: Acquisition of TenderCare (baby products) and PawFeast (pet nutrition) brands.
- 2018: Launch of BoltEnergy drink and FizzUp Zero Cola, entering the functional beverages segment.
- 2020: Australian market entry via Woolworths AU and Coles distribution agreements.
- 2023: Opening of the Rotterdam logistics hub to streamline EU distribution post-Brexit.
- 2025: Revenue exceeds £2.3 billion for the first time; FY2025 EBITDA margin at 18.2%.
""", {"type": "company_info", "category": "history", "year": 2025}),

    ("company_mission_values", """
Hartwell Consumer Brands — Mission, Vision & Values

Mission: To improve everyday life for millions of households by delivering great-tasting,
high-quality and trusted branded products at accessible prices.

Vision: To be the most trusted CPG company in every market we serve, recognised for the
quality of our products, the integrity of our people, and our positive impact on the planet.

Core Values:
1. Quality First — We never compromise on the quality of ingredients, manufacturing standards,
   or product safety. Our manufacturing sites hold BRC Grade AA accreditation.
2. Consumer Obsession — Every decision starts with the consumer. We invest heavily in consumer
   research, panel testing, and sentiment analysis to ensure our products meet real needs.
3. Sustainable Growth — We pursue profitable growth that creates long-term value for
   shareholders, employees, communities and the environment.
4. Innovation — We invest 3.8% of revenue annually in R&D to stay ahead of consumer trends
   and launch products that resonate in a fast-changing marketplace.
5. Integrity — We operate with transparency and honesty in all relationships, with zero
   tolerance for bribery, corruption, or unfair labour practices across our supply chain.
""", {"type": "company_info", "category": "mission_values", "year": 2025}),

    ("executive_team", """
Hartwell Consumer Brands — Executive Leadership Team (2025)

Chief Executive Officer — James Hartwell
James is the son of co-founder David Hartwell and has led the company since 2014. Under his
leadership, revenue has grown from £920m to £2.34bn. He holds an MBA from London Business
School and sits on the CBI Consumer Goods Council.

Chief Financial Officer — Sarah Okonkwo
Sarah joined Hartwell in 2019 from Unilever, where she served as VP Finance EMEA. She oversees
financial planning, investor relations, and M&A strategy. She is a Fellow of the ICAEW.

Chief Operating Officer — Priya Sharma
Priya leads manufacturing, supply chain, and logistics across five production facilities.
She spearheaded the Rotterdam hub project and drives the company's lean manufacturing programme.

Chief Marketing Officer — Tom Beckett
Tom joined from Mars in 2021 and is responsible for all brand marketing, advertising, and
consumer insights. He oversees a marketing budget of approximately £180m per year.

Chief People Officer — Aoife Byrne
Aoife leads HR strategy, talent acquisition, learning & development, and culture. She is
championing Hartwell's Inclusion & Belonging agenda and graduate recruitment programme.

Chief Sustainability Officer — Dr. Elena Vasquez
Elena joined in 2022 to drive Hartwell's net-zero and circular packaging roadmap. She holds
a PhD in Environmental Science from UCL.
""", {"type": "company_info", "category": "leadership", "year": 2025}),

    ("corporate_strategy_2025_2028", """
Hartwell Consumer Brands — Corporate Strategy 2025–2028: "Grow, Sustain, Win"

Strategic Pillars:

1. Portfolio Growth
   - Achieve £3bn revenue by FY2028 through organic growth (targeting 8–10% CAGR) and
     selective bolt-on acquisitions, particularly in functional foods and better-for-you snacks.
   - Expand the BoltEnergy and Chewy Bites ranges with new SKUs targeting Gen Z consumers.
   - Enter two new markets by 2027 (Canada and the Netherlands are under evaluation).

2. Premiumisation
   - Grow premium-tier revenue to 30% of total (from 22% in 2024) by extending Velvet and
     GlowDerm upward, launching limited-edition seasonal variants, and investing in brand
     storytelling.

3. Sustainability Leadership
   - Achieve net-zero Scope 1 & 2 emissions by 2030 and Scope 3 by 2040.
   - Transition 100% of primary packaging to recyclable, reusable or compostable materials
     by end of 2026.
   - Source 80% of key agricultural inputs (cocoa, oats, palm oil) from certified
     sustainable sources by 2027.

4. Digital & Data Transformation
   - Deploy a unified ERP and AI-powered demand forecasting system across all markets by 2026.
   - Build direct-to-consumer e-commerce capability for the Velvet and GlowDerm brands.
   - Invest in advanced consumer analytics and personalisation capabilities.

5. Operational Excellence
   - Deliver £80m cumulative cost savings by 2027 through manufacturing automation and
     supply-chain optimisation.
   - Reduce product waste at manufacturing sites by 40% versus 2022 baseline.
""", {"type": "company_info", "category": "strategy", "year": 2025}),

    ("sustainability_report_2025", """
Hartwell Consumer Brands — Sustainability Report 2025 Summary

Hartwell's sustainability programme, "Better Every Day", focuses on four pillars: Climate,
Packaging, Sourcing, and People.

Climate:
- Scope 1 & 2 emissions reduced by 28% versus 2019 baseline (target: 50% by 2027).
- All UK manufacturing sites now powered by 100% renewable electricity via direct PPAs.
- Fleet electrification: 34% of UK delivery vehicles are now electric; target 75% by 2027.
- Carbon offsetting via verified woodland creation projects in Scotland and Wales.

Packaging:
- 71% of primary packaging is now recyclable or reusable (2024: 63%; target: 100% by 2026).
- Eliminated 1,200 tonnes of virgin plastic in 2025 by lightweighting crisp bags and
  switching to mono-material film on Chewy Bites wrappers.
- Piloting refillable formats for CleanBurst Liquid Capsules in 12 Waitrose stores.

Responsible Sourcing:
- 62% of cocoa sourced from Rainforest Alliance–certified farms (target: 100% by 2026).
- Palm oil: 100% RSPO-certified since 2021.
- Oats for Chewy Bites: 100% UK-grown under the Hartwell Growers Partnership scheme.

People & Communities:
- 48% of senior leadership roles held by women (2023: 41%).
- 3,200 employees completed wellbeing programmes in 2025.
- £4.2m donated to food bank partnerships across the UK, US, France, Germany and Australia.
- Zero serious safety incidents at Hartwell-operated sites in 2025.
""", {"type": "company_info", "category": "sustainability", "year": 2025}),

    ("brand_portfolio_overview", """
Hartwell Consumer Brands — Brand Portfolio Overview

Hartwell operates a house-of-brands model with ten primary consumer brands:

Snacks & Confectionery:
- Ridge & Crisp: UK's #3 crisp brand by value. Classic and flavoured potato crisps in
  standard 150g single-serve packs. Strong convenience and supermarket distribution.
- Golden Crunch: Premium popcorn brand. Lightly salted and sweet variants targeting
  better-for-you snacking trend.
- Chewy Bites: Cereal and granola bars. #1 selling granola bar in UK independent retailers.
  Positioned as a nutritious on-the-go snack for families and fitness-conscious consumers.
- Velvet: Premium British chocolate brand with milk and dark 70% variants. Strong gifting
  occasion positioning; seasonal packs at Valentine's Day, Easter and Christmas.
- Rainbow: Fruit gummy sweets. Popular in children's confectionery, sold in impulse and
  grocery channels.

Beverages:
- FizzUp: Carbonated soft drinks (Cola, Zero Cola, Lemonade). Value-positioned, competing
  against retailer own-label in discount and grocery channels.
- Sunrise: Orange juice, 1L ambient carton. Positioned as fresh-taste, affordable.
- PureFlow: Natural spring water. Summer seasonal peak.
- BoltEnergy: Functional energy drink with caffeine and B-vitamins. Fastest-growing brand
  in the portfolio; 34% revenue growth in FY2025.

Personal Care & Household:
- Silkwave: Shampoo and conditioner range.
- FreshGuard: 48-hour anti-perspirant deodorant spray.
- GlowDerm: SPF 15 daily moisturiser, premium positioning.
- CleanBurst: Bio washing powder and liquid capsules. #2 brand in UK value laundry segment.
- SprayShine: Anti-bacterial multi-surface cleaning spray.

Baby, Child & Pet:
- TenderCare: Baby wipes and nappies (sizes 3 & 4). Fragrance-free formulation, widely
  distributed in pharmacies and supermarkets.
- PawFeast: Dry dog food (chicken) and wet cat food (salmon). Grain-free wet food range
  launched 2023.
""", {"type": "company_info", "category": "brand_portfolio", "year": 2025}),

    ("innovation_pipeline_2025", """
Hartwell Consumer Brands — Innovation Pipeline 2025–2026

Hartwell invests approximately £89m per year in R&D (3.8% of revenue). The 2025–2026 pipeline
focuses on three platforms: better-for-you reformulation, functional nutrition, and sustainable
packaging formats.

Confirmed 2025 Launches:
- Ridge & Crisp Baked (30% less fat): Targeting health-conscious snackers. Launching in UK
  and US Q3 2025.
- Velvet Vegan Dark 72%: Plant-based chocolate bar using oat milk. Launching UK Q4 2025 in
  time for Christmas gifting.
- BoltEnergy Tropical Zero: Zero-sugar tropical-flavour energy drink. Launching in US and
  Australia Q2 2025.
- TenderCare Sensitive Nappies Size 5: Addressing unmet demand for larger size in sensitive
  range. Launching UK and Germany Q1 2025.

In Development for 2026:
- Chewy Bites Protein Bar (20g protein): Targeting gym and sports nutrition adjacency.
- GlowDerm Night Cream: Extending the GlowDerm skincare range into night-time care.
- PawFeast Grain-Free Dry Dog Food: Completing the PawFeast grain-free range.
- FizzUp Sparkling Water Flavoured: Entering premium sparkling water with fruit flavours
  targeting the Liquid Death / Bubly competitive set.
- CleanBurst Eco Refill Sachet: Concentrated detergent sachet for home dilution, supporting
  packaging sustainability targets.

Innovation Success Metrics (FY2025):
- New products launched in last 3 years = 18% of total revenue (target: 20% by FY2026).
- Average time-to-shelf: 14 months from concept approval to retail distribution.
- Consumer panel approval rate for products reaching test stage: 74%.
""", {"type": "company_info", "category": "innovation", "year": 2025}),

    # ── Product Information ──────────────────────────────────────────────────

    ("product_ridge_crisp", """
Product Profile — Ridge & Crisp

Brand: Ridge & Crisp
Category: Snacks
Parent Company: Hartwell Consumer Brands
Launch Year: 1991 (Original), flavour variants from 1994

SKUs:
- Ridge & Crisp Original 150g (wholesale £0.48/unit, cases of 48)
- Ridge & Crisp BBQ 150g (wholesale £0.48/unit, cases of 48)
- Ridge & Crisp Sweet Chilli 150g (wholesale £0.50/unit, cases of 48)

Distribution: Sold in all major UK supermarkets (Tesco, Sainsbury's, Asda, Morrisons, Waitrose,
Co-op, Aldi, Lidl), convenience stores, and petrol forecourts. US distribution via Walmart,
Target, Kroger and Costco; Australian distribution via Woolworths AU, Coles and IGA.

Market Position: UK's #3 crisp brand by retail value (2025 Nielsen). Market share 7.2% in the
UK bagged snacks segment.

Consumer Profile: Broad demographic appeal, indexed highest with 25–44-year-olds and families.
Key consumption occasions: lunchbox, sharing at home, pub/bar snacking.

Seasonal Pattern: Strong peaks in October–February (autumn/winter party season). Summer volume
lower; mitigated by in-store promotional activity.

Net Revenue FY2025: £187m (up 6% vs FY2024). Gross margin: 42%.
Key Retailers by volume: Tesco (UK, 22%), Walmart (US, 14%), Asda (UK, 11%).
""", {"type": "product_info", "brand": "Ridge & Crisp", "category": "Snacks", "year": 2025}),

    ("product_velvet_chocolate", """
Product Profile — Velvet Chocolate

Brand: Velvet
Category: Confectionery
Parent Company: Hartwell Consumer Brands (acquired 1996)
Launch Year: Original brand 1978; acquired by Hartwell 1996

SKUs:
- Velvet Milk Chocolate 45g (wholesale £0.40/unit, cases of 60)
- Velvet Dark 70% Chocolate 45g (wholesale £0.45/unit, cases of 60)
- Seasonal gift variants (Valentine's, Easter, Christmas)

Distribution: All major UK supermarkets and convenience; selected US retailers (Whole Foods
Market, Trader Joe's, Costco); France (Carrefour, E. Leclerc); Germany (REWE, Edeka);
Australia (Woolworths AU, Coles, specialty food retailers).

Market Position: Premium affordable chocolate. Positioned above mass-market countlines
but below true luxury brands (Hotel Chocolat, Lindt). UK market share: 4.1% of chocolate
tablet segment.

Consumer Profile: Skewed female, 28–55. Strong gifting occasion purchase. Brand tracked
as "trustworthy", "quality" and "British" in consumer brand health tracker.

Seasonal Pattern: Very strong peaks October–April (Halloween, Christmas, Valentine's Day,
Easter). Seasonal variants contribute 23% of annual revenue.

Net Revenue FY2025: £134m (up 8% vs FY2024). Gross margin: 48%.
Key Retailers: Tesco (UK), Carrefour (France), Whole Foods Market (US).
""", {"type": "product_info", "brand": "Velvet", "category": "Confectionery", "year": 2025}),

    ("product_fizzup_beverages", """
Product Profile — FizzUp Beverages

Brand: FizzUp
Category: Beverages (Carbonated Soft Drinks)
Parent Company: Hartwell Consumer Brands
Launch Year: 2003

SKUs:
- FizzUp Cola 330ml (wholesale £0.30/unit, cases of 24)
- FizzUp Zero Cola 330ml (wholesale £0.30/unit, cases of 24)
- FizzUp Lemonade 330ml (wholesale £0.28/unit, cases of 24)

Distribution: Broad UK grocery (all major multiples and discounters), value-format US retailers
(Walmart, Kroger, Meijer, HEB), German discounters (Aldi Süd, Penny), Australian discounters
(Aldi Australia).

Market Position: Value-positioned CSD brand competing with retailer own-label and smaller
branded players. Not positioned against Coca-Cola or Pepsi but occupies the price-conscious
segment below them. Particularly strong in discount grocery channel.

Consumer Profile: Price-sensitive households, value shoppers. Indexed high in Midlands UK,
Midwest US, and outer-suburban Australian markets.

Seasonal Pattern: Strong summer peaks May–September across all markets.

Net Revenue FY2025: £98m (up 4% vs FY2024). Gross margin: 35%.
FizzUp Zero now accounts for 31% of FizzUp revenue, reflecting consumer shift to
low/no-sugar options.
""", {"type": "product_info", "brand": "FizzUp", "category": "Beverages", "year": 2025}),

    ("product_boltenergy", """
Product Profile — BoltEnergy Drink

Brand: BoltEnergy
Category: Beverages (Energy Drinks)
Parent Company: Hartwell Consumer Brands
Launch Year: 2018

SKUs:
- BoltEnergy Drink 250ml (wholesale £0.65/unit, cases of 24)
- BoltEnergy Tropical Zero 250ml (launched Q2 2025, wholesale £0.65/unit, cases of 24)

Distribution: UK (all major supermarkets, convenience, petrol forecourts), US (Target,
Whole Foods Market, Trader Joe's, CVS Health, Walgreens), Australia (Woolworths AU, Coles,
Chemist Warehouse).

Market Position: Mid-tier energy drink. Priced below Red Bull and Monster but above
own-label energy. Positioned on "smart energy" messaging (caffeine + B-vitamins) rather
than extreme sports.

Consumer Profile: Primary target Gen Z and Millennials (18–35), with increasing uptake in
25–40 workplace consumption occasion. 58% male purchase profile.

Net Revenue FY2025: £72m (up 34% vs FY2024). Fastest-growing brand in the Hartwell
portfolio. Strong growth driven by TikTok organic content and influencer partnerships.
Gross margin: 46%.
""", {"type": "product_info", "brand": "BoltEnergy", "category": "Beverages", "year": 2025}),

    ("product_chewy_bites", """
Product Profile — Chewy Bites

Brand: Chewy Bites
Category: Snacks (Cereal & Granola Bars)
Parent Company: Hartwell Consumer Brands
Launch Year: 2005

SKUs:
- Chewy Bites Granola Bar 40g (wholesale £0.35/unit, cases of 96)
- Chewy Bites Choc Chip Bar 40g (wholesale £0.38/unit, cases of 96)

Distribution: Comprehensive UK grocery, convenience and forecourt. US distribution
(Whole Foods Market, Trader Joe's, Target, Kroger). German health & organic specialty.
Australian grocery (Woolworths AU, Coles, IGA).

Market Position: #1 granola bar in UK independent retail (Nielsen 2025). Positioned as
an honest, wholesome snack made with British oats. Competes with Nature Valley,
Nakd and own-label.

Consumer Profile: Families with children (lunchbox), health-conscious adults, fitness
enthusiasts, office workers (desk snacking). January–March peaks as consumers pursue
healthier habits. Summer dip.

Net Revenue FY2025: £61m (up 7% vs FY2024). Gross margin: 44%.
The Choc Chip variant overtook Granola in unit volume in 2024 for the first time.
""", {"type": "product_info", "brand": "Chewy Bites", "category": "Snacks", "year": 2025}),

    ("product_cleanBurst", """
Product Profile — CleanBurst

Brand: CleanBurst
Category: Household (Laundry Detergent)
Parent Company: Hartwell Consumer Brands
Launch Year: 2001

SKUs:
- CleanBurst Bio Washing Powder 2kg (wholesale £3.20/unit, cases of 6)
- CleanBurst Liquid Capsules 30ct (wholesale £4.10/unit, cases of 6)

Distribution: UK supermarkets (all major multiples) and online grocery. Germany (REWE,
Edeka, dm-drogerie markt, Penny). France (Carrefour, Intermarché). Australian grocery
(Woolworths AU, Coles).

Market Position: UK's #2 value laundry brand by unit share (Kantar 2025). Positioned
as effective and affordable. Major competition from Persil, Ariel, Surf and own-label.

Consumer Profile: Value-oriented households. Strong in Northern England, Midlands, suburban
Germany, and outer-suburban Australia. Indexed highest among 30–55-year-olds with children.

Seasonal Pattern: Peaks September–October (back to school) and January–April (spring cleaning).

Net Revenue FY2025: £88m (up 3% vs FY2024). Gross margin: 38%.
Liquid Capsules now account for 54% of CleanBurst revenue, surpassing powder for the
first time in FY2025, reflecting market shift to convenience formats.
""", {"type": "product_info", "brand": "CleanBurst", "category": "Household", "year": 2025}),

    ("product_tendercare", """
Product Profile — TenderCare

Brand: TenderCare
Category: Baby & Child
Parent Company: Hartwell Consumer Brands (acquired 2015)
Launch Year: Original brand 2009; acquired 2015

SKUs:
- TenderCare Baby Wipes 72ct (wholesale £1.20/unit, cases of 12)
- TenderCare Nappies Size 3 48ct (wholesale £5.60/unit, cases of 4)
- TenderCare Nappies Size 4 40ct (wholesale £5.80/unit, cases of 4)

Distribution: UK pharmacies (Boots, LloydsPharmacy), supermarkets, online. US (CVS Health,
Walgreens, Target). German pharmacy and drugstore (dm-drogerie markt). Australian
(Chemist Warehouse, Woolworths AU, Coles).

Market Position: Fragrance-free, sensitive-skin positioning differentiates TenderCare in
a crowded market. Competes primarily with Pampers, Huggies and own-label. Positioned as
the "gentle" choice for sensitive skin at mid-tier price.

Consumer Profile: New parents and families with infants 0–3 years. High repeat-purchase
rate (3.8x annual loyalty score). Consistent year-round demand.

Net Revenue FY2025: £143m (up 11% vs FY2024). Gross margin: 41%.
Strong growth driven by distribution expansion in US pharmacies and German dm stores.
Baby Wipes are a loss-leader category but drive brand trial and loyalty for the higher-
margin Nappies range.
""", {"type": "product_info", "brand": "TenderCare", "category": "Baby & Child", "year": 2025}),

    ("product_glowderm", """
Product Profile — GlowDerm

Brand: GlowDerm
Category: Personal Care (Skincare)
Parent Company: Hartwell Consumer Brands
Launch Year: 2011

SKUs:
- GlowDerm Daily Moisturiser 200ml (wholesale £3.40/unit, cases of 6)

Distribution: UK pharmacies (Boots), premium supermarkets (Waitrose, M&S), online DTC.
France (pharmacy chains, Auchan). Germany (dm-drogerie markt). Australian pharmacy
(Chemist Warehouse).

Market Position: Accessible premium. SPF 15 inclusion and dermatologist-tested credentials
position GlowDerm above mass-market (Nivea, Simple) but below prestige (Clarins, L'Oréal
Elvive). Gaining share in the growing "everyday SPF" trend.

Consumer Profile: Women 28–55, skin-health conscious. Indexed highly in South England,
South East US, France, and Australia. Growing male consumer segment (currently 18% of buyers).

Seasonal Pattern: Peaks October–March in UK/Europe (winter skincare); November–February
in Australia (post-summer skin recovery).

Net Revenue FY2025: £47m (up 19% vs FY2024). Fastest-growing personal care brand.
Gross margin: 58%. Night cream extension in development for 2026 launch.
""", {"type": "product_info", "brand": "GlowDerm", "category": "Personal Care", "year": 2025}),

    ("product_pawfeast", """
Product Profile — PawFeast

Brand: PawFeast
Category: Pet Care
Parent Company: Hartwell Consumer Brands (acquired 2015)
Launch Year: Original brand 2012; acquired 2015

SKUs:
- PawFeast Chicken Dog Food 1kg dry (wholesale £2.40/unit, cases of 6)
- PawFeast Salmon Cat Food 400g wet (wholesale £1.60/unit, cases of 12)

Distribution: UK pet specialists and supermarkets (Tesco, Sainsbury's, Pets at Home).
US (Kroger, Albertsons, Walmart Pet). Australian grocery (Woolworths AU, Coles, PetStock).

Market Position: Complete balanced nutrition at accessible price. Competes with Purina,
Whiskas, Pedigree and own-label. Grain-free wet food range (launched 2023) is growing
faster than the core range, targeting premium pet care trend.

Consumer Profile: Pet owners across all ages. UK and Australia indexed highest. Grain-free
range skews to higher-income households treating pets as family members.

Net Revenue FY2025: £56m (up 13% vs FY2024). Gross margin: 39%.
Grain-free wet food SKUs now 28% of PawFeast revenue despite being 2 years old.
""", {"type": "product_info", "brand": "PawFeast", "category": "Pet Care", "year": 2025}),

    # ── Sales Reports ────────────────────────────────────────────────────────

    ("sales_annual_fy2025", """
Hartwell Consumer Brands — Annual Sales Report FY2025

Group Revenue: £2,340m (+9% vs FY2024: £2,147m)
Gross Profit: £1,028m (gross margin 43.9%, up from 43.2% in FY2024)
EBITDA: £426m (EBITDA margin 18.2%, up from 17.6%)
Operating Profit: £312m
Net Profit After Tax: £231m

Revenue by Geography:
- United Kingdom: £1,102m (47% of total, +7% YoY)
- United States: £621m (27% of total, +14% YoY)
- Germany: £187m (8% of total, +6% YoY)
- France: £164m (7% of total, +5% YoY)
- Australia: £161m (7% of total, +18% YoY)
- Other / Export: £105m (4% of total)

Revenue by Category:
- Snacks & Confectionery: £612m (26%)
- Beverages: £438m (19%)
- Personal Care: £391m (17%)
- Household: £328m (14%)
- Baby & Child: £281m (12%)
- Pet Care: £196m (8%)
- Other: £94m (4%)

Top 5 Brands by Revenue:
1. Ridge & Crisp: £187m
2. TenderCare: £143m
3. Velvet: £134m
4. CleanBurst: £88m
5. Chewy Bites: £61m

Notable FY2025 Performance:
- BoltEnergy: +34% YoY — driven by Gen Z demand and viral social media presence.
- GlowDerm: +19% YoY — benefiting from everyday SPF trend and pharmacy expansion.
- TenderCare: +11% YoY — driven by US pharmacy channel and German dm rollout.
- FizzUp: +4% YoY — low growth in a challenging value CSD market.
""", {"type": "sales_report", "scope": "global", "period": "FY2025", "year": 2025}),

    ("sales_q4_2025", """
Hartwell Consumer Brands — Q4 FY2025 Quarterly Sales Review (Oct–Dec 2025)

Q4 Group Revenue: £682m (+10% vs Q4 FY2024: £620m)

Seasonal highlights drove strong Q4 performance:
- Velvet Chocolate Q4 revenue: £42m (31% of full-year revenue), boosted by Christmas
  gifting packs and limited-edition sharing boxes.
- Ridge & Crisp Q4 revenue: £55m (29% of full-year), driven by party season promotions
  and multi-pack deals at Tesco, Asda and Walmart.
- BoltEnergy Q4 revenue: £16m (+41% vs Q4 FY2024), with new Tropical Zero variant
  contributing £4m in its first full quarter.
- TenderCare Q4 revenue: £36m — steady; no seasonal bias.

Geographic highlights:
- UK Q4: £204m (+9%). Strong grocery promotional activity from all major multiples.
- US Q4: £189m (+14%). Thanksgiving and holiday season drove record snacks and
  confectionery sales. Velvet giftsets performed particularly well at Whole Foods Market.
- Germany Q4: £54m (+7%). Christmas confectionery and household cleaning both grew.
- France Q4: £46m (+5%). Velvet performed well for Christmas gifting.
- Australia Q4: £48m (+19%). Spring/summer seasonal uplift in beverages (PureFlow,
  FizzUp, BoltEnergy) drove outperformance.

Q4 Gross Margin: 44.8% (up 90bps vs Q4 FY2024), supported by lower input cost inflation
and favourable FX on USD-invoiced US sales.
""", {"type": "sales_report", "scope": "global", "period": "Q4_FY2025", "year": 2025}),

    ("sales_uk_2025", """
Hartwell Consumer Brands — UK Market Performance Report FY2025

UK Revenue: £1,102m (+7% vs FY2024: £1,030m)
UK Gross Profit: £468m (gross margin 42.5%)

Channel Split:
- Multiple Grocery (Tesco, Sainsbury's, Asda, Morrisons, Waitrose, Co-op): 61%
- Discounters (Aldi UK, Lidl UK): 14%
- Pharmacy & Health (Boots): 8%
- Convenience & Forecourt: 9%
- Online (Ocado, direct): 8%

Top UK Retailers by Revenue:
1. Tesco: £198m (18% of UK revenue)
2. Asda: £132m (12%)
3. Sainsbury's: £121m (11%)
4. Morrisons: £99m (9%)
5. Tesco Express / One Stop (convenience): £88m (8%)

Top UK Categories:
- Snacks & Confectionery: £312m
- Household: £187m
- Baby & Child: £154m

UK Brand Highlights:
- Ridge & Crisp: Market leader in North England convenience. York distribution centre key
  to service levels.
- CleanBurst: #2 value laundry by unit share across Asda, Morrisons and Aldi.
- Velvet: +9% in premium supermarkets (Waitrose, M&S Food) driven by gifting range.
- BoltEnergy: Fastest-growing SKU in UK convenience channel in FY2025.

Market Challenges:
- Own-label competition intensifying in beverages and household categories, particularly
  at Aldi and Lidl, where own-label holds >60% category share.
- Input cost inflation in sugar and packaging continued to squeeze margins in confectionery
  and snacks in H1 FY2025; abated in H2.
""", {"type": "sales_report", "scope": "UK", "period": "FY2025", "year": 2025}),

    ("sales_us_2025", """
Hartwell Consumer Brands — US Market Performance Report FY2025

US Revenue: £621m (+14% vs FY2024: £545m)
US Revenue (USD): $784m (avg exchange rate £1 = $1.26 in FY2025)

Channel Split:
- Mass/Supercenter (Walmart, Target, Meijer): 38%
- Grocery (Kroger, Publix, HEB, Albertsons): 27%
- Wholesale Club (Costco): 11%
- Natural/Specialty (Whole Foods Market, Trader Joe's): 10%
- Drug/Pharmacy (CVS Health, Walgreens): 14%

Top US Retailers by Revenue:
1. Walmart: £124m (20% of US revenue)
2. Target: £93m (15%)
3. Costco: £68m (11%)
4. Kroger: £62m (10%)
5. CVS Health: £56m (9%)

US Brand Highlights:
- TenderCare: Fastest-growing brand in US — pharmacy channel expansion into CVS and
  Walgreens added 3,200 additional stores in FY2025.
- BoltEnergy: $97m USD revenue; growing through Target, Whole Foods and university
  campus vending partnerships.
- Ridge & Crisp Baked: Launched Q3 2025 and secured immediate listing at Walmart,
  Target and Kroger.
- Velvet: Whole Foods Market and Trader Joe's holiday season performance strong.

Challenges:
- FX headwind versus prior year; USD strengthened vs GBP in H2, reducing reported
  sterling revenue growth by approximately 2pp.
- US logistics cost inflation (trucking rates) impacted US gross margins by ~1.5pp.
  Distribution network renegotiation underway for FY2026.
""", {"type": "sales_report", "scope": "US", "period": "FY2025", "year": 2025}),

    ("sales_europe_2025", """
Hartwell Consumer Brands — European Market Performance Report FY2025

Combined EU Revenue (France + Germany): £351m (+5.5% vs FY2024: £333m)

Germany Revenue: £187m (+6% YoY)
- Top retailers: REWE (£42m), Edeka (£38m), dm-drogerie markt (£29m), Aldi Süd (£22m).
- Best performers: TenderCare (dm-drogerie markt expansion), CleanBurst, GlowDerm.
- Germany is Hartwell's #1 European market and accounts for 53% of EU revenue.
- Challenge: German consumers highly price-sensitive; discounter share growing.
  Hartwell must maintain price-packs architecture to compete with Aldi Süd own-label.

France Revenue: £164m (+5% YoY)
- Top retailers: Carrefour (£45m), E. Leclerc (£36m), Intermarché (£28m), Auchan (£21m).
- Best performers: Velvet (Christmas and Valentine gifting), GlowDerm (pharmacy growth).
- Challenge: French regulatory environment for product labelling requires local adaptation.
  Nutri-Score labelling now mandatory; CleanBurst reformulation required to achieve
  grade B (currently grade C).

European Strategy:
- Rotterdam logistics hub (opened 2023) reduced EU in-market delivery times by 2 days
  and cut distribution cost by £8m annualised.
- Targeting entry into Netherlands and Belgium by FY2027.
- German market share in laundry detergent (CleanBurst) grew to 3.1% (2024: 2.7%).
""", {"type": "sales_report", "scope": "Europe", "period": "FY2025", "year": 2025}),

    ("sales_australia_2025", """
Hartwell Consumer Brands — Australia Market Performance Report FY2025

Australia Revenue: £161m (+18% vs FY2024: £136m)
Australia Revenue (AUD): A$327m

Channel Split:
- Grocery (Woolworths AU, Coles): 62%
- Pharmacy (Chemist Warehouse): 18%
- Convenience & Independent (IGA): 12%
- Pet Specialty (PetStock): 8%

Top Australian Retailers by Revenue:
1. Woolworths AU: £65m (40% of AU revenue)
2. Coles: £53m (33%)
3. Chemist Warehouse: £29m (18%)
4. IGA: £10m (6%)

Australia Brand Highlights:
- BoltEnergy: +52% growth in FY2025. Key driver of overall AU outperformance. Strong
  through Chemist Warehouse and petrol station convenience.
- TenderCare: Chemist Warehouse expansion added £8m incremental revenue. Baby care
  category well-developed in Australian pharmacy.
- PawFeast: +28% growth; Australia has one of the highest pet ownership rates globally;
  grain-free range resonating strongly with Australian premium pet owners.
- Ridge & Crisp: Growing presence in IGA independent convenience.

Australia is now Hartwell's fastest-growing market for the second consecutive year.
Summer beverage peaks (Nov–Feb) align with AU Q2 and create a useful counter-seasonal
revenue offset to the Northern Hemisphere winter.
""", {"type": "sales_report", "scope": "Australia", "period": "FY2025", "year": 2025}),

    # ── Consumer Sentiment Surveys ───────────────────────────────────────────

    ("sentiment_uk_north_snacks_q4_2025", """
Consumer Sentiment Survey — UK North England, Snacks Category, Q4 2025

Survey Date: November 2025 | Sample Size: 1,842 consumers | Region: North England (Leeds,
Manchester, Sheffield, Newcastle, Liverpool)

Ridge & Crisp Brand Perception:
- Overall satisfaction score: 7.8/10 (Q3 2025: 7.6)
- "Good value for money": 82% agree
- "Would recommend to a friend": 74% agree
- "My go-to crisp brand": 41% agree

Key Consumer Verbatims:
- "Always buy a couple of bags for the football. Reliable, consistent, decent crunch."
- "The BBQ flavour is my favourite but the bag size feels smaller than it used to be."
- "Sweet Chilli is great — ideal for something a bit different at a dinner party."
- "Cheap enough that I don't feel guilty grabbing one at the petrol station."

Purchase Drivers for Snacks in North England:
1. Price/value (cited by 68% as primary driver)
2. Familiar brand I trust (54%)
3. Specific flavour preference (47%)
4. On promotion / deal (43%)
5. Saw it in-store (impulse) (38%)

Category Trend Insights:
- 44% of North England consumers say they are buying more snacks at home and fewer out-
  of-home compared to 12 months ago, driven by ongoing cost-of-living pressure.
- "Sharing bags" growing in popularity at home occasions (up 9pp vs Q4 2024).
- Health and lower-fat alternatives gaining interest: 29% say they would trial a "baked"
  or lower-fat variant of their favourite crisp brand.

Competitive Landscape:
- Walkers remains #1 by preference (38% first-choice), Pringles #2 (21%), Ridge & Crisp #3 (14%).
- Own-label gaining: 17% now name own-label as first-choice crisp (up 4pp vs Q4 2024).
""", {"type": "sentiment_survey", "region": "UK North England", "category": "Snacks", "period": "Q4 2025", "year": 2025}),

    ("sentiment_uk_south_beverages_q3_2025", """
Consumer Sentiment Survey — UK South England, Beverages Category, Q3 2025

Survey Date: August 2025 | Sample Size: 2,104 consumers | Region: South England (London,
Bristol, Oxford, Brighton, Reading, Southampton)

FizzUp Brand Perception:
- Overall satisfaction: 6.9/10
- "Good value": 87% agree
- "Prefer it to own-label cola": 52% agree
- "My go-to cola": 28% agree

BoltEnergy Brand Perception:
- Overall satisfaction: 8.1/10
- "Gives me the energy boost I need": 76% agree
- "Better value than Red Bull": 71% agree
- "I'd recommend it": 68% agree

Key Consumer Verbatims — FizzUp:
- "Does the job for a BBQ, not spending money on Coke when FizzUp tastes similar."
- "FizzUp Zero is my daily lunchtime drink — cheap, zero sugar, what more do you want."
- "Bit too sweet compared to the real brands but fine for a mixer."

Key Consumer Verbatims — BoltEnergy:
- "I switched from Monster to Bolt about 6 months ago — similar effect, cheaper, better taste."
- "The Tropical Zero is honestly delicious. I buy a 12-pack at a time."
- "Saw it all over TikTok and was skeptical but actually tried it and it's great."

Category Trend Insights:
- 56% of South England consumers have reduced consumption of sugary drinks vs 2 years ago.
- "Zero" / no-sugar variants now preferred by 48% in the 18–34 age group.
- Energy drink category growing rapidly; 34% of 18–35-year-olds drink energy drinks
  at least weekly (up 11pp vs 2023).
- Sparkling water with natural flavours identified as an emerging preference in
  health-conscious South England consumers.
""", {"type": "sentiment_survey", "region": "UK South England", "category": "Beverages", "period": "Q3 2025", "year": 2025}),

    ("sentiment_uk_scotland_wales_personal_care_2025", """
Consumer Sentiment Survey — UK Scotland & Wales, Personal Care Category, 2025

Survey Date: May 2025 | Sample Size: 1,214 consumers | Region: Scotland & Wales
(Glasgow, Edinburgh, Cardiff, Swansea, Aberdeen, Dundee)

Silkwave Brand Perception:
- Overall satisfaction: 7.2/10
- "Good value for a quality shampoo": 71% agree
- "I notice a real improvement in my hair": 58% agree
- "I'd buy it again": 78% agree

GlowDerm Brand Perception:
- Overall satisfaction: 8.4/10
- "Leaves my skin feeling moisturised all day": 83% agree
- "Worth paying a bit more for SPF protection": 76% agree
- "My daily skincare essential": 64% agree

Key Consumer Verbatims — Silkwave:
- "Decent shampoo for the price. I've used it for years, no complaints."
- "The conditioner is a bit thin but leaves hair soft."
- "Bought it for the first time on promotion at Boots and stayed with it."

Key Consumer Verbatims — GlowDerm:
- "I wear it every single day under my makeup. Skin has genuinely improved."
- "Hard to find a good SPF moisturiser that's affordable — GlowDerm nails it."
- "Wish there was a night cream. I'd buy it in a heartbeat."
- "My mum got me onto it. Now we both use it."

Category Trend Insights:
- SPF daily moisturiser usage in Scotland & Wales up 22pp since 2022 due to increased
  awareness of UV damage at lower latitudes than perceived.
- 41% of Scottish consumers say "clean/natural ingredients" are now an important factor
  in personal care purchase decisions.
- Refillable or concentrated personal care formats gaining interest (31% say they would
  pay more for a refill option).
""", {"type": "sentiment_survey", "region": "UK Scotland & Wales", "category": "Personal Care", "period": "2025", "year": 2025}),

    ("sentiment_northeast_us_confectionery_q4_2025", """
Consumer Sentiment Survey — Northeast US, Confectionery Category, Q4 2025

Survey Date: December 2025 | Sample Size: 1,876 consumers | Region: Northeast US
(New York, Boston, Philadelphia, Washington DC, Baltimore, Hartford)

Velvet Chocolate Brand Perception:
- Overall satisfaction: 8.3/10
- "Premium quality chocolate at a fair price": 79% agree
- "I buy it as a gift": 61% agree
- "Prefer it to Hershey's": 48% agree
- "I would pay more for it": 34% agree

Key Consumer Verbatims:
- "Discovered it at Whole Foods last year and I'm hooked. The dark 70% is exceptional."
- "I gave it as a hostess gift at Thanksgiving — everyone asked where I got it."
- "Tastes like proper British chocolate. Smoother and less sweet than American brands."
- "Would love to see bigger gift box options for Christmas."
- "Bought it at Trader Joe's on a whim — now I buy it every week."

Category Trend Insights:
- Holiday gifting (Thanksgiving and Christmas combined) drove 62% of Q4 confectionery
  purchases in the Northeast US.
- "Imported" or "European" chocolate perceived as higher quality by 71% of Northeast
  US consumers — a strong brand equity opportunity for Velvet.
- Dark chocolate growing faster than milk chocolate in Northeast US: dark is now 39%
  of premium chocolate segment.
- 44% of consumers say sustainability credentials (e.g., Rainforest Alliance) influence
  their premium chocolate purchase — Hartwell should communicate Velvet's sourcing story.

Competitive Context:
- Lindt (#1, 29% preference), Cadbury UK import (#2, 17%), Velvet (#3, 14% and rising
  from 9% in Q4 2024).
""", {"type": "sentiment_survey", "region": "Northeast US", "category": "Confectionery", "period": "Q4 2025", "year": 2025}),

    ("sentiment_southeast_us_beverages_summer_2025", """
Consumer Sentiment Survey — Southeast US, Beverages Category, Summer 2025

Survey Date: July 2025 | Sample Size: 1,654 consumers | Region: Southeast US
(Florida, Georgia, North Carolina, South Carolina, Tennessee, Alabama, Mississippi)

BoltEnergy Brand Perception:
- Overall satisfaction: 7.9/10
- "Better value than Red Bull or Monster": 74% agree
- "I drink it at work or before exercise": 69% agree
- "I've recommended it to someone": 63% agree

FizzUp Brand Perception:
- Overall satisfaction: 7.1/10
- "Good value for a family cookout": 81% agree
- "I prefer it to paying for Coke": 55% agree

Key Consumer Verbatims — BoltEnergy:
- "I work in construction, start with one every morning. Cheap and effective."
- "Tropical Zero is my summer drink. I keep a case in the truck."
- "Switched from Monster. Bolt doesn't give me the jittery feeling."
- "My gym buddies all started drinking it after one of them found it at Publix."

Key Consumer Verbatims — FizzUp:
- "It's the cookout cola. I buy the big packs at Walmart every weekend."
- "Kids love FizzUp Lemonade for summer. Way cheaper than Sprite."

Category Trend Insights:
- Functional beverages (energy, protein, hydration) growing fastest in Southeast US.
  36% of adults drink an energy drink at least twice per week (up 8pp vs Summer 2024).
- Heat-driven demand: extremely hot summer in Southeast US drove record consumption of
  chilled beverages in convenience stores and Walmart superstores.
- Price sensitivity very high: 78% say price is a major factor in soft drink choice.
""", {"type": "sentiment_survey", "region": "Southeast US", "category": "Beverages", "period": "Summer 2025", "year": 2025}),

    ("sentiment_midwest_us_household_q3_2025", """
Consumer Sentiment Survey — Midwest US, Household Products Category, Q3 2025

Survey Date: September 2025 | Sample Size: 1,432 consumers | Region: Midwest US
(Illinois, Ohio, Michigan, Indiana, Wisconsin, Minnesota, Iowa, Missouri)

CleanBurst Brand Perception:
- Overall satisfaction: 7.4/10
- "Does a good job at getting clothes clean": 80% agree
- "Good value for the price": 77% agree
- "My regular go-to laundry brand": 38% agree
- "I'd switch to a cheaper option if available": 48% agree (loyalty risk indicator)

SprayShine Brand Perception:
- Overall satisfaction: 7.0/10
- "Effectively cleans multiple surfaces": 76% agree
- "Smells fresh and clean": 71% agree

Key Consumer Verbatims — CleanBurst:
- "I've used Tide my whole life but CleanBurst is half the price and my clothes look just as clean."
- "Capsules are so convenient, I'll never go back to powder."
- "Bought it at Meijer because it was on special. Impressed enough to keep buying."
- "Concerned it might not be as eco-friendly as some of the newer brands."

Category Trend Insights:
- Sustainability concerns growing in household cleaning: 52% of Midwest consumers say
  they actively look for eco/bio-friendly cleaning products.
- Concentrated/refillable formats interest: 44% say they would try a CleanBurst
  concentrated refill sachet if it were available and cheaper per wash.
- Capsules vs powder: 61% now prefer capsules over powder for laundry — consistent with
  CleanBurst's own sales data showing capsule overtaking powder in FY2025.
""", {"type": "sentiment_survey", "region": "Midwest US", "category": "Household", "period": "Q3 2025", "year": 2025}),

    ("sentiment_west_us_snacks_2025", """
Consumer Sentiment Survey — West US, Snacks Category, 2025

Survey Date: March 2025 | Sample Size: 1,733 consumers | Region: West US
(California, Oregon, Washington, Colorado, Nevada, Arizona, Utah)

Ridge & Crisp Brand Perception:
- Overall satisfaction: 7.6/10
- "Tastes like a proper British crisp": 69% agree
- "Good value for an imported snack": 66% agree
- "I buy it regularly": 31% agree

Chewy Bites Brand Perception:
- Overall satisfaction: 8.0/10
- "A genuinely healthy snack choice": 74% agree
- "Great for an on-the-go snack": 82% agree
- "I'd recommend it to health-conscious friends": 71% agree

Key Consumer Verbatims — Ridge & Crisp:
- "Whole Foods started stocking it — I tried the Sweet Chilli and I'm obsessed."
- "Feels like a proper European snack. More sophisticated flavour than Lay's."
- "The BBQ is a bit mild for my taste but the Original is spot on."

Key Consumer Verbatims — Chewy Bites:
- "I keep a box of Chewy Bites at my desk. Way better than a biscuit."
- "The Choc Chip is basically dessert that's good for you. Love it."
- "At Trader Joe's they're way cheaper than Kind bars and honestly as good."

Category Trend Insights:
- West US consumers are the most health-conscious in the US: 67% say they look for
  snacks with "natural ingredients" or "clean labels".
- Granola/cereal bars growing in the West Coast "wellness" shopper segment.
- British/European food brands carry strong "quality" and "premium" halo in California
  particularly, benefiting Ridge & Crisp and Velvet.
- 38% of West US consumers say they consciously reduced ultra-processed food intake
  over the past 12 months.
""", {"type": "sentiment_survey", "region": "West US", "category": "Snacks", "period": "2025", "year": 2025}),

    ("sentiment_france_confectionery_2025", """
Consumer Sentiment Survey — France, Confectionery Category, 2025

Survey Date: February 2025 | Sample Size: 1,521 consumers | Region: France
(Paris, Lyon, Marseille, Bordeaux, Nantes, Strasbourg)

Velvet Chocolate Brand Perception (post-Valentine's Day):
- Overall satisfaction: 8.5/10
- "High quality chocolate for a reasonable price": 84% agree
- "I would buy it as a gift": 71% agree
- "Better quality than most supermarket own-brands": 79% agree
- "I associate it with British quality": 67% agree

Key Consumer Verbatims:
- "J'ai découvert Velvet à Carrefour pour la Saint-Valentin — vraiment excellent pour le prix."
  ("I discovered Velvet at Carrefour for Valentine's Day — truly excellent for the price.")
- "Le chocolat noir 70% est très bien équilibré. Pas trop amer, pas trop sucré."
  ("The 70% dark chocolate is very well balanced. Not too bitter, not too sweet.")
- "Mon mari l'a acheté pour m'offrir — maintenant c'est notre marque habituelle."
  ("My husband bought it as a gift — now it's our regular brand.")
- "La qualité des ingrédients est clairement supérieure à beaucoup de marques françaises low-cost."

Category Trend Insights:
- Valentine's Day drove a 38% spike in premium chocolate sales across French supermarkets.
  Velvet's in-store gift displays at Carrefour and E.Leclerc were rated "excellent" by
  store managers.
- French consumers rank Velvet as the #2 most credible "premium accessible" chocolate brand
  after Lindt (domestic). Milka ranks #3.
- Dark chocolate preference very strong in France: 54% of surveyed consumers prefer dark
  over milk chocolate (UK equivalent: 31%). Velvet Dark 70% performance excellent.
- Growing interest in sustainability storytelling: 61% of French consumers say they want
  to know more about the cocoa sourcing of the chocolate they buy.
""", {"type": "sentiment_survey", "region": "France", "category": "Confectionery", "period": "2025", "year": 2025}),

    ("sentiment_germany_household_personal_care_2025", """
Consumer Sentiment Survey — Germany, Household & Personal Care Categories, 2025

Survey Date: April 2025 | Sample Size: 1,689 consumers | Region: Germany
(Berlin, Munich, Hamburg, Frankfurt, Cologne, Stuttgart, Düsseldorf)

CleanBurst Brand Perception:
- Overall satisfaction: 7.6/10
- "Effectively cleans at a competitive price": 81% agree
- "I prefer it to dm-Hausmarke (own-label)": 46% agree
- "I'd choose it over Ariel or Persil to save money": 58% agree

GlowDerm Brand Perception:
- Overall satisfaction: 8.6/10
- "Excellent SPF moisturiser for the price": 88% agree
- "I use it every morning": 72% agree
- "Best skincare value for money I've found": 69% agree

Key Consumer Verbatims — CleanBurst:
- "Ich kaufe CleanBurst immer bei REWE wenn es im Angebot ist. Macht einen guten Job."
  ("I always buy CleanBurst at REWE when it's on offer. Does a good job.")
- "Die Kapseln sind sehr praktisch. Ich werde nie wieder Pulver kaufen."
  ("The capsules are very practical. I'll never buy powder again.")
- "Würde mir eine Bio/Öko Zertifizierung wünschen — das ist wichtig für mich."
  ("Would like to see an eco/organic certification — that's important to me.")

Key Consumer Verbatims — GlowDerm:
- "Das beste Produkt das ich bei dm entdeckt habe. Echte tägliche Feuchtigkeit und LSF."
  ("The best product I've discovered at dm. Real daily moisture and SPF.")
- "Viel besser als viele teurere Marken. Meine Haut fühlt sich wirklich besser an."

Category Trend Insights:
- Eco-certification is the #1 purchase influencer for German household cleaning consumers:
  76% say they actively prefer certified eco products. CleanBurst's lack of current
  eco-cert is a barrier — product reformulation under consideration.
- German skincare market highly mature; GlowDerm's SPF angle plays well amid growing
  UV-awareness campaigns in German media.
""", {"type": "sentiment_survey", "region": "Germany", "category": "Household & Personal Care", "period": "2025", "year": 2025}),

    ("sentiment_australia_snacks_beverages_2025", """
Consumer Sentiment Survey — Australia, Snacks & Beverages Categories, 2025

Survey Date: October 2025 | Sample Size: 1,478 consumers | Region: Australia
(Sydney, Melbourne, Brisbane, Perth, Adelaide, Gold Coast)

BoltEnergy Brand Perception:
- Overall satisfaction: 8.4/10
- "The best value energy drink available in Australia": 79% agree
- "I drink it before sport or exercise": 66% agree
- "I've switched from Red Bull or V Energy to Bolt": 44% agree

Ridge & Crisp Brand Perception:
- Overall satisfaction: 7.5/10
- "I like that it's a British brand — feels premium": 63% agree
- "Good flavours, especially Sweet Chilli": 71% agree
- "Good price at Woolworths": 69% agree

Key Consumer Verbatims — BoltEnergy:
- "I started seeing Bolt everywhere at Chemist Warehouse and gym expos. Tried it, loved it."
- "Tropical Zero tastes like a holiday. I have one before every surf session."
- "Way cheaper than Red Bull but does the same job — no brainer."
- "The TikTok people were right about this one for once."

Key Consumer Verbatims — Ridge & Crisp:
- "Came over here from the UK and was stoked to find Ridge & Crisp at Woolworths."
- "Sweet Chilli goes great with a cold beer. Classic Australian BBQ snack now."
- "British crisps just hit different. More flavour than Smith's."

Category Trend Insights:
- Australia has the highest BoltEnergy satisfaction score of any market globally (8.4/10),
  driven by a strong sports and outdoor culture and Chemist Warehouse distribution reach.
- British food nostalgia among Australian consumers of UK heritage (estimated 30% of
  population) creates a ready-made audience for British brands like Ridge & Crisp and Velvet.
- Snacking occasion "before/after sport" growing significantly: +18pp vs 2023.
""", {"type": "sentiment_survey", "region": "Australia", "category": "Snacks & Beverages", "period": "2025", "year": 2025}),

    ("sentiment_uk_velvet_valentines_2025", """
Consumer Sentiment Survey — UK, Velvet Chocolate, Valentine's Day 2025

Survey Date: February 2025 | Sample Size: 934 consumers | Region: UK (National)
Survey Type: Post-event purchase survey (consumers who purchased chocolate as Valentine's gift)

Velvet Valentine's Gifting Performance:
- Purchased Velvet as Valentine's gift: 31% of chocolate gifters surveyed
- Satisfaction with product as gift: 9.1/10
- Recipient reaction rated "very positive" or "positive": 89%
- "I'd choose Velvet again next Valentine's Day": 84%

Key Consumer Verbatims:
- "My partner loved it. Said it tasted like Hotel Chocolat but I paid half the price."
- "The presentation box is beautiful. Looks expensive, isn't."
- "Bought the Dark 70% for my dad — he said it was the best chocolate he'd had in years."
- "Velvet is my Valentine's default now. Always gets a great reaction."
- "Managed to get the limited-edition heart box at Sainsbury's. Sold out quickly — wish
  they'd stocked more."

Purchase Channel Analysis:
- 38% bought from Sainsbury's
- 26% from Tesco
- 14% from Waitrose
- 12% from Marks & Spencer
- 10% from other (online, florist, gift shop)

Velvet Valentine's Gift Set was sold out in 28% of surveyed stores by Feb 12th (2 days
before Valentine's Day), suggesting under-supply relative to demand. CMO recommendation:
increase Valentine's production allocation by 20% for 2026.
""", {"type": "sentiment_survey", "region": "UK", "brand": "Velvet", "period": "Valentine's Day 2025", "year": 2025}),

    ("sentiment_us_boltenergy_q2_2025", """
Consumer Sentiment Survey — US, BoltEnergy, Q2 2025

Survey Date: June 2025 | Sample Size: 2,241 consumers | Region: United States (National)
Target Demographic: Age 18–40, energy drink consumers

BoltEnergy Awareness & Trial:
- Unaided brand awareness: 34% (up from 19% in Q2 2024)
- Trial rate (ever purchased): 48%
- Regular purchase (at least monthly): 29%
- Most common discovery method: Social media/TikTok (41%), Recommended by friend (28%),
  In-store impulse (23%), Advertising (8%)

BoltEnergy vs Competitors (among regular drinkers):
- "BoltEnergy tastes better than Red Bull": 61% agree
- "BoltEnergy is better value than Monster": 79% agree
- "BoltEnergy is better for me than competitors": 53% agree (aided by "smart energy" messaging)

Tropical Zero Launch Reception:
- Trial rate for Tropical Zero among existing Bolt buyers: 71%
- Tropical Zero satisfaction among triallists: 8.6/10
- "I prefer Tropical Zero to the original": 44% of triallists

Key Consumer Verbatims:
- "BoltEnergy blew up on my For You Page and I was skeptical. Now it's my daily driver."
- "My whole office switched from Red Bull to Bolt after one guy brought it in."
- "The Tropical Zero is the summer drink of 2025. No question."
- "Honest ingredients, reasonable price, tastes good. What else do you need?"

NPS Score: +47 (Red Bull benchmark: +31; Monster benchmark: +28).
Purchasing Location: Target (34%), Whole Foods (21%), CVS/Walgreens (24%), Other (21%).
""", {"type": "sentiment_survey", "region": "US", "brand": "BoltEnergy", "period": "Q2 2025", "year": 2025}),

    ("sentiment_global_sustainability_packaging_2025", """
Consumer Sentiment Survey — Global, Sustainability & Packaging, 2025

Survey Date: March–April 2025 | Sample Size: 6,840 consumers across UK, US, France,
Germany and Australia | Conducted by Ipsos MORI for Hartwell Consumer Brands

Global Findings:

Packaging Sustainability Expectations:
- 68% of global consumers say it is "important" or "very important" that a CPG brand
  uses recyclable packaging.
- 54% say they have avoided buying a product due to excessive or non-recyclable packaging.
- Germany highest concern (81% say packaging sustainability is important).
- US lowest concern (52%) but concern growing +9pp vs 2023 survey.

Hartwell Brand Perceptions on Sustainability:
- "Hartwell is doing enough on sustainability": 41% agree; 29% disagree; 30% neutral/
  don't know. A clear gap versus expectations.
- "I trust Hartwell to keep its sustainability promises": 47% agree.

Category-Specific Packaging Concerns:
- Crisp bags (Ridge & Crisp, Golden Crunch): 61% of UK consumers say crisp bag
  non-recyclability bothers them. Highest concern category.
- Nappy packaging (TenderCare): 58% globally say disposable nappy waste is a concern;
  only 22% are aware of any Hartwell nappy recycling programme.
- Laundry capsule pods (CleanBurst): 43% concerned about plastic pod waste. Strong
  appetite for refill/concentrate formats.

Consumer Appetite for Greener Formats:
- 64% would try a refillable CleanBurst concentrate if it saved money.
- 49% would pay 10% more for Ridge & Crisp in compostable packaging.
- 71% would prefer Velvet if it offered "100% recyclable gifting packaging".

Implications for Hartwell:
- Packaging messaging needs stronger retail and on-pack communication.
- CleanBurst Eco Refill Sachet (in development for 2026) is highly consumer validated.
- Velvet recyclable gifting box for Christmas 2025 is prioritised investment.
""", {"type": "sentiment_survey", "scope": "global", "category": "Sustainability", "period": "2025", "year": 2025}),

    ("sentiment_uk_tendercare_baby_2025", """
Consumer Sentiment Survey — UK, TenderCare Baby Products, 2025

Survey Date: September 2025 | Sample Size: 1,108 consumers | Region: UK (National)
Target Demographic: Parents with children under 3 years old

TenderCare Brand Perception:
- Overall satisfaction: 8.7/10 (highest Hartwell brand score in UK)
- "TenderCare is gentle on my baby's skin": 91% agree
- "I trust TenderCare as a brand": 86% agree
- "Worth paying more than own-label": 69% agree
- Net Promoter Score: +61 (exceptional)

Key Consumer Verbatims:
- "My baby has sensitive skin and TenderCare wipes are the only ones that don't cause
  a reaction. I wouldn't risk switching."
- "The nappies are brilliant. Leak-proof and my little one hasn't had any nappy rash."
- "My midwife recommended TenderCare. That recommendation was enough for me."
- "I wish there was a Size 5 — as my daughter grows I'll have to switch brands."
- "More expensive than Aldi's own, but peace of mind with a new baby is priceless."

Purchase Channel:
- Boots: 44% of buyers
- Tesco / Sainsbury's: 35%
- Amazon / online: 14%
- Other supermarket: 7%

Unmet Needs Identified:
- Size 5 nappies (9–15kg): 39% of parents say they would stay with TenderCare if Size 5
  were available (currently switching to Pampers or Huggies at this size).
  (Note: Size 5 Sensitive launching Q1 2025 — see innovation pipeline.)
- Organic certified wipes: 28% would pay premium for a certified organic variant.
- Pull-up training nappies: 34% of parents with 18–30 month children want a TenderCare
  pull-up format.
""", {"type": "sentiment_survey", "region": "UK", "brand": "TenderCare", "category": "Baby & Child", "period": "2025", "year": 2025}),

    ("sentiment_germany_cleanBurst_2025", """
Consumer Sentiment Survey — Germany, CleanBurst Laundry Detergent, 2025

Survey Date: June 2025 | Sample Size: 1,302 consumers | Region: Germany
(Berlin, Munich, Hamburg, Frankfurt, Cologne)

CleanBurst Brand Perception:
- Overall satisfaction: 7.5/10
- "Gets clothes clean at a good price": 83% agree
- "I would buy it again": 74% agree
- "I trust it is safe for my family's clothes": 78% agree
- "I am concerned it is not eco-certified": 52% agree (key risk indicator)

Capsules vs Powder:
- 67% prefer capsules; 33% prefer powder — consistent with FY2025 sales shift.
- Key capsule drivers: convenience (89%), no mess (72%), correct dosing (68%).

German Eco Sensitivity:
- 81% of German CleanBurst buyers say eco/sustainability credentials matter when
  choosing a detergent.
- 71% say they would increase purchase frequency if CleanBurst obtained Blauer Engel
  (German eco-label) certification.
- 44% are currently using CleanBurst alongside or alternating with an eco-certified
  brand (Frosch, Seventh Generation, dm's own-label Denkmit Eco).

Key Consumer Verbatims:
- "CleanBurst macht einen guten Job aber ich habe ein schlechtes Gewissen weil es
  kein Öko-Zertifikat hat." ("CleanBurst does a good job but I feel guilty because it
  has no eco-certificate.")
- "Würde am liebsten zu 100% Öko wechseln aber CleanBurst ist billiger."
  ("Would love to switch to 100% eco but CleanBurst is cheaper.")
- "Wenn CleanBurst den Blauen Engel hätte, würde ich ausschließlich das kaufen."
  ("If CleanBurst had the Blaue Engel label I would buy exclusively that.")

Strategic Implication: Blauer Engel certification for CleanBurst Capsules is a
priority for Germany. Marketing team to build a 2026 business case.
""", {"type": "sentiment_survey", "region": "Germany", "brand": "CleanBurst", "period": "2025", "year": 2025}),

    ("sentiment_france_glowderm_2025", """
Consumer Sentiment Survey — France, GlowDerm Skincare, 2025

Survey Date: October 2025 | Sample Size: 987 consumers | Region: France
(Paris, Lyon, Bordeaux, Marseille, Nantes, Lille)

GlowDerm Brand Perception:
- Overall satisfaction: 8.8/10 (highest Hartwell score in France)
- "Leaves skin visibly more moisturised": 87% agree
- "Daily SPF protection is important to me": 81% agree
- "Very good value for the quality": 84% agree
- "I'd recommend it to friends and family": 79% agree

Key Consumer Verbatims:
- "Je l'utilise chaque matin depuis 8 mois. Ma peau n'a jamais été aussi bien hydratée."
  ("I've used it every morning for 8 months. My skin has never been so well moisturised.")
- "Le SPF 15 est parfait pour un usage quotidien. Je ne sors plus sans."
  ("SPF 15 is perfect for daily use. I never go out without it anymore.")
- "Prix très raisonnable pour une crème de cette qualité. J'ai essayé des marques à 3x le
  prix et GlowDerm est meilleure." ("Very reasonable price for a cream of this quality.
  I've tried brands at 3x the price and GlowDerm is better.")
- "J'attends avec impatience la crème de nuit — ma pharmacienne a dit qu'elle arrive en 2026."
  ("I'm looking forward to the night cream — my pharmacist said it's coming in 2026.")

Purchase Channel in France:
- Pharmacy chains (Pharmacie Lafayette, etc.): 52%
- Auchan / Carrefour: 31%
- Online (Amazon.fr, Nocibé): 17%

French Market Opportunity:
- Strong word-of-mouth in French pharmacy channel driving trial without heavy advertising.
- Pharmacist recommendations are the #1 trust driver for skincare in France.
  Hartwell's pharmacy rep programme in France rated highly by store managers.
- GlowDerm is now a top-10 moisturiser by unit sales in French pharmacy. Targeting top-5
  by end of FY2026.
""", {"type": "sentiment_survey", "region": "France", "brand": "GlowDerm", "period": "2025", "year": 2025}),

    ("sentiment_australia_pawfeast_2025", """
Consumer Sentiment Survey — Australia, PawFeast Pet Nutrition, 2025

Survey Date: August 2025 | Sample Size: 1,124 consumers | Region: Australia
(Sydney, Melbourne, Brisbane, Perth, Adelaide)
Target Demographic: Dog and cat owners

PawFeast Brand Perception:
- Overall satisfaction: 8.2/10
- "My pet loves it": 84% agree (dog owners); 79% agree (cat owners)
- "Good value for the quality of ingredients": 78% agree
- "I feel good feeding my pet PawFeast": 73% agree
- "The grain-free range is worth the extra price": 68% agree among grain-free buyers

Key Consumer Verbatims:
- "My border collie's coat has genuinely improved since I switched to PawFeast Chicken."
- "The salmon cat food is the only wet food my cat actually eats. She's very fussy."
- "I love that the grain-free range is available now. My dog has a sensitive stomach."
- "Found it at PetStock. Cheaper than Hill's Science Diet but seems just as good."
- "It's an Australian-friendly brand even though it's British. Nice to find at Woolworths."

Competitive Context in Australia:
- Purina (#1, 34%), Royal Canin (#2, 18%), PawFeast (#3, 11%), Hills (#4, 9%).
- PawFeast gaining share rapidly — +4pp in 12 months, primarily from Hills and private label.
- "Naturalness" and "grain-free" positioning resonating strongly in Australian premium
  pet care (premium is 44% of the AU pet food market and growing at 16% CAGR).

Category Trend Insights:
- 69% of Australian pet owners say their pet's diet is "as important or more important"
  than their own diet. Humanisation of pets driving premiumisation.
- 51% have increased pet food spend in the last 12 months.
- 38% have switched brands based on ingredient transparency concerns.
""", {"type": "sentiment_survey", "region": "Australia", "brand": "PawFeast", "period": "2025", "year": 2025}),

    ("sentiment_global_nps_2025", """
Hartwell Consumer Brands — Global Net Promoter Score (NPS) Report 2025

Survey Date: Q3 2025 | Sample Size: 14,200 consumers across 5 markets
Methodology: Standard NPS (0–10 scale); Promoters 9–10, Passives 7–8, Detractors 0–6

Global Brand NPS Scores (2025 vs 2024):

Brand               NPS 2025   NPS 2024   Change
GlowDerm              +64        +51        +13
TenderCare            +61        +58        +3
BoltEnergy            +47        +29        +18
Velvet                +43        +38        +5
Chewy Bites           +38        +34        +4
PawFeast              +36        +28        +8
Ridge & Crisp         +29        +26        +3
Silkwave              +24        +21        +3
CleanBurst            +19        +17        +2
FizzUp                +14        +12        +2
SprayShine            +12        +10        +2
FreshGuard            +18        +15        +3
Golden Crunch         +27        +22        +5
Rainbow               +21        +18        +3
PureFlow              +16        +13        +3
Sunrise               +22        +19        +3

Key Insights:
- BoltEnergy saw the largest NPS improvement (+18pp), driven by US Gen Z adoption and
  Tropical Zero launch.
- GlowDerm has the highest absolute NPS in the portfolio (+64), reflecting extremely
  high consumer loyalty and satisfaction.
- TenderCare has the most stable high NPS, reflecting deep trust in baby care.
- FizzUp and CleanBurst remain the portfolio's lowest NPS brands, both in value-oriented
  segments where switching costs are low and own-label competition is high.
- Market-by-market NPS is highest in Australia (portfolio avg +41) and lowest in Germany
  (portfolio avg +22), where price sensitivity and eco-certification gaps are most acute.
""", {"type": "sentiment_survey", "scope": "global", "category": "NPS", "period": "Q3 2025", "year": 2025}),

    ("sentiment_uk_chewy_bites_health_snacking_2025", """
Consumer Sentiment Survey — UK, Chewy Bites, Health Snacking Trends, 2025

Survey Date: January 2025 | Sample Size: 1,607 consumers | Region: UK (National)
Target Demographic: Adults 18–55 who purchase cereal/granola bars at least monthly

Chewy Bites Brand Perception:
- Overall satisfaction: 8.0/10
- "Chewy Bites is genuinely healthy": 72% agree
- "Good value compared to rival bars": 81% agree
- "I feel better about eating Chewy Bites than a biscuit or crisp": 76% agree
- "I'd recommend it to a health-conscious friend": 74% agree

Key Consumer Verbatims:
- "January is when I reset my diet. Chewy Bites are the snack that keeps me on track."
- "The granola bar is a lunchbox staple for both me and my kids."
- "Choc Chip is my desk drawer snack — it's basically a treat that doesn't feel guilty."
- "A lot cheaper than Kind or Nakd and just as tasty. I don't understand why people pay more."
- "Would love a high-protein version. I do a lot of running and need more fuel."

Occasions & Consumption Context:
1. Mid-morning desk snack (44%)
2. Lunchbox / school packed lunch (38%)
3. Post-gym / post-exercise snack (27%)
4. Afternoon pick-me-up (33%)
5. Travel / commuting snack (21%)

Health Snacking Trend Insights:
- January "New Year health resolution" effect is Chewy Bites' strongest purchase driver:
  sales uplift of 34% in January vs December (consistent with seasonal sales data).
- "Natural ingredients" and "no artificial colours/flavours" are the top two on-pack
  claims that drive purchase among health-conscious UK consumers (cited by 68% and 59%).
- Protein content growing in importance: 54% of 18–35s say protein content influences
  their bar choice. Chewy Bites Protein Bar (in development for 2026) strongly validated:
  71% say they would trial it, 44% say they would pay up to 20p more per bar.
- Competition: Nature Valley (27% first choice), Nakd (19%), Chewy Bites (18%),
  Eat Natural (12%), own-label (16%).
""", {"type": "sentiment_survey", "region": "UK", "brand": "Chewy Bites", "category": "Snacks", "period": "2025", "year": 2025}),

    ("sentiment_uk_boltenergy_gen_z_2025", """
Consumer Sentiment Survey — UK, BoltEnergy, Gen Z Consumer Segment, 2025

Survey Date: July 2025 | Sample Size: 1,243 consumers | Region: UK (National)
Target Demographic: Age 16–26 (Gen Z), energy drink consumers or potential triallists

BoltEnergy Awareness & Perception among UK Gen Z:
- Unaided brand awareness: 61% (up from 38% in July 2024)
- Trial rate: 54%
- Monthly+ purchase frequency: 37%
- "BoltEnergy feels like a brand that gets people my age": 69% agree
- "I'd be embarrassed to be seen with BoltEnergy": 4% agree (low — very positive)
- "BoltEnergy is more authentic than Red Bull": 58% agree

Discovery Channels:
- TikTok (organic content / creator posts): 52%
- Recommended by friend/peer: 31%
- Seen in convenience store / petrol station: 24%
- Instagram: 18%
- YouTube: 11%

Key Consumer Verbatims:
- "My whole sixth form basically lives on Bolt during exam season. It's the default energy drink now."
- "Red Bull feels like it's for 30-year-olds. Bolt feels like it's actually for us."
- "The Tropical Zero is genuinely the best energy drink flavour I've ever tried."
- "I saw it constantly on my For You Page, tried it, and now I buy it every week."
- "It's cheaper than Red Bull and honestly tastes better. Why would I buy anything else?"

Brand Health Risks:
- "If Bolt gets too mainstream/corporate it'll lose its cool": 41% of Gen Z brand fans
  cite this as a concern. Maintaining an authentic, non-corporate tone of voice is essential.
- 22% of Gen Z triallists did not repurchase — primary reason: "couldn't find it in my
  local shop" (distribution gap in smaller convenience stores).

NPS among UK Gen Z: +58 (vs overall UK portfolio NPS for BoltEnergy: +47).
""", {"type": "sentiment_survey", "region": "UK", "brand": "BoltEnergy", "category": "Beverages", "period": "2025", "year": 2025}),

    ("sentiment_uk_ridge_crisp_brand_health_q1_2025", """
Consumer Sentiment Survey — UK, Ridge & Crisp Brand Health Tracker, Q1 2025

Survey Date: March 2025 | Sample Size: 2,318 consumers | Region: UK (National)
Survey Type: Quarterly brand health tracker (syndicated with Nielsen)

Brand Awareness & Consideration:
- Spontaneous brand awareness: 71% (Walkers: 94%, Pringles: 83%)
- "Brands I would consider buying": 58% include Ridge & Crisp
- "My preferred crisp brand": 12% (Walkers 41%, Pringles 22%, own-label 18%)

Brand Equity Attributes (% agree):
- "Good honest British crisps": 78%
- "Good flavour variety": 66%
- "Consistent quality I can rely on": 74%
- "Worth the price": 71%
- "Modern / relevant": 48% (gap vs competitors — opportunity)
- "Innovative / exciting": 34% (gap — needs addressing with Baked launch)

Key Consumer Verbatims:
- "Ridge & Crisp is just reliable. I know what I'm getting and it's always good."
- "I don't think about the brand much, I just always pick it up. It's a habit."
- "The Sweet Chilli is underrated. More people should know about it."
- "Feels a bit old-fashioned compared to some of the newer snack brands. Could do with a refresh."
- "Cheap enough that I don't hesitate. That's the key thing."

Purchase Frequency:
- At least weekly: 28%
- 2–3 times per month: 34%
- Monthly: 22%
- Less often: 16%

Baked Variant Pre-Launch Interest:
- "I would trial a baked/lower fat Ridge & Crisp": 62% agree
- "I would switch to baked if the flavour was as good": 44%
- Baked launch (Q3 2025) validated as a high-opportunity incremental SKU.
""", {"type": "sentiment_survey", "region": "UK", "brand": "Ridge & Crisp", "period": "Q1 2025", "year": 2025}),

    ("sentiment_uk_pawfeast_2025", """
Consumer Sentiment Survey — UK, PawFeast Pet Nutrition, 2025

Survey Date: June 2025 | Sample Size: 1,087 consumers | Region: UK (National)
Target Demographic: UK dog and cat owners who regularly purchase branded pet food

PawFeast Brand Perception:
- Overall satisfaction: 7.9/10
- "My pet visibly enjoys PawFeast": 82% agree
- "Good nutritional quality for the price": 77% agree
- "I trust PawFeast as a brand": 74% agree
- "I would switch if I found something cheaper with similar quality": 39%

Key Consumer Verbatims:
- "My Labrador has been on PawFeast Chicken for two years. He's in great shape."
- "The salmon cat food is the only thing my cat doesn't turn her nose up at."
- "I switched from Purina to PawFeast when my vet mentioned the ingredients were similar
  but it was cheaper. Haven't looked back."
- "Grain-free is brilliant for my dog's digestion. Noticed a real difference."
- "Wish there was a larger bag format for the dry food — 1kg goes quickly with two dogs."

Purchase Channel:
- Tesco / Sainsbury's: 43%
- Pets at Home: 29%
- Amazon / online: 16%
- Aldi / Lidl: 8%
- Other: 4%

Category Trends:
- UK pet humanisation trend continues: 74% of UK pet owners consider their pet "part of
  the family", up 8pp vs 2023. This drives willingness to pay more for premium nutrition.
- Grain-free pet food growing at 22% CAGR in UK. PawFeast grain-free range well-positioned.
- 46% of UK dog owners say they read ingredient labels on pet food, up 14pp vs 2022.
- Unmet need: 38% say they would buy PawFeast if it offered a larger 3kg or 5kg bag.
""", {"type": "sentiment_survey", "region": "UK", "brand": "PawFeast", "category": "Pet Care", "period": "2025", "year": 2025}),

    ("sentiment_uk_rainbow_gummies_2025", """
Consumer Sentiment Survey — UK, Rainbow Fruit Gummies, Children's Confectionery, 2025

Survey Date: August 2025 | Sample Size: 891 parents | Region: UK (National)
Target Demographic: Parents of children aged 4–12 who regularly purchase children's sweets

Rainbow Brand Perception (rated by parents):
- Overall satisfaction: 7.6/10
- "My children love Rainbow Gummies": 88% agree
- "An acceptable treat I'm comfortable giving my child": 71% agree
- "Good value for children's sweets": 79% agree
- "Prefer them over competitor gummy brands": 52% agree

Key Consumer Verbatims:
- "They're the go-to treat for a Friday night film with the kids."
- "My daughter calls them 'the rainbow sweets' — she'd be devastated if I stopped buying them."
- "They're not the healthiest but as an occasional treat they're fine. Nice natural-ish colours."
- "Cheaper than Haribo and honestly my kids prefer them."
- "The bag size is perfect — not so big that they eat them all at once."

Children's Preferences (reported by parents):
- Favourite flavour in mixed bag: Strawberry (41%), Orange (28%), Lemon (18%), Other (13%)
- "My child asks for Rainbow specifically (not just gummies in general)": 62%

Category Trends:
- School holiday peaks very pronounced: 73% of parents report highest sweet purchase
  frequency in summer holidays (July–August) and Christmas/Easter holidays.
- Parent concern about sugar content growing: 58% say they actively limit gummy sweets
  frequency; 34% would switch to Rainbow if a reduced-sugar variant were available.
- Resealable packaging requested by 67% of parents — current non-resealable 150g bag
  seen as a freshness and portion-control issue. A resealable format would be a purchase driver.
""", {"type": "sentiment_survey", "region": "UK", "brand": "Rainbow", "category": "Confectionery", "period": "2025", "year": 2025}),

    ("sentiment_us_northeast_tendercare_2025", """
Consumer Sentiment Survey — Northeast US, TenderCare Baby Products, 2025

Survey Date: May 2025 | Sample Size: 1,198 consumers | Region: Northeast US
(New York, New Jersey, Connecticut, Massachusetts, Pennsylvania, Maryland)
Target Demographic: Parents with children under 3

TenderCare Brand Perception:
- Overall satisfaction: 8.5/10
- "Gentle enough for my baby's sensitive skin": 89% agree
- "I trust this brand with my baby": 84% agree
- "Worth paying more than own-label": 72% agree
- "I discovered TenderCare at CVS or Walgreens": 61% agree (pharmacy channel validation)
- NPS: +59

Key Consumer Verbatims:
- "My paediatrician mentioned fragrance-free wipes. TenderCare was the one I found at CVS
  and we've never had a reaction."
- "The nappies are fantastic. My son had terrible nappy rash with Pampers and zero issues
  with TenderCare."
- "British baby brands have a reputation for being gentler. That drew me to try it."
- "I tell every new mum I know about TenderCare. It's the best thing I've found."
- "Slightly harder to find than Pampers but CVS always has them — that's where I stock up."

Distribution Impact:
- Northeast US pharmacy (CVS, Walgreens) rollout in FY2025 added 2,100 new stockist
  locations. TenderCare is now available within 5 miles of 91% of Northeast US households.
- 68% of TenderCare buyers in this region are new customers (not previously buying
  TenderCare), demonstrating strong trial conversion at pharmacy shelf.

Competitive Context:
- Pampers #1 (52% first choice), Huggies #2 (24%), TenderCare #3 (14% and growing from 6%
  in 2024), Own-label #4 (10%).
""", {"type": "sentiment_survey", "region": "Northeast US", "brand": "TenderCare", "category": "Baby & Child", "period": "2025", "year": 2025}),

    ("sentiment_west_us_glowderm_2025", """
Consumer Sentiment Survey — West US, GlowDerm Skincare, 2025

Survey Date: April 2025 | Sample Size: 1,089 consumers | Region: West US
(California, Oregon, Washington, Colorado, Nevada, Arizona)
Target Demographic: Adults 22–55, skincare purchasers

GlowDerm Brand Perception:
- Overall satisfaction: 8.7/10
- "Noticeably improves my skin's hydration": 85% agree
- "Daily SPF protection is a priority for me": 88% agree (highest of any Hartwell market)
- "Excellent value versus premium skincare brands": 82% agree
- "I've recommended GlowDerm to at least one person": 67% agree

Key Consumer Verbatims:
- "I live in California. SPF every single day is non-negotiable. GlowDerm is the most
  affordable quality daily SPF moisturiser I've found."
- "I replaced a $60 La Mer-adjacent moisturiser with GlowDerm at a quarter of the price.
  My skin looks the same, honestly better."
- "Found it at Whole Foods on a whim. Now I tell everyone about it."
- "The texture is perfect under makeup. Doesn't pill or feel heavy."
- "British skincare brand — I was curious. Really glad I tried it."

West US Skincare Market Insights:
- 91% of California consumers say daily SPF use is important (vs 68% UK national average).
  GlowDerm's SPF 15 inclusion resonates exceptionally well in a UV-conscious market.
- "Clean beauty" interest high: 59% look for "free from parabens/synthetic fragrance" —
  GlowDerm's formulation credentials are a positive.
- Whole Foods Market is the key trial channel: 74% of West US GlowDerm buyers first
  purchased at Whole Foods or Trader Joe's.
- Night cream demand: 79% of current West US GlowDerm users say they would purchase a
  GlowDerm night cream — strongest demand signal for 2026 launch of any market.
""", {"type": "sentiment_survey", "region": "West US", "brand": "GlowDerm", "category": "Personal Care", "period": "2025", "year": 2025}),

    ("sentiment_southeast_us_snacks_q1_2025", """
Consumer Sentiment Survey — Southeast US, Snacks & Confectionery, Q1 2025

Survey Date: February 2025 | Sample Size: 1,544 consumers | Region: Southeast US
(Florida, Georgia, North Carolina, South Carolina, Tennessee, Alabama)

Ridge & Crisp Brand Perception:
- Overall satisfaction: 7.4/10
- "A premium snack compared to American chip brands": 64% agree
- "Good for a Super Bowl or sports party": 71% agree
- "Good value for an imported snack": 62% agree

Velvet Chocolate Brand Perception:
- Overall satisfaction: 8.1/10
- "Better quality than American chocolate brands": 73% agree
- "I buy it as a Valentine's or gift item": 59% agree

Key Consumer Verbatims — Ridge & Crisp:
- "My wife is British so we always have Ridge & Crisp in the house. My American friends
  love them."
- "The Sweet Chilli flavour is incredible. Way more interesting than regular Lay's."
- "They sell them at Publix now which is great — used to have to go to specialty stores."

Key Consumer Verbatims — Velvet:
- "Picked it up for Valentine's Day after seeing it at Publix. My girlfriend was so pleased —
  she said it was better than most American chocolates."
- "The Dark 70% is fantastic. Rich but not bitter. I keep a bar in my desk."

Category Trends:
- "Better-for-you" snacking growing strongly in Southeast US: 49% of consumers say they
  have consciously reduced ultra-processed snack consumption.
- British/European food brands growing in distribution across Southeast US grocery
  (Publix, HEB, Kroger). Seen as higher quality and more "sophisticated" by 67%.
- Valentine's and Super Bowl are the two largest confectionery impulse purchase occasions
  in Southeast US, both falling in Q1. Velvet's gifting positioning is well-timed.
""", {"type": "sentiment_survey", "region": "Southeast US", "category": "Snacks & Confectionery", "period": "Q1 2025", "year": 2025}),

    ("sentiment_midwest_us_beverages_summer_2025", """
Consumer Sentiment Survey — Midwest US, Beverages Category, Summer 2025

Survey Date: August 2025 | Sample Size: 1,389 consumers | Region: Midwest US
(Illinois, Ohio, Michigan, Indiana, Wisconsin, Minnesota, Missouri)

FizzUp Brand Perception:
- Overall satisfaction: 7.3/10
- "My family's cookout cola": 76% agree
- "Best value for money in the CSD aisle": 82% agree
- "I'd switch to own-label if it were cheaper": 44%

BoltEnergy Brand Perception:
- Overall satisfaction: 7.8/10
- "A great pre-work or pre-gym drink": 72% agree
- "Better value than the big energy drink brands": 79% agree

Key Consumer Verbatims — FizzUp:
- "I stock up on FizzUp Zero at Meijer every other week. It's my daily lunch drink."
- "For a big family BBQ I buy the FizzUp multi-pack — nobody complains and the price is right."
- "Honestly can't tell the difference between FizzUp and Pepsi in a blind taste test."

Key Consumer Verbatims — BoltEnergy:
- "I'm a nurse. Bolt gets me through a 12-hour shift. Cheaper than Monster and tastes better."
- "The Tropical Zero launched and I basically haven't had anything else all summer."

Category Trends:
- Summer 2025 heat wave across Midwest (June–August average temps 2°C above 10-year mean)
  drove highest-ever convenience store chilled drinks sales in Illinois and Ohio.
- Energy drink penetration in Midwest now at 44% of 18–45s (drinking at least monthly),
  up 12pp since Summer 2023. BoltEnergy gaining share from Monster in value sub-segment.
- Zero-sugar preferences: 51% of Midwest beverage consumers now prefer zero/low sugar
  variants over full-sugar equivalents (up from 38% in Summer 2023).
""", {"type": "sentiment_survey", "region": "Midwest US", "category": "Beverages", "period": "Summer 2025", "year": 2025}),

    ("sentiment_france_snacks_ridge_crisp_2025", """
Consumer Sentiment Survey — France, Ridge & Crisp Snacks, 2025

Survey Date: June 2025 | Sample Size: 1,102 consumers | Region: France
(Paris, Lyon, Marseille, Bordeaux, Toulouse, Nantes)

Ridge & Crisp Brand Perception:
- Overall satisfaction: 7.8/10
- "A premium British snack brand": 74% agree
- "Better quality than French own-label crisps": 68% agree
- "I discovered it and was pleasantly surprised": 77% agree
- "Good value for an imported product": 61% agree

Key Consumer Verbatims:
- "Mes enfants adorent les Ridge & Crisp Sweet Chilli depuis qu'on les a trouvés à Carrefour."
  ("My children love Ridge & Crisp Sweet Chilli since we found them at Carrefour.")
- "Meilleur que les chips françaises habituelles — plus de goût, meilleure texture."
  ("Better than regular French crisps — more flavour, better texture.")
- "Le côté 'marque britannique' est un gage de qualité pour moi."
  ("The 'British brand' angle is a sign of quality for me.")
- "Je les achète pour les apéritifs. Mes invités les remarquent toujours."
  ("I buy them for aperitifs. My guests always notice them.")

French Snacking Context:
- The French "apéritif" occasion (pre-dinner drinks and nibbles) is the #1 premium
  crisp consumption context in France — 61% of Ridge & Crisp occasions are aperitif.
  This is a higher-engagement occasion than UK "watching TV" (46%), suggesting stronger
  premiumisation potential in France.
- "British food" carries strong quality perception in France: 72% associate British food
  brands with higher quality than own-label equivalents.
- Premium snack market in France growing at 9% CAGR. Ridge & Crisp well-positioned.
- Distribution gap: 38% of interested consumers say they "can't always find it in their
  usual store". Securing broader Intermarché and E. Leclerc distribution is a priority.
""", {"type": "sentiment_survey", "region": "France", "brand": "Ridge & Crisp", "category": "Snacks", "period": "2025", "year": 2025}),

    ("sentiment_france_beverages_boltenergy_fizzup_2025", """
Consumer Sentiment Survey — France, Beverages (BoltEnergy & FizzUp), 2025

Survey Date: September 2025 | Sample Size: 1,187 consumers | Region: France
(Paris, Lyon, Bordeaux, Toulouse, Strasbourg, Marseille)

BoltEnergy Brand Perception (France):
- Overall satisfaction: 7.6/10
- "Good value energy drink": 73% agree
- "I prefer it to Red Bull for daily use": 52% agree
- "The Tropical Zero is my favourite flavour": 58% agree (among Tropical Zero triallists)

FizzUp Brand Perception (France):
- Overall satisfaction: 6.8/10
- "Good value cola for everyday use": 79% agree
- "I buy it when I want a cola but don't want to spend on Coca-Cola": 71% agree

Key Consumer Verbatims — BoltEnergy:
- "J'ai découvert Bolt sur les réseaux sociaux et ça m'a convaincu d'essayer. Très bon."
  ("I discovered Bolt on social media and it convinced me to try it. Very good.")
- "Plus abordable que Red Bull avec le même effet. Désormais mon choix habituel au travail."
  ("More affordable than Red Bull with the same effect. Now my usual choice at work.")

Key Consumer Verbatims — FizzUp:
- "Pour la maison, FizzUp Zero Cola remplace le Coca sans problème. La famille est contente."
  ("For home, FizzUp Zero Cola replaces Coke without problem. The family is happy.")

France Beverage Category Insights:
- French energy drink market growing 18% YoY, led by Red Bull (45% share) but challenger
  brands gaining fast. BoltEnergy now holds 6% value share in France (up from 3% in 2024).
- French regulatory environment: the Nutri-Score system rates BoltEnergy as grade D due
  to caffeine and sugar content — limits mainstream grocery shelf placement. Zero variants
  score better (grade C). Reformulation team reviewing options.
- 44% of French consumers say they prefer European-origin drinks brands over US brands.
  BoltEnergy's British provenance is a moderate positive in France.
""", {"type": "sentiment_survey", "region": "France", "category": "Beverages", "period": "2025", "year": 2025}),

    ("sentiment_germany_snacks_confectionery_2025", """
Consumer Sentiment Survey — Germany, Snacks & Confectionery, 2025

Survey Date: March 2025 | Sample Size: 1,456 consumers | Region: Germany
(Berlin, Munich, Hamburg, Frankfurt, Cologne, Stuttgart)

Velvet Chocolate Brand Perception:
- Overall satisfaction: 8.3/10
- "Excellent quality British chocolate": 86% agree
- "My choice for a small gift or hostess present": 67% agree
- "Better quality than Milka at a similar price": 58% agree
- "I buy the Dark 70% regularly": 44% agree (dark preference very strong in Germany)

Ridge & Crisp Brand Perception:
- Overall satisfaction: 7.4/10
- "A premium alternative to German crisp brands": 64% agree
- "I buy it for special occasions rather than every week": 71% agree

Key Consumer Verbatims — Velvet:
- "Echte britische Schokolade — ganz anders als die meisten deutschen oder Schweizer Marken."
  ("Real British chocolate — quite different from most German or Swiss brands.")
- "Das dunkle 70% ist perfekt. Ich kaufe immer mehrere für den Vorrat."
  ("The dark 70% is perfect. I always buy several to stock up.")
- "Ich habe Velvet als Gastgeschenk mitgebracht. Alle waren begeistert."
  ("I brought Velvet as a hostess gift. Everyone was delighted.")

Key Consumer Verbatims — Ridge & Crisp:
- "Für ein britisches Knabberzeug ist es hervorragend. Besser als ich erwartet hatte."
  ("For a British snack it's excellent. Better than I expected.")

Germany Confectionery Market Insights:
- Dark chocolate dominates premium confectionery in Germany: 58% prefer dark over milk
  (vs 31% in UK). Velvet Dark 70% is the strongest performer in the German range.
- "Rainforest Alliance" and "Fairtrade" certification highly important to German chocolate
  buyers: 77% say ethical sourcing influences their premium chocolate choice.
  Velvet's sourcing story must be communicated more prominently on German pack.
- Seasonal gifting (Christmas/Weinachten) accounts for 34% of annual German chocolate sales.
  Velvet's Christmas gift tins are growing fast: +28% volume YoY at REWE and Edeka.
""", {"type": "sentiment_survey", "region": "Germany", "category": "Snacks & Confectionery", "period": "2025", "year": 2025}),

    ("sentiment_germany_beverages_boltenergy_2025", """
Consumer Sentiment Survey — Germany, BoltEnergy Beverages, 2025

Survey Date: July 2025 | Sample Size: 1,133 consumers | Region: Germany
(Berlin, Munich, Hamburg, Frankfurt, Cologne, Düsseldorf)
Target Demographic: Adults 18–40, energy drink consumers

BoltEnergy Brand Perception in Germany:
- Overall satisfaction: 7.9/10
- "Good value compared to Red Bull": 76% agree
- "I trust the ingredients list": 62% agree
- "I've seen it promoted on social media": 57% agree
- "I'd recommend it to friends": 64% agree

Discovery Channels in Germany:
- Instagram / TikTok: 44%
- Recommended by friend: 33%
- In-store (dm-drogerie markt / REWE): 29%
- Fitness club or gym vending: 18%

Key Consumer Verbatims:
- "Günstiger als Red Bull, schmeckt genauso gut. Trinke ich jeden Morgen vor dem Sport."
  ("Cheaper than Red Bull, tastes just as good. I drink it every morning before sport.")
- "Das Tropical Zero ist überraschend lecker. Ich hatte keine hohen Erwartungen."
  ("The Tropical Zero is surprisingly tasty. I had no high expectations.")
- "Ich mag dass es nicht so viel Zucker hat wie Monster. Der Tropical Zero ist mein Favourit."
  ("I like that it doesn't have as much sugar as Monster. The Tropical Zero is my favourite.")
- "Man sieht es überall auf Instagram. Bin froh dass es bei dm erhältlich ist."
  ("You see it everywhere on Instagram. Glad it's available at dm.")

Germany Energy Drink Market Insights:
- German energy drink market grew 14% in 2025. BoltEnergy gained 4pp market share, now
  at 8% value share (Red Bull: 49%, Monster: 22%, Own-label: 11%, other: 10%).
- German regulatory scrutiny of energy drinks increasing: under-16s now legally restricted
  from purchasing drinks with >150mg/L caffeine. BoltEnergy's 80mg/250ml is below the
  threshold and positioned as responsible.
- Gym and fitness channel is the #1 trial channel for new energy drink entrants in Germany.
  Hartwell's gym partnership programme with FitX, McFIT and Holmes Place driving BoltEnergy trial.
""", {"type": "sentiment_survey", "region": "Germany", "brand": "BoltEnergy", "category": "Beverages", "period": "2025", "year": 2025}),

    ("sentiment_australia_household_personal_care_2025", """
Consumer Sentiment Survey — Australia, Household & Personal Care, 2025

Survey Date: April 2025 | Sample Size: 1,301 consumers | Region: Australia
(Sydney, Melbourne, Brisbane, Perth, Adelaide)

CleanBurst Brand Perception:
- Overall satisfaction: 7.7/10
- "Gets clothes clean effectively": 84% agree
- "Good price versus Omo or Radiant": 78% agree
- "I'd recommend it to someone looking to save on laundry costs": 71% agree

GlowDerm Brand Perception:
- Overall satisfaction: 8.5/10
- "Essential for sun protection in Australian conditions": 91% agree
- "Best moisturiser with SPF I've found at this price": 84% agree
- "I've told friends about it": 73% agree

Key Consumer Verbatims — CleanBurst:
- "I switched from Radiant to CleanBurst capsules six months ago. No difference in wash
  quality and I save about $8 per shop."
- "Coles always stocks it and it's on special regularly. Perfect for a large family."
- "Wish it had a better environmental story — that matters to me more than it used to."

Key Consumer Verbatims — GlowDerm:
- "In Australia if you're not wearing SPF every day you're mad. GlowDerm is the most
  affordable quality option I've found."
- "Summer recovery for my skin after months of sun — GlowDerm is a lifesaver."
- "My dermatologist actually asked what moisturiser I was using. When I said GlowDerm
  she said it's a really underrated product."

Australia Category Insights:
- SPF daily moisturiser is essentially a health essential in Australia: 94% of surveyed
  Australian women and 71% of men use a daily SPF product. GlowDerm's penetration
  opportunity is enormous given very high category engagement.
- Skin cancer awareness in Australia among highest globally — driving a "no SPF no leave
  the house" attitude particularly in Queensland and Western Australia.
- Laundry eco-concern growing: 63% of Australian consumers say environmental impact now
  influences detergent choice (up 18pp vs 2023).
""", {"type": "sentiment_survey", "region": "Australia", "category": "Household & Personal Care", "period": "2025", "year": 2025}),

    ("sentiment_australia_tendercare_2025", """
Consumer Sentiment Survey — Australia, TenderCare Baby Products, 2025

Survey Date: September 2025 | Sample Size: 923 consumers | Region: Australia
(Sydney, Melbourne, Brisbane, Perth, Adelaide)
Target Demographic: Australian parents with children under 3

TenderCare Brand Perception:
- Overall satisfaction: 8.6/10
- "Gentle on my baby's sensitive skin": 90% agree
- "I trust TenderCare for my baby": 87% agree
- "Worth paying more than Aldi's own nappies": 74% agree
- NPS: +62

Key Consumer Verbatims:
- "I bought TenderCare after my sister in the UK raved about them. She was right — they're excellent."
- "My baby has eczema. TenderCare wipes are the only fragrance-free ones that don't flare it up."
- "Chemist Warehouse always has them in stock and the price is competitive. Love it."
- "The nappies are incredible. Zero leaks overnight. That is everything to a tired parent."
- "British baby brands are trusted here. TenderCare has a great reputation among my mum's group."

Channel Insights:
- Chemist Warehouse accounts for 52% of TenderCare AU purchases — pharmacy channel
  dominates Australian baby care in a way similar to UK Boots.
- 41% of Australian TenderCare buyers were first introduced to the brand by a UK-born friend
  or family member — word-of-mouth from UK diaspora is a significant free acquisition channel.
- Online (Amazon AU, direct): 22% of purchases; growing fast as subscription repeat-buy
  behaviour increases among Australian parents.

Australian Baby Care Market:
- Pampers #1 (41%), Huggies #2 (27%), TenderCare #3 (16%, up from 9% in 2024).
- TenderCare gained 7pp share in Australia in FY2025 — the strongest market share gain
  of any Hartwell brand in any market globally.
""", {"type": "sentiment_survey", "region": "Australia", "brand": "TenderCare", "category": "Baby & Child", "period": "2025", "year": 2025}),

    ("sentiment_uk_cleanBurst_q2_2025", """
Consumer Sentiment Survey — UK, CleanBurst Laundry, Q2 2025

Survey Date: May 2025 | Sample Size: 1,814 consumers | Region: UK (National)
Target Demographic: Primary household laundry purchasers

CleanBurst Brand Perception:
- Overall satisfaction: 7.6/10
- "Does a great job on everyday wash loads": 81% agree
- "Best value laundry brand in the supermarket": 72% agree
- "I trust CleanBurst to keep clothes looking good": 74% agree
- "I am concerned about the environmental impact of my detergent": 58% agree

Key Consumer Verbatims:
- "I switched from Persil to CleanBurst two years ago when money got tight. Honestly
  the wash quality is the same and I save £4 a shop."
- "The capsules are brilliant. I put one in and go. No measuring, no mess."
- "I'd love a CleanBurst eco version. I feel a bit guilty using it given the environmental stuff."
- "My mum used CleanBurst, I use CleanBurst. It's just the family detergent."
- "The Bio Powder is excellent for a tough wash. The kids' sports kit comes out spotless."

UK Laundry Market Position:
- CleanBurst is the #2 value laundry brand by unit share: Persil (24%), CleanBurst (18%),
  Ariel (17%), Surf (12%), Aldi/Lidl own-label (16%), other (13%).
- Capsule format: CleanBurst Capsules are the fastest-growing format in its segment,
  up 22% unit volume YoY in Q2 FY2025.

Eco Refill Concept Validation:
- "I would purchase a CleanBurst Eco Refill Sachet (concentrated, home-diluted, less plastic)
  if it saved me money versus the standard pack": 71% agree.
- Willingness to pay: 54% would pay up to 10% more for the eco refill; 17% up to 20% more.
- Strong consumer validation for the 2026 eco refill launch pipeline project.
""", {"type": "sentiment_survey", "region": "UK", "brand": "CleanBurst", "category": "Household", "period": "Q2 2025", "year": 2025}),

    ("sentiment_global_brand_awareness_tracker_2025", """
Hartwell Consumer Brands — Global Brand Awareness Tracker 2025

Survey Date: Q2 2025 | Sample Size: 11,400 consumers across 5 markets
Methodology: Unaided and aided brand awareness study; annual tracker

Unaided Brand Awareness by Market (%):

Brand           UK    US    France  Germany  Australia
Ridge & Crisp   71    34    29      18        41
Velvet          68    28    52      47        39
FizzUp          54    22    31      19        28
BoltEnergy      61    34    28      35        49
Chewy Bites     63    19    12      9         31
CleanBurst      58    16    21      34        27
TenderCare      72    29    18      41        55
GlowDerm        44    31    48      39        38
PawFeast        49    17    11      8         44
Silkwave        41    9     16      12        22

Key Observations:
- TenderCare has the highest unaided awareness in UK (72%) and Australia (55%), driven by
  strong pharmacy presence and word-of-mouth among new parent communities.
- Velvet has strong awareness in France (52%) and Germany (47%), underpinned by consistent
  gifting occasion presence at Carrefour and REWE/Edeka year-round.
- BoltEnergy showing fastest awareness growth: +23pp in UK, +15pp in US, +21pp in Australia
  vs Q2 2024, all driven by social media/TikTok organic reach.
- Chewy Bites and PawFeast have very low awareness in France and Germany — clear opportunity
  for distribution expansion if commercial partnerships can be established.
- GlowDerm growing strongly in France (48%) and Germany (39%), driven by pharmacy channel.

Aided Brand Awareness (% who recognise brand when shown): All brands above 80% in home market.
Lowest aided awareness: PawFeast Germany (34%), Chewy Bites Germany (28%).
""", {"type": "sentiment_survey", "scope": "global", "category": "Brand Awareness", "period": "Q2 2025", "year": 2025}),

    ("sentiment_uk_silkwave_personal_care_2025", """
Consumer Sentiment Survey — UK, Silkwave Hair Care, 2025

Survey Date: October 2025 | Sample Size: 1,445 consumers | Region: UK (National)
Target Demographic: Adults 18–55 who regularly purchase shampoo and conditioner

Silkwave Brand Perception:
- Overall satisfaction: 7.4/10
- "My hair feels noticeably better after using Silkwave": 64% agree
- "Good value for the quality": 77% agree
- "My regular go-to hair care brand": 36% agree
- "I'd switch for something cheaper": 41% (moderate loyalty risk)

Key Consumer Verbatims:
- "Silkwave is my standard. I've been buying it for years without thinking about it."
- "The conditioner is a bit thin but after using it my hair is definitely softer."
- "Bought it on promotion at Boots and just stuck with it. Reasonable results, reasonable price."
- "I'd like a curl-specific formula. Nothing in the range works perfectly for curly hair."
- "The fragrance is lovely — not too strong but really pleasant. That keeps me coming back."

Hair Care Purchase Drivers (UK):
1. Price/value (61%)
2. Familiar trusted brand (54%)
3. Suitable for hair type (49%)
4. Pleasant fragrance (42%)
5. Recommended by someone (31%)
6. Eco/natural credentials (28%)

Category Trends:
- "Hair type specific" formulations are the fastest-growing segment in UK hair care:
  shampoos for curly, coloured, fine and scalp-sensitive hair all growing >15% YoY.
  Silkwave's current "all hair types" positioning may be limiting in this segmenting market.
- 44% of UK hair care buyers now prefer products with "natural" or "sulphate-free" claims.
  Silkwave's current formula contains sulphates — 38% of consumers say this concerns them.
- Refillable hair care showing early traction: 29% say they'd switch to Silkwave if it
  offered a 1L refill pouch at lower price per wash.
""", {"type": "sentiment_survey", "region": "UK", "brand": "Silkwave", "category": "Personal Care", "period": "2025", "year": 2025}),

    ("sentiment_us_ridge_crisp_premium_snacks_2025", """
Consumer Sentiment Survey — US (National), Ridge & Crisp Premium Snack Positioning, 2025

Survey Date: November 2025 | Sample Size: 2,067 consumers | Region: United States (National)
Target Demographic: Adults 21–55, premium snack purchasers (spending >$4 per snack bag)

Ridge & Crisp Brand Perception among US Premium Snack Buyers:
- Overall satisfaction: 8.1/10
- "Tastes like a proper British crisp — unique vs American chips": 82% agree
- "Worth paying more than Lay's or Pringles": 69% agree
- "I buy it as a premium treat for myself": 64% agree
- "I've introduced a friend or colleague to Ridge & Crisp": 51% agree
- "I'd be happy if my local store stocked more flavours": 77% agree

Key Consumer Verbatims:
- "Ridge & Crisp Sweet Chilli is genuinely one of the best snacks I've ever eaten. I get it
  at Whole Foods every week."
- "The BBQ flavour is more complex and less chemical-tasting than American BBQ chips."
- "I serve them at dinner parties and people always ask where I got them. That's the test."
- "More flavours please — I'd love a cheese & onion or prawn cocktail option."
- "The Baked version launched this year and it's excellent — lighter but still satisfying."

Ridge & Crisp Baked Launch Reception (Q3 2025):
- Trial rate among existing Ridge & Crisp buyers: 67%
- Satisfaction with Baked: 8.3/10
- "I would make Baked my regular over Original": 39% of triallists
- "Baked is what I needed to feel better about snacking": 58% of triallists

US Premium Snack Market Context:
- Premium crisps/chips segment (>$4 retail) growing at 19% CAGR in US.
- British and European snack brands growing fastest in the segment; "imported" is
  increasingly a positive quality signal for US premium snack buyers.
- Distribution opportunity: 44% of interested consumers can only find Ridge & Crisp at
  specialty/natural retailers. Walmart and Target distribution has significantly improved
  accessibility but grocery chain expansion (Kroger, Publix) remains an opportunity.
""", {"type": "sentiment_survey", "region": "US", "brand": "Ridge & Crisp", "category": "Snacks", "period": "2025", "year": 2025}),

    ("sentiment_global_innovation_needs_2025", """
Hartwell Consumer Brands — Global Consumer Unmet Needs & Innovation Opportunities Survey 2025

Survey Date: Q4 2025 | Sample Size: 8,900 consumers across UK, US, France, Germany, Australia
Conducted by: Kantar for Hartwell Consumer Brands R&D and Innovation Team

Top Unmet Needs Expressed by Consumers Across All Markets:

1. Protein-enriched snack bars (Chewy Bites Protein)
   - 61% of 18–40s say they want more protein in their everyday snacks.
   - Highest in US (72%) and Australia (68%). Strong validation for 2026 pipeline item.

2. GlowDerm Night Cream
   - 76% of GlowDerm daily users say they would purchase a matching night cream.
   - France and West US show highest demand. Critical 2026 pipeline item.

3. TenderCare Pull-Up Training Nappies
   - 58% of parents with 18–30 month toddlers say the lack of pull-up format in TenderCare
     forces them to switch brands during toilet training. High retention opportunity.

4. CleanBurst Eco/Concentrate Refill
   - 67% of CleanBurst users across all markets want a more eco-friendly format.
   - Germany (81%) and Australia (73%) show highest urgency. 2026 pipeline item validated.

5. Ridge & Crisp New Flavours (Cheese & Onion, Salt & Vinegar, Prawn Cocktail)
   - 68% of US and Australian Ridge & Crisp buyers want classic British flavour variants.
   - UK consumers: Salt & Vinegar most requested (currently not in the range).

6. Velvet Vegan / Dairy-Free Chocolate
   - 44% of 18–35s in UK, France and Germany say they would purchase Velvet if it
     had a certified vegan variant. Velvet Vegan Dark 72% (Q4 2025 launch) directly addresses this.

7. PawFeast Grain-Free Dry Dog Food (Large Bag)
   - 53% of PawFeast dog food buyers say current 1kg bag is too small; 71% would buy
     a 3kg or 5kg format. Significant packaging/format gap to address.

8. FizzUp Sparkling Flavoured Water
   - 49% of FizzUp buyers across all markets say they want a premium sparkling water variant.
   - Would directly compete with Bubly, Perrier and Schweppes in a fast-growing segment.

Innovation Pipeline Alignment Score:
- 7 of 8 top unmet needs directly correspond to confirmed Hartwell pipeline projects.
  Only the Ridge & Crisp flavour extensions are not yet on the formal roadmap.
""", {"type": "sentiment_survey", "scope": "global", "category": "Innovation & Unmet Needs", "period": "Q4 2025", "year": 2025}),

]


def seed_documents(reset: bool = False) -> None:
    collection = get_collection()

    if reset:
        print(f"Deleting {collection.count()} existing documents…")
        existing = collection.get()
        if existing["ids"]:
            collection.delete(ids=existing["ids"])
        print("Collection cleared.")

    existing_ids = set(collection.get()["ids"])
    to_add = [(doc_id, content, meta) for doc_id, content, meta in DOCUMENTS if doc_id not in existing_ids]

    if not to_add:
        print(f"All {len(DOCUMENTS)} documents already indexed — skipping.  Pass --reset to re-seed.")
        return

    print(f"Indexing {len(to_add)} documents into '{collection.name}'…")
    for i, (doc_id, content, meta) in enumerate(to_add, 1):
        collection.upsert(
            ids=[doc_id],
            documents=[content.strip()],
            metadatas=[meta],
        )
        print(f"  [{i:02d}/{len(to_add)}] {doc_id}")

    print(f"\nDone. Collection now contains {collection.count()} documents.")


if __name__ == "__main__":
    seed_documents(reset="--reset" in sys.argv)
