"""
Smart Agriculture - Government Schemes Seeder
===================================================
Seeds official verified Central & Karnataka State Government Agricultural Schemes
into the agri_info database table for the dynamic Government Schemes portal.
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_agri.db")

SCHEMES_SEED = [
    {
        "title": "Karnataka Bhoomi Scheme (Online Pahani RTC & Land Records Portal)",
        "category": "Bhoomi Land Records (RTC)",
        "content": (
            "Department: Revenue Department, Government of Karnataka\n"
            "Objective: Digitalization and online delivery of RTC Pahani land ownership records, revenue survey maps, mutation status tracking, and land title verification for Karnataka farmers.\n"
            "Eligibility: All agricultural land owners across 31 districts of Karnataka state.\n"
            "Benefits: Instant 24/7 access to digital Pahani RTC, online land mutation tracking, direct integration with FRUITS & PM-KISAN database, downloadable official revenue survey maps.\n"
            "Documents: Aadhaar Card, Land Survey / Hissa Number, Khata / Village Name.\n"
            "Process: Visit official Bhoomi portal, select District, Taluk, Hobli, Village and Survey Number to view and download digitally signed Pahani RTC.\n"
            "Portal: https://bhoomionline.karnataka.gov.in\n"
            "Deadline: Open 24/7 Year-Round\n"
            "State: Karnataka (India)"
        )
    },
    {
        "title": "Karnataka Raitha Siri Scheme (Millet Growers Cash Incentive)",
        "category": "Financial Subsidy",
        "content": (
            "Department: Department of Agriculture, Government of Karnataka\n"
            "Objective: Direct financial support to minor millet growers (Siri Dhanya - Ragi, Foxtail, Kodo, Little Millet) to promote sustainable millet cultivation across Karnataka.\n"
            "Eligibility: Farmers cultivating minor millets in Karnataka registered on the Kutumba / FRUITS portal.\n"
            "Benefits: Direct financial incentive of ₹10,000 per hectare transferred directly into farmer bank accounts via Direct Benefit Transfer (DBT).\n"
            "Documents: Bank Passbook, Aadhaar Card, Land Pahani RTC, FRUITS Registration ID.\n"
            "Process: Register land & crop details on Karnataka FRUITS portal; physical crop inspection & verification by local Raitha Samparka Kendra (RSK) Agriculture Extension Officer.\n"
            "Portal: https://fruits.karnataka.gov.in\n"
            "Deadline: Seasonal Kharif / Rabi Crop Window\n"
            "State: Karnataka (India)"
        )
    },
    {
        "title": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "category": "Financial Subsidy",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare, Government of India\n"
            "Objective: Direct income support to all landholding farmer families across India to supplement financial needs for agricultural inputs and domestic expenses.\n"
            "Eligibility: All landholding farmer families having cultivable land registered in their name.\n"
            "Benefits: Direct financial income support of ₹6,000 per year paid in three equal installments of ₹2,000 directly deposited into Aadhaar-linked bank accounts via DBT.\n"
            "Documents: Aadhaar Card, Land Ownership Pahani RTC, Bank Account Details, Mandatory e-KYC Verification.\n"
            "Process: Self-registration on official PM-KISAN portal or via Common Service Centre (CSC) with facial/OTP e-KYC verification.\n"
            "Portal: https://pmkisan.gov.in\n"
            "Deadline: Ongoing Year-Round Enrolment\n"
            "State: All India / Pan India"
        )
    },
    {
        "title": "Pradhan Mantri Fasal Bima Yojana (PMFBY Crop Insurance)",
        "category": "Crop Insurance",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare & Karnataka Agriculture Dept\n"
            "Objective: Comprehensive financial insurance cover against crop loss or damage due to non-preventable natural risks (drought, flood, unseasonal rain, pests & diseases).\n"
            "Eligibility: All farmers including tenant farmers and sharecroppers growing notified crops in notified areas.\n"
            "Benefits: Highly subsidized premium rates (1.5% for Rabi, 2.0% for Kharif, 5.0% for Commercial/Horticulture crops); full financial claim settlement directly deposited into bank account.\n"
            "Documents: Aadhaar Card, Pahani RTC / Land Proof, Bank Account Passbook, Sowing Certificate issued by RSK / Village Accountant.\n"
            "Process: Apply online through PMFBY portal, CSC centers, or participating commercial/cooperative bank branches prior to seasonal cutoff date.\n"
            "Portal: https://pmfby.gov.in\n"
            "Deadline: Notified Crop Season Cut-off Date\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Karnataka Krishi Bhagya Scheme (Farm Ponds & Water Harvesting)",
        "category": "Irrigation & Water",
        "content": (
            "Department: Department of Agriculture, Government of Karnataka\n"
            "Objective: Rainwater harvesting, construction of farm ponds (Krishi Houda), polyhouse installation, and micro-irrigation pump sets in rain-fed agricultural areas of Karnataka.\n"
            "Eligibility: Small and marginal farmers in rain-fed dryland agriculture districts of Karnataka.\n"
            "Benefits: Up to 80% to 90% financial subsidy for SC/ST farmers and 50% to 80% subsidy for general category farmers for constructing farm ponds, diesel/electric pump sets, and protective polythene lining.\n"
            "Documents: Aadhaar Card, Land Ownership RTC, Caste Certificate (if applicable), Bank Passbook.\n"
            "Process: Submit application at local Raitha Samparka Kendra (RSK) or apply online via Karnataka Agriculture Department portal.\n"
            "Portal: https://raitamitra.karnataka.gov.in\n"
            "Deadline: Annual Departmental Budget Allocation Window\n"
            "State: Karnataka (India)"
        )
    },
    {
        "title": "PM Krishi Sinchayee Yojana (PMKSY Drip & Sprinkler Subsidy)",
        "category": "Irrigation & Water",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare & Karnataka Horticulture Dept\n"
            "Objective: Per Drop More Crop initiative promoting micro-irrigation technologies (Drip and Sprinkler systems) to maximize farm water efficiency.\n"
            "Eligibility: Farmers owning cultivable agricultural land with an available irrigation water source.\n"
            "Benefits: 90% financial subsidy for Small & Marginal farmers and 75% subsidy for other farmers in Karnataka on BIS certified Drip and Sprinkler equipment.\n"
            "Documents: Aadhaar Card, Land Pahani RTC, Water/Electricity connection proof, Bank Details, Passport Photo.\n"
            "Process: Apply through Karnataka Horticulture Department online portal or visit office of Assistant Director of Horticulture (ADH).\n"
            "Portal: https://pmksy.gov.in\n"
            "Deadline: Open Seasonal Applications\n"
            "State: Karnataka & All India"
        )
    },
    {
        "title": "Sub-Mission on Agricultural Mechanization (SMAM Tractor & Farm Machinery)",
        "category": "Mechanization & Tractors",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare / Karnataka Agriculture Dept\n"
            "Objective: Promoting farm mechanization among small and marginal farmers by providing financial assistance for purchasing agricultural equipment and setting up Custom Hiring Centres (CHC).\n"
            "Eligibility: Individual Farmers, Custom Hiring Centres (CHC), Cooperative Societies, and Farmer Producer Organizations (FPOs).\n"
            "Benefits: 40% to 50% direct capital subsidy on agricultural machinery including tractors, rotavators, power tillers, reapers, combine harvesters, and seed drills.\n"
            "Documents: Aadhaar Card, Land Record Pahani RTC, Dealer Quotation, Bank Details.\n"
            "Process: Online registration on SMAM portal, select desired farm equipment, upload dealer quotation, and receive direct subsidy approval.\n"
            "Portal: https://agrimachinery.nic.in\n"
            "Deadline: Portal Window Registration\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Soil Health Card Scheme (National Nutrient Management)",
        "category": "Soil Health",
        "content": (
            "Department: Department of Agriculture & Cooperation, Government of India\n"
            "Objective: Assisting farmers to improve soil health and crop productivity through balanced, soil-test-based fertilizer application.\n"
            "Eligibility: All farm landholders across all agricultural states in India.\n"
            "Benefits: Free soil sample testing for 12 key parameters (N, P, K, S, Zn, Fe, Cu, Mn, Bo, pH, EC, OC); personalized Soil Health Card delivered every 2 years with exact fertilizer recommendations.\n"
            "Documents: Aadhaar Card, Survey / Pahani Number, Field GPS Location.\n"
            "Process: Soil samples collected from fields by RSK Extension Officers; test report card generated and distributed to farmers.\n"
            "Portal: https://soilhealth.dac.gov.in\n"
            "Deadline: Continuous Cycle Scheme\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Paramparagat Krishi Vikas Yojana (PKVY Organic Farming Cluster)",
        "category": "Organic Cluster",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare, Government of India\n"
            "Objective: Promotion of commercial organic farming through cluster adoption and Participatory Guarantee System (PGS) organic certification.\n"
            "Eligibility: Groups/clusters of 50 or more farmers having total 50 acres of contiguous land.\n"
            "Benefits: ₹50,000 per hectare financial assistance over 3 years; ₹31,000 provided directly to farmers for organic inputs (bio-fertilizers, neem cake, vermicompost, seeds).\n"
            "Documents: Aadhaar Card, Cluster Group Registration, Land Pahani RTC.\n"
            "Process: Cluster formation through Regional Executive Agency / State Agriculture Department; PGS India organic certification registration.\n"
            "Portal: https://pgsindia-ncof.gov.in\n"
            "Deadline: Cluster Project Cycles\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Karnataka Raitha Vidya Nidhi Scheme (Farmer Student Scholarship)",
        "category": "Farmer Student Scholarship",
        "content": (
            "Department: Department of Agriculture, Government of Karnataka\n"
            "Objective: Financial educational scholarship to children of farmers in Karnataka to encourage higher education in SSLC, PUC, ITI, Degree, Engineering, and Medical courses.\n"
            "Eligibility: Children of registered farmers in Karnataka having a valid FRUITS ID.\n"
            "Benefits: Annual scholarship ranging from ₹2,500 to ₹11,000 deposited directly into student bank account via Direct Benefit Transfer (DBT).\n"
            "Documents: Student Aadhaar Card, Farmer Parent's FRUITS ID, College Admission Receipt, Student Bank Account Details.\n"
            "Process: Apply online on Karnataka State Scholarship Portal (SSP) using student Aadhaar and parent FRUITS ID.\n"
            "Portal: https://ssp.postmatric.karnataka.gov.in\n"
            "Deadline: Academic Year Application Window\n"
            "State: Karnataka (India)"
        )
    },
    {
        "title": "Pradhan Mantri KUSUM Scheme (Solar Agriculture Pump Subsidy)",
        "category": "Solar & Energy",
        "content": (
            "Department: Ministry of New and Renewable Energy (MNRE) & Karnataka ESCOMs\n"
            "Objective: Providing standalone solar agricultural water pumps and solarization of existing grid-connected agriculture pumps for uninterrupted daytime irrigation power.\n"
            "Eligibility: Individual farmers, water user associations, and farmer cooperatives with agricultural land.\n"
            "Benefits: Up to 60% to 90% financial subsidy (30% Central Govt + 30% State Govt + 30% Bank Loan); ability to sell surplus solar power back to grid for steady additional income.\n"
            "Documents: Aadhaar Card, Land Ownership Pahani RTC, Bank Account Passbook, Electricity Connection ID.\n"
            "Process: Apply through official PM-KUSUM portal or Karnataka ESCOM online portal.\n"
            "Portal: https://pmkusum.mnre.gov.in\n"
            "Deadline: Open Target Window\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Kisan Credit Card (KCC Loan & 3% Interest Subvention Scheme)",
        "category": "Credit & Crop Loans",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare, NABARD & RBI\n"
            "Objective: Providing adequate and timely credit support from the banking system under a single window for crop cultivation, post-harvest expenses, and allied farming activities.\n"
            "Eligibility: All individual farmers, joint borrowers, tenant farmers, oral lessees, and sharecroppers.\n"
            "Benefits: Concessional short-term crop loan up to ₹3,00,000 at an effective interest rate of just 4% per annum (includes 3% prompt repayment subvention); collateral-free loan up to ₹1.6 Lakh.\n"
            "Documents: Aadhaar Card, Land Records Pahani RTC, Crop Pattern Declaration, Passport Photo.\n"
            "Process: Fill 1-page KCC form at any commercial, rural, or cooperative bank branch, or apply via PM-KISAN portal.\n"
            "Portal: https://pmkisan.gov.in/KCC.aspx\n"
            "Deadline: Open Year-Round\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Agriculture Infrastructure Fund (AIF Cold Storage & Warehousing Subsidy)",
        "category": "Infrastructure & Storage",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare, Government of India\n"
            "Objective: Medium-long term debt financing facility for investment in viable projects for post-harvest management infrastructure and community farming assets.\n"
            "Eligibility: Primary Agricultural Credit Societies (PACS), Farmers, FPOs, Agri-entrepreneurs, and Startups.\n"
            "Benefits: 3% interest subvention per annum on loans up to ₹2 Crores for up to 7 years; credit guarantee coverage under CGTMSE scheme.\n"
            "Documents: Aadhaar Card, Project Report, Land Ownership / Lease Document, Bank Account Details.\n"
            "Process: Online application on Agri Infra portal, project appraisal by participating bank, and automatic interest subvention credit.\n"
            "Portal: https://agriinfra.dac.gov.in\n"
            "Deadline: FY 2020-2032 Scheme Period\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "National Horticulture Mission (NHM Polyhouse & Greenhouse Subsidy)",
        "category": "Horticulture & Polyhouse",
        "content": (
            "Department: Department of Horticulture, Government of Karnataka & MIDH\n"
            "Objective: Encouraging climate-controlled high-value vegetable and flower cultivation under protected structures.\n"
            "Eligibility: Farmers owning cultivable agricultural land with reliable water source in Karnataka.\n"
            "Benefits: 50% to 75% financial capital subsidy on construction cost of naturally ventilated polyhouses, shade net houses, and high-tech greenhouses.\n"
            "Documents: Aadhaar Card, Pahani RTC, Land Survey Sketch, Bank Passbook.\n"
            "Process: Submit application at office of Senior Assistant Director of Horticulture (SADH) or via Karnataka Horticulture Portal.\n"
            "Portal: https://horticulture.karnataka.gov.in\n"
            "Deadline: Annual Departmental Target Allocation\n"
            "State: Karnataka (India)"
        )
    },
    {
        "title": "National Livestock Mission (NLM Dairy Farming & Breed Improvement Subsidy)",
        "category": "Livestock & Dairy",
        "content": (
            "Department: Department of Animal Husbandry & Dairying, Government of India\n"
            "Objective: Sustainable development of livestock sector, cattle breed enhancement, goat/sheep farming, and fodder processing units.\n"
            "Eligibility: Individual Farmers, FPOs, Section-8 Companies, Cooperatives, and SHGs.\n"
            "Benefits: 50% capital subsidy (up to ₹25 Lakhs to ₹50 Lakhs) directly provided for setting up breeding farms and fodder silage units.\n"
            "Documents: Aadhaar Card, Land Ownership / Lease Document, Project Proposal, Bank Passbook.\n"
            "Process: Apply online through NLM portal (Small SIDBI portal) with bank loan sanction letter.\n"
            "Portal: https://nlm.udyamimitra.in\n"
            "Deadline: Open Financial Year Window\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Pradhan Mantri Matsya Sampada Yojana (PMMSY Fisheries Subsidy)",
        "category": "Fisheries & Aquaculture",
        "content": (
            "Department: Department of Fisheries, Ministry of Fisheries, Animal Husbandry & Dairying\n"
            "Objective: Ecologically healthy growth of fisheries sector, construction of fish ponds, biofloc units, and re-circulatory aquaculture systems (RAS).\n"
            "Eligibility: Fishers, fish farmers, fish workers, SHGs, and Fisheries Cooperatives.\n"
            "Benefits: 40% financial subsidy for General category and 60% for SC/ST/Women beneficiaries on total project cost.\n"
            "Documents: Aadhaar Card, Water Body Ownership / Lease Proof, Bank Passbook.\n"
            "Process: Apply at district Deputy Director of Fisheries office or via PMMSY official web portal.\n"
            "Portal: https://pmmsy.dof.gov.in\n"
            "Deadline: Seasonal Project Allocation\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Sub-Mission on Seeds and Planting Material (SMSP Certified Seed Subsidy)",
        "category": "Seeds & Planting Material",
        "content": (
            "Department: Department of Agriculture & Cooperation, Govt of India & Karnataka RSK\n"
            "Objective: Ensuring availability of certified high-yielding crop seeds to farmers at subsidized rates to boost farm productivity.\n"
            "Eligibility: All landholding farmers in Karnataka registered on the FRUITS database.\n"
            "Benefits: Up to 50% direct subsidy on certified hybrid/high-yielding seeds purchased at Raitha Samparka Kendras (RSK).\n"
            "Documents: Aadhaar Card, Land Pahani RTC, FRUITS Registration ID.\n"
            "Process: Purchase certified seeds directly at local Raitha Samparka Kendra (RSK) using FRUITS ID verification.\n"
            "Portal: https://seednet.gov.in\n"
            "Deadline: Kharif & Rabi Sowing Windows\n"
            "State: Karnataka & All India"
        )
    },
    {
        "title": "Pradhan Mantri Kisan Maandhan Yojana (PM-KMY Farmer Pension)",
        "category": "Financial Subsidy",
        "content": (
            "Department: Ministry of Agriculture & Farmers Welfare & LIC India\n"
            "Objective: Social security and old-age pension protection for small and marginal farmers across India.\n"
            "Eligibility: Small and marginal farmers aged between 18 and 40 years holding cultivable land up to 2 hectares.\n"
            "Benefits: Assured monthly pension of ₹3,000 upon attaining the age of 60 years. 100% matching monthly contribution paid by Central Government.\n"
            "Documents: Aadhaar Card, Savings Bank Account Passbook / IFSC Code, Land Pahani RTC.\n"
            "Process: Enroll online via PM-KMY portal or visit nearest Common Service Centre (CSC).\n"
            "Portal: https://pmkmy.gov.in\n"
            "Deadline: Open Age-Based Enrolment\n"
            "State: All India & Karnataka"
        )
    },
    {
        "title": "Karnataka Chief Minister Raitha Vidya Nidhi & Welfare Services",
        "category": "Agriculture",
        "content": (
            "Department: Department of Agriculture & Farmers Welfare, Karnataka\n"
            "Objective: Comprehensive welfare support, subsidized seed distribution, and biological input assistance for agricultural families in Karnataka.\n"
            "Eligibility: Farmers residing in Karnataka registered on the state farmer database.\n"
            "Benefits: Subsidized high-quality certified seeds, micro-nutrients, bio-pesticides at Raitha Samparka Kendras (RSK) with priority support.\n"
            "Documents: Aadhaar Card, Land Record Pahani, FRUITS ID.\n"
            "Process: Visit local Raitha Samparka Kendra (RSK) with FRUITS ID for instant seed & input subsidy issuance.\n"
            "Portal: https://raitamitra.karnataka.gov.in\n"
            "Deadline: Ongoing Seasonal Operations\n"
            "State: Karnataka (India)"
        )
    }
]

def seed_schemes():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    admin_user = c.execute("SELECT id FROM users WHERE role='admin' ORDER BY id ASC LIMIT 1").fetchone()
    admin_id = admin_user["id"] if admin_user else 1

    added_count = 0
    updated_count = 0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for s in SCHEMES_SEED:
        title = s["title"]
        cat = s["category"]
        content = s["content"]

        existing = c.execute("SELECT id FROM agri_info WHERE title=?", (title,)).fetchone()
        if existing:
            c.execute(
                "UPDATE agri_info SET category=?, content=?, audience='farmer', status='published', updated_at=? WHERE id=?",
                (cat, content, now_str, existing["id"])
            )
            updated_count += 1
        else:
            c.execute(
                "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (title, cat, content, 'farmer', 'published', admin_id, now_str)
            )
            added_count += 1

    conn.commit()
    conn.close()
    print(f"Government Schemes Seeding Complete: {added_count} new schemes added, {updated_count} schemes updated.")

if __name__ == "__main__":
    seed_schemes()
