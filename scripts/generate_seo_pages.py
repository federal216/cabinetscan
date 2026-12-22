import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BASE_URL = "https://federal216.github.io/cabinetscan"
TODAY = "2026-12-22"


def clean_truncate(text: str, limit: int = 165) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0].rstrip(".,;:—- ")
    return f"{cut}…"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", s)


def norm_compound_key(name: str) -> str:
    n = name.lower()
    if "nmn" in n:
        return "nmn"
    if "magnesium l-threonate" in n or "magtein" in n:
        return "magnesium_threonate"
    if "magnesium glycinate" in n:
        return "magnesium_glycinate"
    if "vitamin d3" in n:
        return "vitamin_d3_k2"
    if "vitamin k2" in n:
        return "vitamin_k2"
    if "berberine" in n:
        return "berberine"
    if "bpc-157" in n:
        return "bpc_157"
    if "levothyroxine" in n:
        return "levothyroxine"
    if "omeprazole" in n or "pantoprazole" in n:
        return "omeprazole_ppi"
    if "atorvastatin" in n or "rosuvastatin" in n:
        return "statins_atorvastatin_rosuvastatin"
    if "semaglutide" in n or "tirzepatide" in n:
        return "glp1_semaglutide_tirzepatide"
    return slugify(name).replace("-", "_")


def render_page(
    *,
    slug: str,
    group_label: str,
    title: str,
    h1: str,
    description: str,
    badge: str,
    badge_tone: str,
    cards_html: str,
    body_sections_html: str,
    related_items: list,
    schema_type: str = "MedicalWebPage",
) -> str:
    canonical_url = f"{BASE_URL}/guides/{slug}/"
    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "CabinetScan AI", "item": f"{BASE_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": "Clinical Guides", "item": f"{BASE_URL}/guides/"},
                        {"@type": "ListItem", "position": 3, "name": h1, "item": canonical_url},
                    ],
                },
                {
                    "@type": schema_type,
                    "name": h1,
                    "description": description,
                    "url": canonical_url,
                    "publisher": {"@type": "Organization", "name": "CabinetScan AI"},
                },
            ],
        },
        ensure_ascii=False,
    )

    related_html = "\n".join(
        f'<a href="../{r["slug"]}/" class="block bg-[#0d121b] border border-zinc-800 hover:border-emerald-400/60 rounded-xl p-4 transition group">'
        f'<div class="text-[11px] font-mono text-emerald-400">{html.escape(r["group"])}</div>'
        f'<div class="text-sm font-bold text-white group-hover:text-emerald-300 mt-1">{html.escape(r["h1"])}</div>'
        f"</a>"
        for r in related_items
    )

    tone_cls = {
        "rose": "bg-rose-500/15 border-rose-500/40 text-rose-400",
        "amber": "bg-amber-500/15 border-amber-500/40 text-amber-400",
        "emerald": "bg-emerald-500/15 border-emerald-500/40 text-emerald-400",
        "sky": "bg-sky-500/15 border-sky-500/40 text-sky-400",
    }.get(badge_tone, "bg-emerald-500/15 border-emerald-500/40 text-emerald-400")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{html.escape(canonical_url)}">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="CabinetScan AI">
  <meta property="og:url" content="{html.escape(canonical_url)}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(description)}">
  <meta property="og:image" content="{BASE_URL}/cabinetscan_logo_luxury.png">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(description)}">

  <script type="application/ld+json">{ld_json}</script>
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
  <style>body {{ background-color: #07090E; color: #f4f4f5; font-family: 'Inter', system-ui, sans-serif; }} .font-mono {{ font-family: 'JetBrains Mono', monospace; }}</style>
</head>
<body class="min-h-screen bg-[#07090E] text-zinc-100 antialiased">
  <nav class="border-b border-white/10 bg-black/75 backdrop-blur-md sticky top-0 z-40">
    <div class="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between gap-4">
      <div class="flex items-center gap-3 min-w-0">
        <a href="../../" class="font-extrabold tracking-tight text-white shrink-0">CABINETSCAN<span class="text-emerald-400">.AI</span></a>
        <span class="hidden sm:inline text-zinc-600">/</span>
        <a href="../" class="hidden sm:inline text-xs font-mono text-zinc-400 hover:text-emerald-400 transition truncate">Clinical Audit Encyclopedia</a>
      </div>
      <a href="../../#drop-zone" class="shrink-0 px-4 py-2 rounded-lg bg-gradient-to-r from-emerald-500 to-teal-400 text-black font-extrabold text-xs uppercase tracking-wider hover:brightness-110 transition">
        Scan Your Pill Shelf &rarr;
      </a>
    </div>
  </nav>

  <main class="max-w-5xl mx-auto px-4 py-10 sm:py-14 space-y-10">
    <nav aria-label="Breadcrumb" class="text-xs font-mono text-zinc-400 flex flex-wrap items-center gap-2">
      <a href="../../" class="hover:text-emerald-400">Home</a>
      <span>/</span>
      <a href="../" class="hover:text-emerald-400">Clinical Guides</a>
      <span>/</span>
      <span class="text-emerald-400">{html.escape(group_label)}</span>
    </nav>

    <header class="space-y-4">
      <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full border text-xs font-mono font-bold uppercase tracking-wider {tone_cls}">
        <span>{html.escape(badge)}</span>
      </div>
      <h1 class="text-3xl sm:text-5xl font-black tracking-tight text-white leading-tight">{html.escape(h1)}</h1>
      <p class="text-sm sm:text-base text-zinc-300 max-w-3xl leading-relaxed">{html.escape(description)}</p>
      <div class="pt-2 flex flex-wrap gap-3">
        <a href="../../#drop-zone" class="px-6 py-3.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 text-black font-extrabold text-xs sm:text-sm uppercase tracking-wider hover:brightness-110 transition shadow-lg">
          Audit Your Stack With CabinetScan AI &rarr;
        </a>
        <a href="../" class="px-5 py-3.5 rounded-xl bg-zinc-900 border border-zinc-700 hover:border-emerald-400 text-zinc-200 font-bold text-xs uppercase tracking-wider transition">
          Browse All Clinical Guides
        </a>
      </div>
    </header>

    <section class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">{cards_html}</section>

    {body_sections_html}

    <section class="space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-xl font-black text-white">Related Pharmacological Audits</h2>
        <a href="../" class="text-xs font-mono text-emerald-400 hover:underline">All Clinical Guides &rarr;</a>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{related_html}</div>
    </section>
  </main>

  <footer class="border-t border-white/10 bg-black/90 py-10 px-4 mt-12 text-xs text-zinc-500 font-mono text-center space-y-3">
    <div class="text-white font-bold">CABINETSCAN AI &bull; AUTONOMOUS PHARMACOLOGICAL AUDIT ENGINE</div>
    <p class="max-w-3xl mx-auto leading-relaxed">Informational and educational pharmacological dataset synthesis only; does not replace in-person medical evaluation or physician supervision.</p>
    <div class="flex flex-wrap justify-center gap-4 text-zinc-400">
      <a href="../../" class="hover:text-emerald-400">Home</a>
      <a href="../" class="hover:text-emerald-400">Clinical Guides</a>
      <a href="../../terms.html" class="hover:text-emerald-400">Terms</a>
      <a href="../../privacy.html" class="hover:text-emerald-400">Privacy</a>
      <a href="../../refund.html" class="hover:text-emerald-400">Refunds</a>
    </div>
  </footer>
</body>
</html>
"""


def kpi_card(label: str, value: str, color: str = "text-white") -> str:
    return (
        f'<div class="bg-[#0d121b] border border-zinc-800 rounded-2xl p-4">'
        f'<div class="text-[11px] font-mono text-zinc-400 uppercase">{html.escape(label)}</div>'
        f'<div class="text-sm sm:text-base font-bold {color} font-mono mt-1.5 leading-snug">{html.escape(value)}</div>'
        f"</div>"
    )


def panel_box(title: str, body_html: str, border: str = "border-zinc-800") -> str:
    return (
        f'<section class="bg-[#0d121b] border {border} rounded-2xl p-6 space-y-3">'
        f'<h2 class="text-lg sm:text-xl font-black text-white">{html.escape(title)}</h2>'
        f"{body_html}"
        f"</section>"
    )


def main():
    interactions = json.loads((DATA_DIR / "drug_supplement_interactions.json").read_text(encoding="utf-8"))
    monographs = json.loads((DATA_DIR / "prospectus_clinical_monographs.json").read_text(encoding="utf-8"))
    compounds = json.loads((DATA_DIR / "compounds_master.json").read_text(encoding="utf-8"))
    encyclopedia = json.loads((DATA_DIR / "encyclopedia_drugs_supplements.json").read_text(encoding="utf-8"))
    diseases = json.loads((DATA_DIR / "disease_contraindications.json").read_text(encoding="utf-8"))
    biomarkers = json.loads((DATA_DIR / "clinical_biomarkers.json").read_text(encoding="utf-8"))
    rx_classes = json.loads((DATA_DIR / "master_prescription_drugs_database.json").read_text(encoding="utf-8")).get("classes", {})
    crosswalk = json.loads((DATA_DIR / "international_drug_brand_crosswalk.json").read_text(encoding="utf-8")).get("molecules", {})
    devices = json.loads((DATA_DIR / "medical_devices_and_wearables_database.json").read_text(encoding="utf-8")).get("devices", {})

    pages = []
    used_slugs = set()

    def register_page(slug: str, group: str, h1: str, title: str, desc: str, badge: str, tone: str, cards: str, body: str):
        base = slugify(slug)
        cand = base
        idx = 2
        while cand in used_slugs:
            cand = f"{base}-{idx}"
            idx += 1
        used_slugs.add(cand)
        pages.append({
            "slug": cand,
            "group": group,
            "h1": h1,
            "title": title,
            "description": desc,
            "badge": badge,
            "badge_tone": tone,
            "cards_html": cards,
            "body_sections_html": body,
        })

    # 1. Drug & Supplement Molecular Clashes (10)
    for item in interactions:
        pair = item.get("pair", [])
        pair_title = " vs ".join(pair) if pair else item.get("category", "Supplement Clash")
        sev = item.get("severity", "HIGH")
        tone = "rose" if sev == "CRITICAL" else "amber"
        cards = "".join([
            kpi_card("Severity Rating", sev, "text-rose-400" if sev == "CRITICAL" else "text-amber-400"),
            kpi_card("Clinical Impact", item.get("badge", "Interaction"), "text-amber-300"),
            kpi_card("Est. Annual Waste", f"${item.get('financial_waste_usd', 0):.0f}/yr", "text-emerald-400"),
            kpi_card("Mechanism Class", item.get("category", "Pharmacokinetic"), "text-sky-300"),
        ])
        body = "".join([
            panel_box("Molecular & Transporter Mechanism", f'<p class="text-sm text-zinc-200 leading-relaxed">{html.escape(item.get("mechanism", ""))}</p>', "border-rose-500/30"),
            panel_box("Clinical Risk & Symptom Trap", f'<p class="text-sm text-zinc-300 leading-relaxed">{html.escape(item.get("clinical_risk", ""))}</p>'),
            panel_box("CabinetScan Circadian Protocol Fix", f'<p class="text-sm text-emerald-300 leading-relaxed font-medium">{html.escape(item.get("protocol_fix", ""))}</p>', "border-emerald-500/40"),
        ])
        register_page(
            slug=f"clash-{pair_title}",
            group="Molecular Clashes",
            h1=f"{pair_title} — Interaction & Absorption Audit",
            title=f"{pair_title} Clash: {item.get('badge', sev)} | CabinetScan AI",
            desc=clean_truncate(f"{item.get('category', '')}: {item.get('mechanism', '')}", 175),
            badge=f"{sev} · {item.get('badge', 'CLASH')}",
            tone=tone,
            cards=cards,
            body=body,
        )

    # 2. Clinical Washout Monographs (3)
    for mono in monographs:
        name = mono.get("compound", "Clinical Monograph")
        cards = "".join([
            kpi_card("Required Washout", f"{mono.get('required_washout_interval_hours', 4)} Hours", "text-amber-400"),
            kpi_card("Mandatory Ratio", str(mono.get("mandatory_ratio", "Protocol-Dependent")), "text-emerald-400"),
            kpi_card("Interaction Type", "Pharmacokinetic", "text-sky-300"),
            kpi_card("Audit Priority", "CRITICAL", "text-rose-400"),
        ])
        body = "".join([
            panel_box("Clinical Mechanism", f'<p class="text-sm text-zinc-200 leading-relaxed">{html.escape(mono.get("mechanism", ""))}</p>', "border-amber-500/30"),
            panel_box("Pathophysiological Risk", f'<p class="text-sm text-zinc-300 leading-relaxed">{html.escape(mono.get("clinical_risk", ""))}</p>'),
            panel_box("Clinical Recommendation", f'<p class="text-sm text-emerald-300 leading-relaxed">{html.escape(str(mono.get("recommendation", "Enforce strict spacing interval.")))}</p>', "border-emerald-500/40"),
        ])
        register_page(
            slug=f"monograph-{name}",
            group="Molecular Clashes",
            h1=f"{name} — Clinical Washout Monograph",
            title=f"{name} Washout Interval & Clinical Risk | CabinetScan AI",
            desc=f"{mono.get('mechanism', '')}. Clinical risk: {mono.get('clinical_risk', '')}",
            badge="CLINICAL MONOGRAPH",
            tone="amber",
            cards=cards,
            body=body,
        )

    # 3. Merged Compounds, Peptides & Medications (+ Crosswalk international names)
    merged_compounds = {}
    for c in compounds:
        k = norm_compound_key(c["name"])
        merged_compounds.setdefault(k, {"name": c["name"], "master": None, "ency": None, "cross": []})
        merged_compounds[k]["master"] = c
    for e in encyclopedia:
        k = norm_compound_key(e["name"])
        merged_compounds.setdefault(k, {"name": e["name"], "master": None, "ency": None, "cross": []})
        merged_compounds[k]["ency"] = e
        if len(e["name"]) > len(merged_compounds[k]["name"]):
            merged_compounds[k]["name"] = e["name"]

    # Attach crosswalk international brand data
    cross_matched = set()
    for ck, cv in crosswalk.items():
        inn = cv.get("inn_name", ck).lower()
        attached = False
        for mk, mv in merged_compounds.items():
            mname = mv["name"].lower()
            if ck.split("_")[0] in mname or any(part in mname for part in re.split(r"[\s/]+", inn) if len(part) > 4):
                mv["cross"].append(cv)
                attached = True
        if not attached:
            # Create dedicated international brand/safety monograph for standalone molecules (Paracetamol, Ibuprofen, Amoxicillin, Fluoxetine)
            cards = "".join([
                kpi_card("INN Molecule", cv.get("inn_name", ck), "text-emerald-400"),
                kpi_card("USA / Canada", ", ".join(cv.get("us_canada", [])[:3]), "text-white"),
                kpi_card("EU / UK", ", ".join((cv.get("european_union", []) + cv.get("uk_commonwealth", []))[:3]), "text-sky-300"),
                kpi_card("Turkey / Japan", ", ".join((cv.get("turkey", []) + cv.get("japan", []))[:3]), "text-amber-300"),
            ])
            regions_list = "".join(
                f'<div class="bg-black/40 border border-zinc-800 rounded-xl p-3 text-xs"><strong class="text-emerald-400 font-mono uppercase">{html.escape(rname)}:</strong> <span class="text-zinc-200">{html.escape(", ".join(cv.get(rkey, [])))}</span></div>'
                for rkey, rname in [
                    ("us_canada", "USA / Canada"),
                    ("uk_commonwealth", "UK / Commonwealth"),
                    ("european_union", "European Union"),
                    ("turkey", "Turkey (TITCK)"),
                    ("japan", "Japan (PMDA)"),
                    ("australia", "Australia (TGA)"),
                ] if cv.get(rkey)
            )
            body = "".join([
                panel_box("Global Regulatory Brand Equivalents", f'<div class="grid grid-cols-1 sm:grid-cols-2 gap-3">{regions_list}</div>'),
                panel_box("Critical FDA / EMA Safety Alert", f'<p class="text-sm text-rose-300 leading-relaxed">{html.escape(str(cv.get("critical_fda_ema_alert", "Verify duplicate active ingredients across international brands.")))}</p>', "border-rose-500/30"),
            ])
            register_page(
                slug=f"molecule-{cv.get('inn_name', ck)}",
                group="Compounds & Medications",
                h1=f"{cv.get('inn_name', ck)} — Global Brand Crosswalk & Safety Audit",
                title=f"{cv.get('inn_name', ck)} International Brands & Clinical Warnings | CabinetScan AI",
                desc=clean_truncate(f"Global brand equivalents and FDA/EMA interaction alerts for {cv.get('inn_name', ck)}: {cv.get('critical_fda_ema_alert', '')}", 175),
                badge="GLOBAL PHARMACOPEIA",
                tone="sky",
                cards=cards,
                body=body,
            )

    for mk, mv in merged_compounds.items():
        m = mv["master"] or {}
        e = mv["ency"] or {}
        name = mv["name"]
        cat = e.get("category") or m.get("category") or "Clinical Compound"
        hl = e.get("half_life_hours") or m.get("half_life_hours")
        hl_str = f"{hl} hours" if hl is not None else "Context-Dependent"
        win = m.get("optimal_window", "Protocol-Dependent").title()
        food = "With Fat / Meal" if m.get("with_food") is True else ("Fasted Preferred" if m.get("with_food") is False else "See Timing Rule")
        cards = "".join([
            kpi_card("Classification", cat, "text-emerald-400"),
            kpi_card("Elimination Half-Life", hl_str, "text-sky-300"),
            kpi_card("Circadian Window", win, "text-amber-300"),
            kpi_card("Absorption Rule", food, "text-white"),
        ])

        sections = []
        if e.get("primary_indication") or m.get("target_pathway"):
            ind = e.get("primary_indication", "")
            path = m.get("target_pathway", "")
            sections.append(panel_box(
                "Pharmacological Mechanism & Target Pathway",
                (f'<p class="text-sm text-zinc-200"><strong>Primary Indication:</strong> {html.escape(ind)}</p>' if ind else "")
                + (f'<p class="text-sm text-zinc-300"><strong>Target Pathway:</strong> {html.escape(path)}</p>' if path else ""),
            ))
        if m.get("timing_instruction") or e.get("timing_rule"):
            sections.append(panel_box(
                "Circadian Timing & Dosing Protocol",
                (f'<p class="text-sm text-emerald-300">{html.escape(m["timing_instruction"])}</p>' if m.get("timing_instruction") else "")
                + (f'<p class="text-sm text-zinc-200">{html.escape(e["timing_rule"])}</p>' if e.get("timing_rule") else ""),
                "border-emerald-500/30",
            ))
        warns = []
        if m.get("key_warning"):
            warns.append(m["key_warning"])
        warns.extend(e.get("critical_contraindications", []))
        if e.get("cyp_metabolism"):
            warns.append("CYP450 Metabolism: " + ", ".join(e["cyp_metabolism"]))
        if warns:
            whtml = "".join(f'<li class="text-sm text-rose-200">&bull; {html.escape(w)}</li>' for w in warns)
            sections.append(panel_box("Contraindications & Metabolic Traps", f'<ul class="space-y-1.5">{whtml}</ul>', "border-rose-500/30"))

        if mv["cross"]:
            for cv in mv["cross"]:
                brands = ", ".join(cv.get("us_canada", []) + cv.get("european_union", []) + cv.get("turkey", []))
                sections.append(panel_box(
                    f"International Brands: {cv.get('inn_name', '')}",
                    f'<p class="text-xs text-zinc-300 font-mono">{html.escape(brands)}</p>'
                    f'<p class="text-sm text-amber-300">{html.escape(str(cv.get("critical_fda_ema_alert", "")))}</p>',
                ))

        desc = f"Pharmacokinetic audit for {name} ({cat}). Optimal circadian window, half-life ({hl_str}), CYP450 interactions, and contraindication alerts."
        register_page(
            slug=f"compound-{name}",
            group="Compounds & Medications",
            h1=f"{name} — Interactions, Timing & Organ Load Audit",
            title=f"{name} Interactions, Half-Life & Timing Protocol | CabinetScan AI",
            desc=desc,
            badge=cat,
            tone="emerald",
            cards=cards,
            body="".join(sections),
        )

    # 4. Disease & Condition Contraindications (8)
    for dis in diseases:
        cond = dis.get("disease_condition", "Clinical Condition")
        sev = dis.get("severity", "HIGH")
        icd = dis.get("icd10", "")
        cards = "".join([
            kpi_card("ICD-10 Code", icd or "Clinical", "text-sky-300"),
            kpi_card("Risk Severity", sev, "text-rose-400" if sev == "CRITICAL" else "text-amber-400"),
            kpi_card("Avoided Compounds", str(len(dis.get("contraindicated_supplements", []))), "text-rose-300"),
            kpi_card("Rx Medications", str(len(dis.get("prescription_drugs_involved", []))), "text-emerald-400"),
        ])
        bad_list = "".join(f'<li class="text-sm text-rose-200">&bull; {html.escape(s)}</li>' for s in dis.get("contraindicated_supplements", []))
        rx_list = "".join(f'<li class="text-sm text-sky-200">&bull; {html.escape(r)}</li>' for r in dis.get("prescription_drugs_involved", []))
        body = "".join([
            panel_box("Contraindicated Supplements & Nutraceuticals", f'<ul class="space-y-1.5">{bad_list}</ul>', "border-rose-500/30"),
            panel_box("Affected Prescription Medications", f'<ul class="space-y-1.5">{rx_list}</ul>'),
            panel_box("Clinical Mechanism", f'<p class="text-sm text-zinc-200 leading-relaxed">{html.escape(dis.get("clinical_mechanism", ""))}</p>'),
            panel_box("Mandatory Protocol Rule", f'<p class="text-sm text-emerald-300 leading-relaxed font-medium">{html.escape(dis.get("mandatory_rule", ""))}</p>', "border-emerald-500/40"),
        ])
        register_page(
            slug=f"condition-{cond}",
            group="Condition Contraindications",
            h1=f"{cond} — Supplement & Medication Contraindications",
            title=f"{cond} (ICD-10 {icd}) Supplement Contraindications | CabinetScan AI",
            desc=clean_truncate(f"Supplements to avoid with {cond} (ICD-10 {icd}): {', '.join(dis.get('contraindicated_supplements', [])[:3])}. {dis.get('clinical_mechanism', '')}", 175),
            badge=f"{sev} · ICD-10 {icd}",
            tone="rose" if sev == "CRITICAL" else "amber",
            cards=cards,
            body=body,
        )

    # 5. Clinical Biomarkers (5)
    for bm in biomarkers:
        marker = bm.get("marker", "Biomarker")
        cards = "".join([
            kpi_card("Target Organ System", bm.get("organ", "Systemic"), "text-emerald-400"),
            kpi_card("Optimal Functional Range", bm.get("optimal_range", "Lab Reference"), "text-sky-300"),
            kpi_card("Audit Focus", "Organ Load", "text-amber-300"),
            kpi_card("Protocol Type", "Washout / Triage", "text-white"),
        ])
        body = "".join([
            panel_box("Clinical Significance in Stack Auditing", f'<p class="text-sm text-zinc-200 leading-relaxed">{html.escape(bm.get("clinical_significance", ""))}</p>'),
            panel_box("Mandatory Action on Elevation", f'<p class="text-sm text-amber-300 leading-relaxed font-medium">{html.escape(bm.get("action_on_elevation", ""))}</p>', "border-amber-500/40"),
        ])
        register_page(
            slug=f"biomarker-{marker}",
            group="Clinical Biomarkers",
            h1=f"{marker} — Organ Load & Supplement Impact Guide",
            title=f"{marker} Optimal Range & Supplement Elevation Protocol | CabinetScan AI",
            desc=clean_truncate(f"{bm.get('organ', '')} biomarker guide for {marker}. Optimal range: {bm.get('optimal_range', '')}. {bm.get('clinical_significance', '')}", 175),
            badge=bm.get("organ", "BIOMARKER"),
            tone="sky",
            cards=cards,
            body=body,
        )

    # 6. Prescription Drug Classes (8)
    for ck, cv in rx_classes.items():
        cname = cv.get("class_name", ck)
        drugs = cv.get("benchmark_drugs", [])
        traps = cv.get("critical_traps", [])
        cards = "".join([
            kpi_card("Therapeutic Class", cname.split("(")[0].strip(), "text-sky-300"),
            kpi_card("Benchmark Drugs", str(len(drugs)), "text-emerald-400"),
            kpi_card("Critical Traps", str(len(traps)), "text-rose-400"),
            kpi_card("Clinical Audit", "CYP / Transporter", "text-amber-300"),
        ])
        dlist = "".join(f'<li class="text-sm text-zinc-200">&bull; {html.escape(d)}</li>' for d in drugs)
        tlist = "".join(f'<li class="text-sm text-rose-200">&bull; {html.escape(t)}</li>' for t in traps)
        body = "".join([
            panel_box("Representative Medications in Class", f'<ul class="space-y-1.5">{dlist}</ul>'),
            panel_box("High-Severity Supplement Interaction Traps", f'<ul class="space-y-2">{tlist}</ul>', "border-rose-500/30"),
        ])
        register_page(
            slug=f"rx-class-{ck}",
            group="Prescription Drug Classes",
            h1=f"{cname} — Supplement & Nootropic Trap Audit",
            title=f"{cname} Supplement Interactions & Traps | CabinetScan AI",
            desc=clean_truncate(f"Critical supplement traps for {cname} ({', '.join(drugs[:3])}): {' '.join(traps)}", 175),
            badge="RX DRUG CLASS",
            tone="amber",
            cards=cards,
            body=body,
        )

    # 7. Medical Devices & Wearables (10)
    for dk, dv in devices.items():
        dname = dv.get("name", dk)
        cat = dv.get("category", "Medical Device")
        brands = dv.get("benchmark_brands", [])
        interfs = dv.get("contraindicated_compounds_and_interferences", [])
        cards = "".join([
            kpi_card("Device Category", cat, "text-sky-300"),
            kpi_card("Supported Hardware", str(len(brands)) + "+ Models", "text-emerald-400"),
            kpi_card("Documented Interferences", str(len(interfs)), "text-amber-400"),
            kpi_card("Telemetry Audit", "Active", "text-white"),
        ])
        blist = "".join(f'<span class="px-3 py-1 rounded-lg bg-black/50 border border-zinc-800 text-xs font-mono text-zinc-200">{html.escape(b)}</span>' for b in brands)
        ilist = "".join(
            f'<div class="bg-black/40 border border-amber-500/30 rounded-xl p-4 space-y-1.5">'
            f'<div class="flex items-center justify-between gap-2">'
            f'<span class="text-sm font-bold text-white">{html.escape(str(inf.get("compound", "")))}</span>'
            f'<span class="text-xs font-mono font-bold text-rose-400">{html.escape(str(inf.get("severity", "HIGH")))}</span>'
            f'</div>'
            f'<p class="text-xs text-zinc-300 leading-relaxed">{html.escape(str(inf.get("mechanism", "")))}</p>'
            + (f'<p class="text-xs text-emerald-300 font-mono">Mitigation: {html.escape(str(inf.get("mitigation", "")))}</p>' if inf.get("mitigation") else "")
            + "</div>"
            for inf in interfs
        )
        body = "".join([
            panel_box("Benchmark Devices & Sensors", f'<div class="flex flex-wrap gap-2">{blist}</div>'),
            panel_box("Compound & Supplement Interference Matrix", f'<div class="space-y-3">{ilist}</div>', "border-amber-500/30"),
        ])
        register_page(
            slug=f"device-{dk}",
            group="Medical Devices & Wearables",
            h1=f"{dname} — Supplement & Drug Interference Guide",
            title=f"{dname} Supplement Interference & Sensor Accuracy | CabinetScan AI",
            desc=f"How supplements and OTC medications distort {dname} ({', '.join(brands[:3])}) readings and hardware safety.",
            badge=cat,
            tone="sky",
            cards=cards,
            body=body,
        )

    # Write all pages
    guides_dir = ROOT / "guides"
    guides_dir.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(pages):
        same_group = [x for x in pages if x["group"] == p["group"] and x["slug"] != p["slug"]][:6]
        if len(same_group) < 3:
            same_group = [x for x in pages if x["slug"] != p["slug"]][:6]
        html_out = render_page(
            slug=p["slug"],
            group_label=p["group"],
            title=p["title"],
            h1=p["h1"],
            description=p["description"],
            badge=p["badge"],
            badge_tone=p["badge_tone"],
            cards_html=p["cards_html"],
            body_sections_html=p["body_sections_html"],
            related_items=same_group,
        )
        pdir = guides_dir / p["slug"]
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "index.html").write_text(html_out, encoding="utf-8")

    # Hub index: guides/index.html
    grouped = {}
    for p in pages:
        grouped.setdefault(p["group"], []).append(p)

    sections_html = []
    for grp, items in grouped.items():
        cards = "".join(
            f'<a href="{p["slug"]}/" class="block bg-[#0d121b] border border-zinc-800 hover:border-emerald-400/60 rounded-xl p-4 transition group">'
            f'<div class="text-[11px] font-mono text-emerald-400">{html.escape(p["badge"])}</div>'
            f'<div class="text-sm font-bold text-white group-hover:text-emerald-300 mt-1">{html.escape(p["h1"])}</div>'
            f"</a>"
            for p in items
        )
        sections_html.append(
            f'<section class="space-y-4">'
            f'<h2 class="text-xl font-black text-white border-b border-zinc-800 pb-2">{html.escape(grp)} <span class="text-xs font-mono text-emerald-400 ml-2">({len(items)} guides)</span></h2>'
            f'<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">{cards}</div>'
            f"</section>"
        )

    hub_canonical = f"{BASE_URL}/guides/"
    hub_title = f"Clinical Supplement Clash, Compound & Wearable Audit Guides ({len(pages)} Pages) | CabinetScan AI"
    hub_desc = f"Static pharmacological encyclopedia of {len(pages)} CabinetScan AI guides: drug-supplement clashes, circadian compound timing, disease contraindications, biomarkers, and CGM/wearable interferences."
    hub_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(hub_title)}</title>
  <meta name="description" content="{html.escape(hub_desc)}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{html.escape(hub_canonical)}">
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
  <style>body {{ background-color: #07090E; color: #f4f4f5; font-family: 'Inter', system-ui, sans-serif; }} .font-mono {{ font-family: 'JetBrains Mono', monospace; }}</style>
</head>
<body class="min-h-screen bg-[#07090E] text-zinc-100">
  <nav class="border-b border-white/10 bg-black/75 backdrop-blur-md sticky top-0 z-40">
    <div class="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
      <a href="../" class="font-extrabold tracking-tight text-white">CABINETSCAN<span class="text-emerald-400">.AI</span></a>
      <a href="../#drop-zone" class="px-4 py-2 rounded-lg bg-gradient-to-r from-emerald-500 to-teal-400 text-black font-extrabold text-xs uppercase tracking-wider">Scan Pill Shelf &rarr;</a>
    </div>
  </nav>
  <main class="max-w-6xl mx-auto px-4 py-12 space-y-10">
    <header class="space-y-3">
      <div class="inline-flex px-3 py-1 rounded-full bg-emerald-500/15 border border-emerald-500/40 text-emerald-400 text-xs font-mono font-bold uppercase">Clinical Pharmacology &amp; Biohacking Database</div>
      <h1 class="text-3xl sm:text-5xl font-black text-white">Clinical Clash, Compound &amp; Biomarker Guides ({len(pages)} Dossiers)</h1>
      <p class="text-sm sm:text-base text-zinc-300 max-w-3xl">Explore evidence-backed molecular clash mechanisms, CYP450 metabolic interactions, ICD-10 contraindications, organ biomarker thresholds, and wearable sensor interferences.</p>
    </header>
    {"".join(sections_html)}
  </main>
  <footer class="border-t border-white/10 bg-black/90 py-10 px-4 text-center text-xs text-zinc-500 font-mono">
    CABINETSCAN AI &bull; Autonomous Pharmacological Audit Engine &bull; <a href="../" class="text-emerald-400 hover:underline">Return to Pill Scanner</a>
  </footer>
</body>
</html>
"""
    (guides_dir / "index.html").write_text(hub_html, encoding="utf-8")

    # Sitemap
    urls = [
        (f"{BASE_URL}/", TODAY, "weekly", "1.0"),
        (f"{BASE_URL}/guides/", TODAY, "weekly", "0.95"),
        (f"{BASE_URL}/sample_cabinetscan_dossier.pdf", "2026-12-01", "monthly", "0.75"),
        (f"{BASE_URL}/terms.html", "2026-12-01", "yearly", "0.4"),
        (f"{BASE_URL}/privacy.html", "2026-12-01", "yearly", "0.4"),
        (f"{BASE_URL}/refund.html", "2026-12-01", "yearly", "0.4"),
    ]
    for p in pages:
        urls.append((f"{BASE_URL}/guides/{p['slug']}/", TODAY, "weekly", "0.85"))

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, prio in urls:
        xml_lines.extend([
            "  <url>",
            f"    <loc>{html.escape(loc)}</loc>",
            f"    <lastmod>{lastmod}</lastmod>",
            f"    <changefreq>{freq}</changefreq>",
            f"    <priority>{prio}</priority>",
            "  </url>",
        ])
    xml_lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")

    print(f"Generated {len(pages)} CabinetScan guide pages + hub index + sitemap ({len(urls)} URLs).")


if __name__ == "__main__":
    main()
