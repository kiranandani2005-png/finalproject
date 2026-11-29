"""
Generate high-fidelity agricultural product illustrations for Smart Agriculture marketplace.
Each product is rendered as a clean, responsive SVG with authentic branding, FCO tags,
packaging realism, and agricultural color palettes.
"""
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "images", "products")
os.makedirs(OUT_DIR, exist_ok=True)

def create_svg_wrapper(width, height, content, bg_gradient):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    {bg_gradient}
    <filter id="shadow" x="-8%" y="-8%" width="120%" height="120%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#0f291e" flood-opacity="0.18" />
    </filter>
    <filter id="glow" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="3" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#bgGrad)" />
  {content}
</svg>"""

PRODUCTS = {
    "urea.svg": {
        "title": "NEEM COATED UREA",
        "sub": "45 kg • FCO 1985 • 46% N",
        "brand": "IFFCO / KRIBHCO",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f0fdf4"/><stop offset="100%" stop-color="#dcfce7"/></linearGradient>',
        "art": """
          <!-- Bag body -->
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#bbf7d0" stroke-width="2"/>
            <!-- Stitched top -->
            <path d="M 135 45 L 265 45" stroke="#15803d" stroke-width="4" stroke-dasharray="6,3"/>
            <!-- Center green banner -->
            <rect x="133" y="95" width="134" height="65" fill="#15803d" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle" letter-spacing="0.5">NEEM COATED UREA</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef08a" text-anchor="middle">NITROGEN 46% (PRILLED)</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 45 KG</text>
            <!-- Certification emblem -->
            <circle cx="200" cy="72" r="16" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
            <path d="M 194 72 L 198 76 L 207 67" fill="none" stroke="#16a34a" stroke-width="2.5" stroke-linecap="round"/>
            <!-- Neem Leaf icon -->
            <path d="M 160 185 Q 200 170 240 185 Q 200 205 160 185 Z" fill="#22c55e" opacity="0.85"/>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#166534" text-anchor="middle">GOVT OF INDIA SUBSIDIZED</text>
          </g>
        """
    },
    "dap.svg": {
        "title": "DI-AMMONIUM PHOSPHATE",
        "sub": "50 kg • DAP 18:46:0",
        "brand": "IFFCO / COROMANDEL",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fefce8"/><stop offset="100%" stop-color="#fef08a"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#fde047" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#ca8a04" stroke-width="4" stroke-dasharray="6,3"/>
            <!-- Golden-Orange banner -->
            <rect x="133" y="95" width="134" height="65" fill="#ca8a04" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">DAP (18:46:0)</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef08a" text-anchor="middle">DI-AMMONIUM PHOSPHATE</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#fef9c3" stroke="#ca8a04" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#854d0e" text-anchor="middle">P₄₆</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#854d0e" text-anchor="middle">HIGH ANALYSIS PHOSPHATE</text>
          </g>
        """
    },
    "potash.svg": {
        "title": "MURIATE OF POTASH",
        "sub": "50 kg • MOP 0:0:60",
        "brand": "INDIAN POTASH LIMITED",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fff1f2"/><stop offset="100%" stop-color="#ffe4e6"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#fecdd3" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#e11d48" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#be123c" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">MURIATE OF POTASH</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fed7aa" text-anchor="middle">K₂O 60% (IPL)</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#fff1f2" stroke="#be123c" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#be123c" text-anchor="middle">K₆₀</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#9f1239" text-anchor="middle">ESSENTIAL PLANT POTASSIUM</text>
          </g>
        """
    },
    "npk.svg": {
        "title": "NPK COMPLEX 10:26:26",
        "sub": "50 kg • Complete Nutrients",
        "brand": "IFFCO / MAHADHAN",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#ecfdf5"/><stop offset="100%" stop-color="#a7f3d0"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#6ee7b7" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#059669" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#047857" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">NPK 10:26:26</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#a7f3d0" text-anchor="middle">COMPLEX FERTILIZER</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#ecfdf5" stroke="#059669" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#047857" text-anchor="middle">NPK</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#065f46" text-anchor="middle">BALANCED ROOT & TILLERING</text>
          </g>
        """
    },
    "ssp.svg": {
        "title": "SINGLE SUPER PHOSPHATE",
        "sub": "50 kg • Granular 16% P",
        "brand": "COROMANDEL GROMOR",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f8fafc"/><stop offset="100%" stop-color="#e2e8f0"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#475569" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#334155" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">SSP 16% GRANULAR</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#94a3b8" text-anchor="middle">SINGLE SUPER PHOSPHATE</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#1e293b" text-anchor="middle">SSP</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#334155" text-anchor="middle">PHOSPHORUS + 11% SULPHUR</text>
          </g>
        """
    },
    "zinc.svg": {
        "title": "ZINC SULPHATE 21%",
        "sub": "5 kg • Micronutrient",
        "brand": "ARIES CHELAMIN",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#eff6ff"/><stop offset="100%" stop-color="#bfdbfe"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <rect x="145" y="55" width="110" height="175" rx="8" fill="#ffffff" stroke="#93c5fd" stroke-width="2"/>
            <path d="M 145 55 L 255 55 L 255 75 L 145 75 Z" fill="#2563eb"/>
            <rect x="145" y="105" width="110" height="60" fill="#1d4ed8"/>
            <text x="200" y="125" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">ZINC SULPHATE</text>
            <text x="200" y="140" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#bfdbfe" text-anchor="middle">HEPTAHYDRATE 21%</text>
            <text x="200" y="155" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 5 KG</text>
            <circle cx="200" cy="88" r="14" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
            <text x="200" y="92" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#1e40af" text-anchor="middle">Zn</text>
            <text x="200" y="215" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#1e40af" text-anchor="middle">DEFICIENCY CORRECTOR</text>
          </g>
        """
    },
    "vermicompost.svg": {
        "title": "ENRICHED VERMICOMPOST",
        "sub": "50 kg • 100% Organic Humus",
        "brand": "ORGANIC FARMERS CO-OP",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fef3c7"/><stop offset="100%" stop-color="#d97706" stop-opacity="0.2"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#78350f" stroke="#b45309" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#f59e0b" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#451a03" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#fef3c7" text-anchor="middle">VERMICOMPOST</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fcd34d" text-anchor="middle">ORGANIC MANURE</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <!-- Leaf emblem -->
            <circle cx="200" cy="72" r="16" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
            <path d="M 193 76 Q 200 64 207 76 Z" fill="#16a34a"/>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef3c7" text-anchor="middle">MICROBIAL SOIL ENRICHMENT</text>
          </g>
        """
    },
    "neem_cake.svg": {
        "title": "COLD-PRESSED NEEM CAKE",
        "sub": "50 kg • Natural Nematicide",
        "brand": "NEEMGOLD SUPREME",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f7fee7"/><stop offset="100%" stop-color="#bef264"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#365314" stroke="#4d7c0f" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#a3e635" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#1a2e05" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ecfccb" text-anchor="middle">PURE NEEM CAKE</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#bef264" text-anchor="middle">COLD-PRESSED ORGANIC</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#ecfccb" stroke="#65a30d" stroke-width="1.5"/>
            <path d="M 193 72 Q 200 62 207 72 Q 200 82 193 72 Z" fill="#65a30d"/>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#ecfccb" text-anchor="middle">NATURAL ROOT PEST SHIELD</text>
          </g>
        """
    },
    "bio_fertilizer.svg": {
        "title": "LIQUID BIO-FERTILIZER",
        "sub": "1 Litre • Consortium PSB+Azoto",
        "brand": "UAS DHARWAD BIO-CELL",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#ecfeff"/><stop offset="100%" stop-color="#a5f3fc"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Bottle neck and cap -->
            <rect x="188" y="42" width="24" height="22" rx="3" fill="#0891b2"/>
            <path d="M 188 64 L 170 85 L 170 220 C 170 230 180 238 190 238 L 210 238 C 220 238 230 230 230 220 L 230 85 L 212 64 Z" fill="#ffffff" stroke="#0891b2" stroke-width="2"/>
            <!-- Label -->
            <rect x="172" y="105" width="56" height="90" fill="#0e7490" rx="3"/>
            <text x="200" y="125" font-family="system-ui, sans-serif" font-size="8" font-weight="900" fill="#ffffff" text-anchor="middle">LIQUID BIO</text>
            <text x="200" y="140" font-family="system-ui, sans-serif" font-size="7" font-weight="700" fill="#cffafe" text-anchor="middle">CONSORTIUM</text>
            <text x="200" y="155" font-family="system-ui, sans-serif" font-size="6" font-weight="600" fill="#ffffff" text-anchor="middle">Rhizobium+PSB</text>
            <text x="200" y="180" font-family="system-ui, sans-serif" font-size="8" font-weight="900" fill="#fef08a" text-anchor="middle">1 LITRE</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#0e7490" text-anchor="middle">LIVE BENEFICIAL BACTERIA</text>
          </g>
        """
    },
    "trichoderma.svg": {
        "title": "TRICHODERMA VIRIDE 1% WP",
        "sub": "1 kg Pouch • Bio-Fungicide",
        "brand": "KSSC BIOCONTROL",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f0fdfa"/><stop offset="100%" stop-color="#99f6e4"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Metallic silver pouch -->
            <path d="M 150 50 L 250 50 L 260 225 L 140 225 Z" fill="#f1f5f9" stroke="#0d9488" stroke-width="2"/>
            <path d="M 148 50 L 252 50" stroke="#0d9488" stroke-width="4"/>
            <rect x="152" y="95" width="96" height="75" fill="#0f766e" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="9" font-weight="900" fill="#ffffff" text-anchor="middle">TRICHODERMA</text>
            <text x="200" y="132" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#ccfbf1" text-anchor="middle">VIRIDE 1% WP</text>
            <text x="200" y="146" font-family="system-ui, sans-serif" font-size="7" font-weight="600" fill="#ffffff" text-anchor="middle">BIO-FUNGICIDE (1 KG)</text>
            <text x="200" y="160" font-family="system-ui, sans-serif" font-size="8" font-weight="900" fill="#fde047" text-anchor="middle">KSSC CERTIFIED</text>
            <text x="200" y="215" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#115e59" text-anchor="middle">ROOT ROT & WILT CONTROL</text>
          </g>
        """
    },
    "neem_oil.svg": {
        "title": "NEEM OIL 10000 PPM",
        "sub": "1 Litre • Bio-Pesticide EC",
        "brand": "AGRONEEM SUPREME",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f7fee7"/><stop offset="100%" stop-color="#d9f99d"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <rect x="188" y="42" width="24" height="22" rx="3" fill="#15803d"/>
            <path d="M 188 64 L 170 85 L 170 220 C 170 230 180 238 190 238 L 210 238 C 220 238 230 230 230 220 L 230 85 L 212 64 Z" fill="#ffffff" stroke="#15803d" stroke-width="2"/>
            <rect x="172" y="105" width="56" height="90" fill="#166534" rx="3"/>
            <text x="200" y="125" font-family="system-ui, sans-serif" font-size="8" font-weight="900" fill="#ffffff" text-anchor="middle">NEEM OIL</text>
            <text x="200" y="139" font-family="system-ui, sans-serif" font-size="7" font-weight="700" fill="#bbf7d0" text-anchor="middle">10,000 PPM</text>
            <text x="200" y="153" font-family="system-ui, sans-serif" font-size="6" font-weight="600" fill="#ffffff" text-anchor="middle">EC Formulation</text>
            <text x="200" y="180" font-family="system-ui, sans-serif" font-size="8" font-weight="900" fill="#fde047" text-anchor="middle">1 LITRE</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#166534" text-anchor="middle">ORGANIC SUCKING PEST REPELLENT</text>
          </g>
        """
    },
    "wheat_seeds.svg": {
        "title": "CERTIFIED WHEAT SEEDS HD-2967",
        "sub": "40 kg • Pusa Yashasvi",
        "brand": "NATIONAL SEEDS CORP (NSC)",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#eff6ff"/><stop offset="100%" stop-color="#bfdbfe"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#3b82f6" stroke-width="2"/>
            <!-- Blue certification strip -->
            <rect x="130" y="45" width="140" height="15" fill="#1d4ed8"/>
            <rect x="133" y="95" width="134" height="65" fill="#1e40af" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">WHEAT HD-2967</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#93c5fd" text-anchor="middle">PUSA YASHASVI SEEDS</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 40 KG</text>
            <!-- Blue certification tag attached to ear -->
            <rect x="235" y="40" width="28" height="38" rx="2" fill="#3b82f6" stroke="#1d4ed8" stroke-width="1"/>
            <text x="249" y="55" font-family="system-ui, sans-serif" font-size="6" font-weight="900" fill="#ffffff" text-anchor="middle">CERT</text>
            <text x="249" y="68" font-family="system-ui, sans-serif" font-size="5" font-weight="700" fill="#eff6ff" text-anchor="middle">NSC</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#1e40af" text-anchor="middle">HIGH YIELD RUST RESISTANT</text>
          </g>
        """
    },
    "paddy_seeds.svg": {
        "title": "CERTIFIED PADDY SEEDS RNR-15048",
        "sub": "25 kg • Telangana Sona",
        "brand": "KARNATAKA SEEDS CORP (KSSC)",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f0fdf4"/><stop offset="100%" stop-color="#86efac"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#22c55e" stroke-width="2"/>
            <rect x="130" y="45" width="140" height="15" fill="#15803d"/>
            <rect x="133" y="95" width="134" height="65" fill="#166534" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">PADDY RNR-15048</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#86efac" text-anchor="middle">TELANGANA SONA</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 25 KG</text>
            <circle cx="200" cy="72" r="16" fill="#f0fdf4" stroke="#15803d" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#166534" text-anchor="middle">KSSC</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#166534" text-anchor="middle">LOW-GI FINE GRAIN PADDY</text>
          </g>
        """
    },
    "maize_seeds.svg": {
        "title": "HYBRID MAIZE SEEDS DKC-9108",
        "sub": "4 kg Bag • High Yield",
        "brand": "BAYER DEKALB",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fefce8"/><stop offset="100%" stop-color="#fef08a"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <rect x="145" y="55" width="110" height="175" rx="8" fill="#ffffff" stroke="#eab308" stroke-width="2"/>
            <path d="M 145 55 L 255 55 L 255 75 L 145 75 Z" fill="#ca8a04"/>
            <rect x="145" y="105" width="110" height="60" fill="#a16207"/>
            <text x="200" y="125" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">MAIZE DKC-9108</text>
            <text x="200" y="140" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef08a" text-anchor="middle">DEKALB HYBRID</text>
            <text x="200" y="155" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 4 KG</text>
            <circle cx="200" cy="88" r="14" fill="#fefce8" stroke="#ca8a04" stroke-width="1.5"/>
            <text x="200" y="92" font-family="system-ui, sans-serif" font-size="9" font-weight="900" fill="#854d0e" text-anchor="middle">COROM</text>
            <text x="200" y="215" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#854d0e" text-anchor="middle">DROUGHT TOLERANT HYBRID</text>
          </g>
        """
    },
    "turmeric_rhizomes.svg": {
        "title": "SALEM TURMERIC SEED RHIZOMES",
        "sub": "50 kg Lot • Mother Rhizomes",
        "brand": "BAGALKOT SPICES FPO",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fffbeb"/><stop offset="100%" stop-color="#fde68a"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Wooden nursery crate -->
            <rect x="130" y="120" width="140" height="95" rx="6" fill="#b45309" stroke="#78350f" stroke-width="2"/>
            <line x1="130" y1="150" x2="270" y2="150" stroke="#78350f" stroke-width="2"/>
            <line x1="130" y1="180" x2="270" y2="180" stroke="#78350f" stroke-width="2"/>
            <!-- Golden Turmeric rhizome shapes spilling -->
            <ellipse cx="170" cy="115" rx="22" ry="14" fill="#f59e0b" transform="rotate(-15 170 115)"/>
            <ellipse cx="200" cy="108" rx="26" ry="16" fill="#d97706" transform="rotate(10 200 108)"/>
            <ellipse cx="230" cy="118" rx="24" ry="15" fill="#f59e0b" transform="rotate(30 230 118)"/>
            <ellipse cx="190" cy="98" rx="20" ry="12" fill="#fbbf24"/>
            <!-- Stencil text on crate -->
            <text x="200" y="168" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#fef3c7" text-anchor="middle">SALEM TURMERIC</text>
            <text x="200" y="200" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#fde68a" text-anchor="middle">50 KG MOTHER RHIZOMES</text>
          </g>
        """
    },
    "knapsack_sprayer.svg": {
        "title": "16L BATTERY KNAPSACK SPRAYER",
        "sub": "12V Battery • Continuous Pressure",
        "brand": "KISANKRAFT KK-BBS-16",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f0f9ff"/><stop offset="100%" stop-color="#bae6fd"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Yellow sprayer tank -->
            <rect x="150" y="70" width="100" height="135" rx="16" fill="#facc15" stroke="#eab308" stroke-width="2"/>
            <!-- Blue base and cap -->
            <rect x="185" y="52" width="30" height="18" rx="4" fill="#0284c7"/>
            <rect x="146" y="185" width="108" height="25" rx="6" fill="#0369a1"/>
            <!-- Pressure gauge and logo -->
            <circle cx="200" cy="115" r="16" fill="#ffffff" stroke="#0284c7" stroke-width="2"/>
            <line x1="200" y1="115" x2="208" y2="110" stroke="#dc2626" stroke-width="2" stroke-linecap="round"/>
            <text x="200" y="150" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#0369a1" text-anchor="middle">16 LITRES</text>
            <text x="200" y="165" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#0369a1" text-anchor="middle">12V / 12Ah BATTERY</text>
            <!-- Brass spray lance -->
            <line x1="250" y1="150" x2="275" y2="90" stroke="#d97706" stroke-width="4" stroke-linecap="round"/>
            <line x1="275" y1="90" x2="285" y2="80" stroke="#b45309" stroke-width="3" stroke-linecap="round"/>
            <text x="200" y="225" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#0369a1" text-anchor="middle">HIGH PRESSURE CROP SPRAYER</text>
          </g>
        """
    },
    "cono_weeder.svg": {
        "title": "ROTARY CONO WEEDER",
        "sub": "Paddy SRI • Dual Conical Rotors",
        "brand": "AGRITECH IMPLEMENTS",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f8fafc"/><stop offset="100%" stop-color="#cbd5e1"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Long handle -->
            <line x1="200" y1="40" x2="200" y2="160" stroke="#0284c7" stroke-width="8" stroke-linecap="round"/>
            <line x1="170" y1="45" x2="230" y2="45" stroke="#0f172a" stroke-width="8" stroke-linecap="round"/>
            <!-- Dual conical weeders -->
            <ellipse cx="165" cy="180" rx="22" ry="18" fill="#dc2626" stroke="#991b1b" stroke-width="2"/>
            <ellipse cx="235" cy="180" rx="22" ry="18" fill="#dc2626" stroke="#991b1b" stroke-width="2"/>
            <line x1="145" y1="180" x2="255" y2="180" stroke="#475569" stroke-width="6"/>
            <!-- Rotor serrated teeth -->
            <circle cx="165" cy="180" r="10" fill="#991b1b"/>
            <circle cx="235" cy="180" r="10" fill="#991b1b"/>
            <!-- Float skid -->
            <path d="M 180 195 L 220 195 L 210 205 L 190 205 Z" fill="#e2e8f0" stroke="#64748b" stroke-width="1.5"/>
            <text x="200" y="228" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#1e293b" text-anchor="middle">SRI PADDY WEED AERATION</text>
          </g>
        """
    },
    "power_tiller.svg": {
        "title": "7 HP POWER TILLER",
        "sub": "Petrol • Rotavator Attached",
        "brand": "VST SHAKTI / KISANKRAFT",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fef2f2"/><stop offset="100%" stop-color="#fecaca"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Engine block & red body -->
            <rect x="160" y="80" width="85" height="65" rx="8" fill="#dc2626" stroke="#b91c1c" stroke-width="2"/>
            <rect x="175" y="60" width="45" height="20" rx="3" fill="#1e293b"/>
            <!-- Heavy tractor tires -->
            <circle cx="150" cy="175" r="32" fill="#0f172a" stroke="#334155" stroke-width="6"/>
            <circle cx="150" cy="175" r="16" fill="#dc2626"/>
            <!-- Rotary blades cover -->
            <path d="M 215 155 Q 260 145 265 195 L 220 195 Z" fill="#b91c1c" stroke="#991b1b" stroke-width="2"/>
            <!-- Control handlebars -->
            <line x1="165" y1="100" x2="120" y2="55" stroke="#334155" stroke-width="6" stroke-linecap="round"/>
            <line x1="120" y1="55" x2="105" y2="55" stroke="#0f172a" stroke-width="8" stroke-linecap="round"/>
            <text x="202" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">7 HP PETROL</text>
            <text x="200" y="228" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#991b1b" text-anchor="middle">HIGH-TORQUE ROTARY CULTIVATOR</text>
          </g>
        """
    },
    "drip_irrigation.svg": {
        "title": "0.5 ACRE DRIP IRRIGATION KIT",
        "sub": "16mm Inline Lateral • PMKSY",
        "brand": "JAIN IRRIGATION SYSTEMS",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f0fdf4"/><stop offset="100%" stop-color="#bbf7d0"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Lateral coil roll -->
            <circle cx="185" cy="130" r="58" fill="none" stroke="#1e293b" stroke-width="16"/>
            <circle cx="185" cy="130" r="42" fill="none" stroke="#0f172a" stroke-width="14"/>
            <circle cx="185" cy="130" r="26" fill="none" stroke="#1e293b" stroke-width="12"/>
            <!-- Jain Green central spool label -->
            <circle cx="185" cy="130" r="20" fill="#15803d"/>
            <text x="185" y="133" font-family="system-ui, sans-serif" font-size="7" font-weight="900" fill="#ffffff" text-anchor="middle">JAIN</text>
            <!-- Venturi & filter fittings on right -->
            <rect x="250" y="85" width="22" height="48" rx="4" fill="#0284c7" stroke="#0369a1" stroke-width="2"/>
            <rect x="245" y="145" width="32" height="35" rx="3" fill="#dc2626"/>
            <text x="200" y="215" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#166534" text-anchor="middle">16mm INLINE DRIP KIT</text>
            <text x="200" y="230" font-family="system-ui, sans-serif" font-size="8" font-weight="700" fill="#15803d" text-anchor="middle">60% WATER SAVING • PMKSY APPROVED</text>
          </g>
        """
    },
    "rain_gun.svg": {
        "title": "1.5 INCH RAIN GUN SPRINKLER",
        "sub": "Tripod Mounted • 30m Radius",
        "brand": "PREMIER / NETAFIM",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#eff6ff"/><stop offset="100%" stop-color="#93c5fd"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Heavy tripod legs -->
            <line x1="200" y1="120" x2="140" y2="210" stroke="#334155" stroke-width="6" stroke-linecap="round"/>
            <line x1="200" y1="120" x2="260" y2="210" stroke="#334155" stroke-width="6" stroke-linecap="round"/>
            <line x1="200" y1="120" x2="200" y2="215" stroke="#475569" stroke-width="5" stroke-linecap="round"/>
            <!-- Center riser -->
            <rect x="194" y="90" width="12" height="35" fill="#ca8a04"/>
            <!-- Heavy gun body -->
            <path d="M 185 85 L 235 65 L 240 75 L 190 95 Z" fill="#d97706" stroke="#b45309" stroke-width="1.5"/>
            <!-- Brass counterweight -->
            <circle cx="178" cy="88" r="8" fill="#eab308"/>
            <!-- Water jet arc indication -->
            <path d="M 240 68 Q 280 40 310 50" fill="none" stroke="#38bdf8" stroke-width="3" stroke-dasharray="4,4"/>
            <text x="200" y="228" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#0369a1" text-anchor="middle">1.5" ROTARY RAIN SPRINKLER</text>
          </g>
        """
    },
    "gypsum.svg": {
        "title": "AGRICULTURAL GYPSUM",
        "sub": "50 kg • Sodic Soil Amendment",
        "brand": "FCI ARAVALI / COROMANDEL",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fafaf9"/><stop offset="100%" stop-color="#e7e5e4"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <path d="M 140 45 L 260 45 L 275 220 C 275 230 265 238 250 238 L 150 238 C 135 238 125 230 125 220 Z" fill="#ffffff" stroke="#d6d3d1" stroke-width="2"/>
            <path d="M 135 45 L 265 45" stroke="#78716c" stroke-width="4" stroke-dasharray="6,3"/>
            <rect x="133" y="95" width="134" height="65" fill="#57534e" rx="4"/>
            <text x="200" y="118" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#ffffff" text-anchor="middle">AGRI GYPSUM</text>
            <text x="200" y="134" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#d6d3d1" text-anchor="middle">CaSO₄ • 2H₂O</text>
            <text x="200" y="148" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <circle cx="200" cy="72" r="16" fill="#f5f5f4" stroke="#78716c" stroke-width="1.5"/>
            <text x="200" y="76" font-family="system-ui, sans-serif" font-size="9" font-weight="900" fill="#44403c" text-anchor="middle">CaSO₄</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#44403c" text-anchor="middle">RECLAIMS SODIC & ALKALI SOILS</text>
          </g>
        """
    },
    "jaggery.svg": {
        "title": "ORGANIC SUGARCANE JAGGERY",
        "sub": "50 kg Box • Handigund Natural",
        "brand": "SHG COLLECTIVE",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fffbeb"/><stop offset="100%" stop-color="#fed7aa"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Kraft box -->
            <rect x="130" y="90" width="140" height="115" rx="6" fill="#d97706" stroke="#b45309" stroke-width="2"/>
            <line x1="130" y1="120" x2="270" y2="120" stroke="#b45309" stroke-width="2"/>
            <!-- Golden jaggery block icons -->
            <rect x="160" y="65" width="36" height="32" rx="4" fill="#92400e" stroke="#78350f" stroke-width="1.5"/>
            <rect x="205" y="62" width="36" height="34" rx="4" fill="#b45309" stroke="#78350f" stroke-width="1.5"/>
            <text x="200" y="145" font-family="system-ui, sans-serif" font-size="11" font-weight="900" fill="#fef3c7" text-anchor="middle">ORGANIC BELLA</text>
            <text x="200" y="162" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef3c7" text-anchor="middle">NATURAL JAGGERY</text>
            <text x="200" y="178" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 50 KG</text>
            <text x="200" y="225" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#78350f" text-anchor="middle">CHEMICAL-FREE CANE SWEETENER</text>
          </g>
        """
    },
    "turmeric_fingers.svg": {
        "title": "DRIED SALEM TURMERIC FINGERS",
        "sub": "100 kg Lot • Grade-A Sorted",
        "brand": "GHATAPRABHA SPICES",
        "bg": '<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fefce8"/><stop offset="100%" stop-color="#fde047"/></linearGradient>',
        "art": """
          <g filter="url(#shadow)">
            <!-- Jute sack -->
            <path d="M 140 55 L 260 55 L 270 215 C 270 225 260 232 245 232 L 155 232 C 140 232 130 225 130 215 Z" fill="#ca8a04" stroke="#a16207" stroke-width="2"/>
            <path d="M 136 55 L 264 55" stroke="#713f12" stroke-width="4" stroke-dasharray="6,3"/>
            <!-- Stencil patch -->
            <rect x="145" y="100" width="110" height="60" fill="#713f12" rx="4"/>
            <text x="200" y="122" font-family="system-ui, sans-serif" font-size="10" font-weight="900" fill="#fef08a" text-anchor="middle">SALEM TURMERIC</text>
            <text x="200" y="137" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#fef9c3" text-anchor="middle">GRADE-A FINGERS</text>
            <text x="200" y="151" font-family="system-ui, sans-serif" font-size="8" font-weight="600" fill="#ffffff" text-anchor="middle">NET WT: 100 KG LOT</text>
            <text x="200" y="222" font-family="system-ui, sans-serif" font-size="9" font-weight="700" fill="#713f12" text-anchor="middle">HIGH CURCUMIN EXPORT QUALITY</text>
          </g>
        """
    }
}

count = 0
for filename, info in PRODUCTS.items():
    svg_data = create_svg_wrapper(400, 260, info["art"], info["bg"])
    filepath = os.path.join(OUT_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg_data)
    count += 1

print(f"Successfully generated {count} authentic product SVG illustrations in {OUT_DIR}")
