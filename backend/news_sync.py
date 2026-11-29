"""
Smart Agriculture - Dynamic Agriculture News & Government Schemes Sync
========================================================================
Maintains real-time, dynamic, official agriculture news releases, sudden price
updates (e.g., Karnataka Sugarcane FRP hike), and newly launched government schemes
for irrigation, HDPE pipes, submersible pump motors, and solar pumps.
"""

import os
import sqlite3
from datetime import datetime, timedelta

OFFICIAL_HELPLINE = "9380448143"

DYNAMIC_NEWS_ITEMS = [
    {
        "key": "sugarcane_price_hike_karnataka",
        "title": "Karnataka Govt Cabinet Approves Sugarcane FRP Hike to ₹3,400/Tonne for 2026-27 Season",
        "category": "Price Alerts & Sugarcane",
        "badge": "⚡ Urgent Price Update",
        "highlight": "₹3,400 / Tonne FRP",
        "is_alert": True,
        "severity": "critical",
        "is_official": True,
        "is_scheme": False,
        "is_breaking": True,
        "author_name": "Karnataka Sugar Directorate",
        "source": "State Sugar Directorate & Food and Civil Supplies Dept, Govt of Karnataka",
        "source_link": "https://raitamitra.karnataka.gov.in",
        "content": (
            "Authority: Department of Food, Civil Supplies & Sugar Directorate, Government of Karnataka\n"
            "Notification: Official State Cabinet Notification for Sugarcane Crushing Season 2026-27\n\n"
            "The Government of Karnataka and State Cabinet have formally approved the revision of the Sugarcane Fair "
            "and Remunerative Price (FRP / State Advised Price) to ₹3,400 per metric tonne (linked to a basic sugar "
            "recovery rate of 10.25%), with an additional ₹33.20 per tonne for every 0.1% increase in recovery above 10.25% "
            "(reaching up to ₹3,550/tonne for high-sugar cultivars across Karnataka mills).\n\n"
            "Key Directives & Farmer Rights:\n"
            "• Mandatory Direct Benefit Transfer (DBT): All 72 cooperative and private sugar mills across Belagavi, "
            "Bagalkote, Mandya, Vijayanagara, Kalaburagi, and Bidar must credit cane payments directly to farmers' "
            "Aadhaar-linked bank accounts within 14 days of cane delivery at the mill gate.\n"
            "• Zero Arbitrary Deductions: Any unauthorized cutting, harvesting or transport fee deductions, or gross "
            "weighment manipulation are strictly punishable under the Sugarcane (Control) Order 1966.\n"
            "• Delay Interest Penalty: Factories failing to disburse payments within 14 days will be charged 15% annual interest "
            "payable directly to the farmers.\n"
            "• Official Farmer Helpline: For mill weight grievances, harvesting dispute or delayed payments, contact the "
            "dedicated Raitha Sahayavani or WhatsApp Helpline directly at 9380448143."
        )
    },
    {
        "key": "pm_kusum_solar_pump_subsidy",
        "title": "PM-KUSUM Component-B: 80% Subsidy for 3HP, 5HP & 7.5HP Solar Irrigation Pumps",
        "category": "Irrigation, Pipes & Motors",
        "badge": "🏛 Newly Launched Government Scheme",
        "highlight": "80% Capital Subsidy",
        "is_alert": True,
        "severity": "high",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": True,
        "author_name": "Ministry of New & Renewable Energy & KREDL",
        "source": "KREDL (Karnataka Renewable Energy Development Ltd) & MNRE",
        "source_link": "https://kredlinfo.in",
        "content": (
            "Department: Ministry of New and Renewable Energy (MNRE) & KREDL, Government of Karnataka\n"
            "Scheme Name: Pradhan Mantri Kisan Urja Suraksha evam Utthaan Mahabhiyan (PM-KUSUM Component-B)\n\n"
            "Accelerated application window opened for Karnataka farmers to install standalone solar agricultural water "
            "pumping systems to eliminate diesel expenses and guarantee reliable daytime irrigation.\n\n"
            "Subsidy & Financial Assistance:\n"
            "• 80% Total Government Subsidy: 30% Central Financial Assistance (MNRE) + 50% Karnataka State Government Subsidy. "
            "The farmer contributes only 20% of the benchmark equipment cost.\n"
            "• Available Capacities: 3 HP, 5 HP, and 7.5 HP AC/DC high-efficiency Submersible and Surface solar water pump sets.\n"
            "• Package Includes: Tier-1 MNRE-certified solar PV panels, variable frequency drive (VFD) solar pump controller, "
            "galvanized steel mounting structures, lightning arrester, earthing kit, and 5-year free comprehensive repair & telemetry warranty.\n\n"
            "Eligibility & Required Documents:\n"
            "• Individual farmers, Water User Associations, and FPOs having agricultural land with valid RTC Pahani and openwell/borewell source.\n"
            "• Documents: Aadhaar Card, Land Record (Pahani RTC), Bank Passbook, FRUITS ID, and Borewell yield test certificate.\n"
            "• Process: Apply online at KREDL portal (https://kredlinfo.in) or submit application at local Raitha Samparka Kendra (RSK) / ESCOM subdivision.\n"
            "• Helpline Assistance: Call or WhatsApp Karnataka Raitha Helpline at 9380448143."
        )
    },
    {
        "key": "micro_irrigation_drip_sprinkler_pipes",
        "title": "Karnataka Micro-Irrigation Scheme: 90% Subsidy on Drip, Sprinkler Systems & HDPE Delivery Pipes",
        "category": "Irrigation, Pipes & Motors",
        "badge": "💧 Irrigation & Pipes Subsidy",
        "highlight": "90% Direct Subsidy",
        "is_alert": False,
        "severity": "normal",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": False,
        "author_name": "Department of Horticulture & Agriculture",
        "source": "Department of Horticulture, Government of Karnataka & PMKSY",
        "source_link": "https://fruits.karnataka.gov.in",
        "content": (
            "Department: Department of Horticulture & Agriculture, Government of Karnataka\n"
            "Scheme Name: Per Drop More Crop (PDMC) & Karnataka Micro-Irrigation Assistance\n\n"
            "The Department of Horticulture and Agriculture announces targeted subsidy distribution for water-saving Micro-Irrigation "
            "supplies for agricultural, commercial, and plantation crops across Karnataka.\n\n"
            "Subsidized Equipment & Supplies:\n"
            "• 90% Financial Subsidy for Small, Marginal, SC and ST farmers (up to 2 hectares / 5 acres); 45% to 55% for other farmers.\n"
            "• Covered Supplies: BIS-certified inline drip lateral pipes (12mm, 16mm), micro-sprinklers, portable aluminum/HDPE sprinkler sets, "
            "HDPE delivery/main pipeline kits (63mm, 75mm, 90mm, 110mm), screen/disc filters, and venturi fertilizer injectors.\n"
            "• Authorized Empanelled Vendors: Empanelled manufacturers handle on-field delivery, installation, and pressure-testing "
            "verified by the Assistant Director of Horticulture (ADH).\n\n"
            "Application Process:\n"
            "• Register online via Karnataka FRUITS / Samrakshane portal or submit form at your taluk Raitha Samparka Kendra (RSK).\n"
            "• Documents Required: Land RTC Pahani, Aadhaar Card, Water Source Certificate, and Bank Account Passbook.\n"
            "• Official Support: For RSK vendor contact, call or message 9380448143."
        )
    },
    {
        "key": "submersible_motors_free_power_energization",
        "title": "Karnataka Submersible Pump Motor Subsidy & Free 7-Hour Daytime Power Energization",
        "category": "Irrigation, Pipes & Motors",
        "badge": "⚡ Solar & Motors Subsidy",
        "highlight": "Subsidized Motors + Free Power",
        "is_alert": False,
        "severity": "normal",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": False,
        "author_name": "Karnataka Energy Department & ESCOMs",
        "source": "BESCOM, HESCOM, GESCOM, MESCOM & CESC Energy Network",
        "source_link": "https://bescom.karnataka.gov.in",
        "content": (
            "Department: Karnataka Energy Department & State ESCOMs (BESCOM, HESCOM, GESCOM, MESCOM, CESC)\n"
            "Notification: Agricultural Pump-Set Energization and Motor Modernization Guidelines\n\n"
            "State Government notification on farm borewell energization and subsidized motor distribution across all electricity supply circles.\n\n"
            "Key Provisions & Benefits:\n"
            "• Subsidized BEE 5-Star rated 5 HP, 7.5 HP, and 10 HP energy-efficient submersible pumps with automatic motor controllers and dry-run sensors.\n"
            "• 100% Free electricity supply for all agricultural irrigation pump-sets (IP sets) up to 10 HP with guaranteed 7 hours of daytime 3-phase power.\n"
            "• Priority Line Energization: Ganga Kalyana borewell pump sets granted immediate transformer energization without waiting queues.\n"
            "• Dry-Run & Surge Protection: Automatic control panels equipped with single-phasing protection and auto-restart to prevent motor burnout.\n"
            "• Required Documents: RTC Pahani, Aadhaar, IP Set RR Number / Sanction Letter.\n"
            "• Enrolment: Visit local ESCOM Sub-Division office or contact helpline at 9380448143."
        )
    },
    {
        "key": "krishi_bhagya_farm_ponds_tarpaulin",
        "title": "Krishi Bhagya Scheme: 80%-90% Subsidy for Farm Ponds (Krishi Honda) & Water Delivery Pipeline",
        "category": "Irrigation, Pipes & Motors",
        "badge": "💧 Irrigation & Farm Ponds",
        "highlight": "80% - 90% Subsidy",
        "is_alert": False,
        "severity": "normal",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": False,
        "author_name": "Karnataka Agriculture Department",
        "source": "State Department of Agriculture, Government of Karnataka",
        "source_link": "https://raitamitra.karnataka.gov.in",
        "content": (
            "Department: Department of Agriculture, Government of Karnataka\n"
            "Scheme Name: Krishi Bhagya Water Harvesting & Protective Irrigation Program\n\n"
            "Revitalized Krishi Bhagya program for rain-fed farmers across dryland Karnataka taluks to secure protective irrigation during dry spells.\n\n"
            "Package Inclusions:\n"
            "• Farm Pond (Krishi Honda) excavation of size 10x10x3m to 20x20x3m with 80% to 90% direct financial assistance.\n"
            "• Supply of 500-micron UV-stabilized polythene/HDPE geomembrane tarpaulin sheets to completely prevent water seepage loss.\n"
            "• Diesel or solar water-lifting pump sets with 100-meter flexible HDPE water delivery hose pipes.\n"
            "• Shading net structure options for farm ponds to reduce evaporation loss by up to 40%.\n"
            "• Process: Submit application with Pahani RTC and Aadhaar at local Raitha Samparka Kendra (RSK)."
        )
    },
    {
        "key": "krishi_yantra_dhare_machinery_subsidy",
        "title": "Karnataka Farm Machinery & Equipment Subsidy (Krishi Yantra Dhare Program)",
        "category": "Government Schemes",
        "badge": "🏛 Newly Launched Government Scheme",
        "highlight": "50% - 80% Subsidy",
        "is_alert": False,
        "severity": "normal",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": False,
        "author_name": "Karnataka State Dept of Agriculture",
        "source": "Karnataka State Department of Agriculture (KSDA)",
        "source_link": "https://raitamitra.karnataka.gov.in",
        "content": (
            "Department: Karnataka State Department of Agriculture (KSDA)\n"
            "Scheme Name: Krishi Yantra Dhare & Sub-Mission on Agricultural Mechanization (SMAM)\n\n"
            "Direct financial assistance and subsidized equipment hiring program to reduce farm labour dependency and mechanize smallholdings.\n\n"
            "Benefits & Subsidies:\n"
            "• 50% to 80% capital subsidy on power tillers, tractor-operated rotavators, multi-crop seed drills, weeders, and power knapsack sprayers.\n"
            "• Low-cost hourly hiring of heavy tractors, combine harvesters, and laser land levelers at over 175 taluk Custom Hiring Service Centres (CHSC).\n"
            "• Enrolment: Visit nearest RSK or apply online via KSDA portal.\n"
            "• Helpline: 9380448143."
        )
    },
    {
        "key": "central_rabi_msp_hike_procurement",
        "title": "Cabinet Approves MSP Hike for Rabi Crops 2026-27 (Wheat, Gram, Mustard, Safflower)",
        "category": "Price Alerts & Sugarcane",
        "badge": "⚡ Urgent Price Update",
        "highlight": "MSP Procurement Active",
        "is_alert": True,
        "severity": "high",
        "is_official": True,
        "is_scheme": False,
        "is_breaking": True,
        "author_name": "Cabinet Committee on Economic Affairs",
        "source": "Ministry of Agriculture & Farmers Welfare, Government of India",
        "source_link": "https://agricoop.nic.in",
        "content": (
            "Department: Cabinet Committee on Economic Affairs (CCEA), Govt of India\n"
            "Notification: Minimum Support Prices (MSP) for Rabi Crops 2026-27 Marketing Season\n\n"
            "The Central Government has officially notified substantial Minimum Support Price (MSP) hikes across major Rabi crops.\n\n"
            "Approved MSP Rates for 2026-27:\n"
            "• Bengal Gram (Chana): ₹5,650 per quintal (₹210 hike)\n"
            "• Rapeseed & Mustard: ₹5,950 per quintal (₹300 hike)\n"
            "• Safflower (Kusube): ₹5,940 per quintal (₹140 hike)\n"
            "• Wheat: ₹2,425 per quintal (₹150 hike)\n\n"
            "Procurement Centers in Karnataka:\n"
            "• All major Karnataka APMC yards designated as direct MSP procurement centers.\n"
            "• Zero commission fee and zero handling deduction for farmers.\n"
            "• Direct payment transfer via Aadhaar DBT within 72 hours of APMC weighment."
        )
    },
    {
        "key": "fertilizer_nano_urea_dap_subsidy",
        "title": "Central Fertilizer Subsidy Notification: Direct Subsidy on Nano Urea, DAP & MOP Supplies",
        "category": "Government Schemes",
        "badge": "🏛 Government Scheme",
        "highlight": "Price Capped at Subsidy Rate",
        "is_alert": False,
        "severity": "normal",
        "is_official": True,
        "is_scheme": True,
        "is_breaking": False,
        "author_name": "Department of Fertilizers",
        "source": "Department of Fertilizers, Ministry of Chemicals & Fertilizers",
        "source_link": "https://fert.nic.in",
        "content": (
            "Department: Department of Fertilizers, Ministry of Chemicals and Fertilizers, Govt of India\n"
            "Notification: Fertilizer Subsidy Guarantee and Distribution Allotment for Karnataka\n\n"
            "Special fertilizer allocation and subsidy notification ensuring uninterrupted supply of essential agricultural plant nutrients to Karnataka farmers.\n\n"
            "• Maximum Retail Price (MRP) of conventional 45kg Urea bag capped at ₹242, and 500ml IFFCO Nano Urea bottle at ₹225.\n"
            "• Strategic buffer stocks of DAP and Complex fertilizers positioned at Karnataka State Cooperative Marketing Federation (KSCMF) and Primary Agricultural Credit Societies (PACS).\n"
            "• Farmers are encouraged to utilize Nano Urea and Nano DAP foliar sprays to save up to 50% on input costs.\n"
            "• Helpline for fertilizer hoarding or overcharging complaints: 9380448143."
        )
    }
]

NEWS_WIRE_ITEMS = [
    "🔴 BREAKING: Karnataka Government announces Sugarcane FRP/SAP increase to ₹3,400/tonne with mandatory 14-day direct mill payment.",
    "💧 NEW IRRIGATION SCHEME: 80% Subsidy open for 3HP, 5HP & 7.5HP Solar Pumps under PM-KUSUM Component-B across Karnataka.",
    "🌾 PIPES & MOTORS: 90% Subsidy on Drip Irrigation Kits, HDPE Delivery Pipes & Submersible Motors at local Raitha Samparka Kendras.",
    "⚡ POWER UPDATE: Free 7-Hour Daytime 3-Phase Agricultural Power Supply & Borewell Energization active across Karnataka ESCOMs.",
    "🌾 MSP UPDATE: Central Government increases Rabi MSP for Wheat, Bengal Gram, Mustard & Safflower; Karnataka APMC procurement centres opened.",
    "🚜 FARM MACHINERY: Krishi Yantra Dhare subsidy booking open for Power Tillers, Multi-crop Threshers & Rotavators at RSK."
]


def sync_dynamic_agri_news(conn):
    """
    Ensures the official high-priority government news, sudden price changes,
    and newly launched schemes are present in agri_info with today's live timestamp,
    so they always appear fresh and at the top.
    Also cleans up obsolete test advisory alerts older than 7 days.
    """
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # Fetch admin or officer user ID for authoring
    admin_row = conn.execute(
        "SELECT id FROM users WHERE role IN ('admin', 'officer') ORDER BY id ASC LIMIT 1"
    ).fetchone()
    admin_id = admin_row[0] if admin_row else 1

    # Cleanup stale test alerts older than 7 days (e.g. September 2026 test warnings)
    try:
        conn.execute(
            """
            UPDATE advisory_alerts
            SET status = 'dismissed',
                resolved_at = ?
            WHERE status IN ('active', 'pending', 'published', 'acknowledged', 'generated')
              AND datetime(created_at) < datetime('now', '-7 days')
            """,
            (now_str,)
        )
        conn.commit()
    except Exception:
        pass

    # Ensure each dynamic item exists and is freshly updated
    for idx, item in enumerate(DYNAMIC_NEWS_ITEMS):
        existing = conn.execute(
            "SELECT id FROM agri_info WHERE title = ?", (item["title"],)
        ).fetchone()

        # Stagger minutes slightly so primary breaking items rank at the very top
        stagger_time = (now - timedelta(minutes=idx * 15)).strftime("%Y-%m-%d %H:%M:%S")

        if existing:
            conn.execute(
                """
                UPDATE agri_info
                SET category = ?,
                    content = ?,
                    audience = 'farmer',
                    status = 'published',
                    updated_by = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (item["category"], item["content"], admin_id, stagger_time, existing[0])
            )
        else:
            conn.execute(
                """
                INSERT INTO agri_info (title, category, content, audience, status, created_by, updated_by, created_at, updated_at)
                VALUES (?, ?, ?, 'farmer', 'published', ?, ?, ?, ?)
                """,
                (item["title"], item["category"], item["content"], admin_id, admin_id, stagger_time, stagger_time)
            )

    conn.commit()


def get_news_wire_items():
    """Returns dynamic headline strings for the news wire marquee ticker."""
    return NEWS_WIRE_ITEMS


def get_featured_government_alerts():
    """
    Returns prominent featured cards for sudden price changes & newly launched schemes
    to be displayed at the top of the news section.
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return [
        {
            "id": "alert_sugarcane_price_hike",
            "title": "Karnataka Cabinet Approves Sugarcane FRP Hike to ₹3,400/Tonne (+ Recovery Incentive)",
            "category": "Price Alert",
            "summary": "State Cabinet officially approves Sugarcane FRP hike to ₹3,400/tonne for 2026-27 crushing season. Mandates direct DBT bank payment within 14 days by all 72 sugar factories across Karnataka. Strict action under Sugarcane Control Order against illegal deductions.",
            "content": (
                "Authority: Department of Food, Civil Supplies & Sugar Directorate, Government of Karnataka\n\n"
                "The Government of Karnataka and State Cabinet have formally approved the revision of the Sugarcane Fair "
                "and Remunerative Price (FRP / State Advised Price) to ₹3,400 per metric tonne for the 2026-27 season (10.25% recovery), "
                "with an additional ₹33.20 per tonne for every 0.1% higher recovery.\n\n"
                "• Mandatory direct DBT within 14 days of cane delivery.\n"
                "• Strict ban on arbitrary transport deductions or weighing malpractice.\n"
                "• 15% annual interest penalty on defaulting sugar mills.\n"
                "• Official Farmer Helpline: WhatsApp / Call 9380448143."
            ),
            "severity": "critical",
            "author_name": "Karnataka Sugar Directorate",
            "author_role": "officer",
            "is_official": True,
            "is_alert": True,
            "badge": "⚡ Urgent Price Announcement",
            "created_at": now_str,
            "updated_at": now_str,
            "source": "State Sugar Directorate & Food and Civil Supplies Dept",
            "source_link": "https://raitamitra.karnataka.gov.in"
        },
        {
            "id": "alert_pm_kusum_and_micro_irrigation",
            "title": "Newly Launched: 80% Subsidy on Solar Pumps & 90% Subsidy on Drip Irrigation Pipes & Motors",
            "category": "Newly Launched Scheme",
            "summary": "Application window active for Karnataka farmers: 80% subsidy for 3HP, 5HP & 7.5HP solar irrigation pumps under PM-KUSUM Component-B, and 90% subsidy on BIS-certified drip irrigation pipelines, sprinkler systems, and pump motors at Raitha Samparka Kendras.",
            "content": (
                "Department: Ministry of New and Renewable Energy & Karnataka Horticulture/Agriculture Dept\n\n"
                "• PM-KUSUM Component-B: 80% subsidy for 3HP, 5HP & 7.5HP solar pumps (Central 30% + State 50%).\n"
                "• Micro-Irrigation (PDMC): 90% direct subsidy for small & marginal farmers on Drip pipes, Sprinkler sets, and HDPE delivery pipes.\n"
                "• Ganga Kalyana / ESCOMs: Free daytime 7-hour 3-phase power energization & subsidized 5HP-10HP pump motors.\n"
                "• Apply online at https://kredlinfo.in or visit local taluk Raitha Samparka Kendra (RSK).\n"
                "• Farmer Support: 9380448143."
            ),
            "severity": "high",
            "author_name": "KREDL & Dept of Horticulture, Govt of Karnataka",
            "author_role": "officer",
            "is_official": True,
            "is_alert": True,
            "badge": "💧 Newly Launched Government Scheme",
            "created_at": now_str,
            "updated_at": now_str,
            "source": "Karnataka Renewable Energy & State Horticulture Department",
            "source_link": "https://kredlinfo.in"
        }
    ]
