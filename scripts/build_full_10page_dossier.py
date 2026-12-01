import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "sample_dossier.html"
PDF_FILE = ROOT / "sample_cabinetscan_dossier.pdf"

PAGES = []

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap');

@page {
  size: A4 portrait;
  margin: 0;
}

* {
  box-sizing: border-box;
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
  font-variant-numeric: normal tabular-nums;
}

body {
  margin: 0;
  padding: 0;
  background: #ffffff;
  color: #0f172a;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 13.2px;
  line-height: 1.54;
}

.page {
  width: 210mm;
  height: 297mm;
  padding: 13mm 15mm;
  position: relative;
  page-break-after: always;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
}

.page:last-child {
  page-break-after: auto;
}

.body-stack {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 0;
}

.body-stack p, .body-stack li {
  font-size: 12px !important;
  line-height: 1.58 !important;
}

.body-stack .table-custom {
  font-size: 11.4px !important;
}

.body-stack .table-custom td {
  padding: 10px 10px !important;
}

.bar-track {
  width: 100%;
  height: 9px;
  background: #e2e8f0;
  border-radius: 5px;
  overflow: hidden;
  margin-top: 4px;
}

.bar-fill {
  height: 100%;
  border-radius: 5px;
}

/* Header */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 9px;
  border-bottom: 2px solid #e2e8f0;
  position: relative;
  z-index: 10;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
}
.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, #059669, #0284c7);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  color: #ffffff;
  font-size: 15px;
}
.brand-title {
  font-size: 14px;
  font-weight: 800;
  color: #0f172a;
  letter-spacing: -0.01em;
}
.brand-ai {
  font-weight: 900;
  letter-spacing: 0.08em;
  color: #059669;
}
.brand-subtitle {
  font-size: 9px;
  color: #059669;
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  letter-spacing: 0.04em;
}
.header-meta {
  text-align: right;
  font-family: 'JetBrains Mono', monospace;
  font-size: 9px;
  color: #64748b;
  line-height: 1.35;
}

/* Footer */
.footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 8px;
  border-top: 1px solid #e2e8f0;
  font-size: 8.5px;
  color: #64748b;
  position: relative;
  z-index: 10;
}
.footer-brand {
  display: flex;
  align-items: center;
  gap: 8px;
}
.footer-avatar {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #ecfdf5;
  border: 1px solid #059669;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #059669;
  font-weight: 800;
  font-size: 10px;
}

/* Common UI */
.badge {
  display: inline-block;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.badge-crit { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }
.badge-warn { background: #fffbeb; color: #d97706; border: 1px solid #fde68a; }
.badge-ok { background: #ecfdf5; color: #059669; border: 1px solid #a7f3d0; }
.badge-cyan { background: #f0fdfa; color: #0284c7; border: 1px solid #bae6fd; }

.card {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 15px 18px;
  margin-bottom: 0;
  color: #334155;
}
.card-crit { background: #fff5f5; border: 1px solid #fecaca; color: #334155; }
.card-warn { background: #fffbeb; border: 1px solid #fde68a; color: #334155; }
.card-ok { background: #f0fdf4; border: 1px solid #bbf7d0; color: #334155; }

.table-custom {
  width: 100%;
  border-collapse: collapse;
  font-size: 11.4px;
  table-layout: fixed;
}
.table-custom th {
  background: #f1f5f9;
  color: #334155;
  font-weight: 800;
  text-align: left;
  padding: 10px 10px;
  border-bottom: 2px solid #cbd5e1;
  font-size: 9.6px;
  letter-spacing: 0.03em;
}
.table-custom td {
  padding: 9.5px 10px;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: middle;
  color: #334155;
  word-wrap: break-word;
  line-height: 1.48;
}

.card {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 13px 16px;
  margin-bottom: 0;
  color: #334155;
}
.card-crit { background: #fff5f5; border: 1px solid #fecaca; color: #334155; }
.card-warn { background: #fffbeb; border: 1px solid #fde68a; color: #334155; }
.card-ok { background: #f0fdf4; border: 1px solid #bbf7d0; color: #334155; }

.table-custom {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  table-layout: fixed;
}
.table-custom th {
  background: #f1f5f9;
  color: #334155;
  font-weight: 800;
  text-align: left;
  padding: 9px 9px;
  border-bottom: 2px solid #cbd5e1;
  font-size: 9.2px;
  letter-spacing: 0.03em;
}
.table-custom td {
  padding: 8.5px 9px;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: middle;
  color: #334155;
  word-wrap: break-word;
}
.td-nowrap {
  white-space: nowrap;
}

h2 { font-size: 18px; font-weight: 800; color: #0f172a; margin: 0 0 6px 0; letter-spacing: -0.01em; }
h3 { font-size: 14px; font-weight: 700; color: #0f172a; margin: 0 0 6px 0; }
p { margin: 0 0 7px 0; color: #334155; font-size: 12px; line-height: 1.56; }

/* Clean Tray Styling for Page 10 */
.tray-box {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 13px 16px;
  margin-bottom: 0;
}
.tray-row {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 9px 0;
  border-bottom: 1px solid #e2e8f0;
  font-size: 11.4px;
  line-height: 1.54;
}
.bar-track {
  width: 100%;
  height: 9px;
  background: #e2e8f0;
  border-radius: 5px;
  overflow: hidden;
  margin-top: 4px;
}
.bar-fill {
  height: 100%;
  border-radius: 5px;
}
.tray-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}
.tray-icon-ok { color: #059669; font-weight: 900; min-width: 20px; font-size: 12px; }
.tray-icon-stop { color: #dc2626; font-weight: 900; min-width: 20px; font-size: 12px; }
"""

def make_header(page_num, total=10, subtitle="CLINICAL PHARMACOLOGY AUDIT"):
    return f"""
    <div class="header">
      <div class="brand">
        <div class="brand-logo">CS</div>
        <div>
          <div class="brand-title">CabinetScan <span class="brand-ai">AI</span> &bull; Master Clinical Dossier</div>
          <div class="brand-subtitle">{subtitle}</div>
        </div>
      </div>
      <div class="header-meta">
        <div>CLIENT REF: [REDACTED_ZERO_KNOWLEDGE]</div>
        <div>ENGINE INTEGRITY: SHA-256 VERIFIED</div>
      </div>
    </div>
    """

def make_footer(page_num, total=10):
    return f"""
    <div class="footer">
      <div class="footer-brand">
        <div class="footer-avatar">CS</div>
        <span style="font-weight:600; color:#0f172a;">CabinetScan <span style="font-weight:800; color:#059669;">AI</span> &bull; Autonomous Pharmacokinetic Intelligence Engine</span>
      </div>
      <div style="text-align:right; font-family:'Plus Jakarta Sans', sans-serif;">
        <div style="font-size:7.5px; color:#64748b; font-weight:600;">INDEPENDENT AI PHARMACOKINETIC RESEARCH &bull; NOT A CLINICAL DIAGNOSIS &bull; DOES NOT REPLACE LICENSED HEALTHCARE CONSULTATIONS</div>
        <div style="font-size:8px; color:#475569; font-weight:700;">CONFIDENTIAL CLIENT AUDIT &bull; PAGE {page_num} OF {total}</div>
      </div>
    </div>
    """

# ----------------- PAGE 1: EXECUTIVE BRIEFING -----------------
PAGES.append(f"""
<div class="page">
  {make_header(1, 10, "SECTION 1 &bull; EXECUTIVE CLINICAL BRIEFING")}
  <div class="body-stack">
    
    <div style="background:#ecfdf5; border:1px solid #a7f3d0; border-radius:12px; padding:15px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
        <span class="badge badge-ok">ZERO-KNOWLEDGE LOCAL REDACTION</span>
        <span style="font-size:10px; color:#059669; font-weight:800;">PROTOCOL CONFIDENCE: 99.4%</span>
      </div>
      <h2>Executive Summary &amp; Stack Pharmacokinetics</h2>
      <p style="font-size:11.5px; line-height:1.6; color:#1e293b;">
        CabinetScan AI has completed a comprehensive multimodal molecular audit of your active oral supplement stack. 
        Using clinical pharmacokinetic models (CYP450 enzymatic clearance, apical enterocyte cation channel saturation via TRPM6/TRPM7 and TRPV6, and circadian hormonal rhythms), our engine audited 
        <strong>3 Severe Clashes</strong> across your regimen: <strong>Clash #1</strong> (Enterocyte Cation Channel Saturation: Mg vs Ca), <strong>Clash #2</strong> (HPA-Axis &amp; Thyroid Desensitization: Continuous Ashwagandha), and <strong>Clash #3</strong> (Fasted Lipophilic Malabsorption: D3+K2 &amp; Omega-3 without Lipids).
      </p>
    </div>

    <!-- 4 Key Metrics -->
    <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:10px;">
      <div class="card" style="text-align:center; margin:0;">
        <div style="font-size:9px; color:#64748b; font-weight:700;">TOTAL COMPOUNDS</div>
        <div style="font-size:24px; font-weight:900; color:#0f172a; margin:4px 0;">8</div>
        <div style="font-size:9.5px; color:#0284c7; font-weight:600;">All Bottles Classified</div>
      </div>
      <div class="card card-crit" style="text-align:center; margin:0;">
        <div style="font-size:9px; color:#dc2626; font-weight:700;">SEVERE CLASHES</div>
        <div style="font-size:24px; font-weight:900; color:#dc2626; margin:4px 0;">3</div>
        <div style="font-size:9.5px; color:#dc2626; font-weight:600;">Sections 3, 4, 5 Audited</div>
      </div>
      <div class="card card-warn" style="text-align:center; margin:0;">
        <div style="font-size:9px; color:#d97706; font-weight:700;">ABSORPTION LOSS</div>
        <div style="font-size:24px; font-weight:900; color:#d97706; margin:4px 0;">$145<span style="font-size:12px;">/mo</span></div>
        <div style="font-size:9.5px; color:#d97706; font-weight:600;">$1,740 Annual Waste</div>
      </div>
      <div class="card card-ok" style="text-align:center; margin:0;">
        <div style="font-size:9px; color:#059669; font-weight:700;">OPTIMIZED ABSORPTION</div>
        <div style="font-size:24px; font-weight:900; color:#059669; margin:4px 0;">+88%</div>
        <div style="font-size:9.5px; color:#059669; font-weight:600;">Post-Circadian Phasing</div>
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Bioavailability Recovery Profile: Baseline vs. Phased Regimen</h3>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; font-size:10px;">
        <div>
          <div style="display:flex; justify-content:space-between;"><span><strong>Current Uncoordinated Timing</strong></span><span style="color:#dc2626; font-weight:800;">~38% Effective Uptake</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:38%; background:#dc2626;"></div></div>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between;"><span><strong>3-Window Circadian Protocol</strong></span><span style="color:#059669; font-weight:800;">~92% Effective Uptake</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:92%; background:#059669;"></div></div>
        </div>
      </div>
    </div>

    <!-- Core Takeaway Card -->
    <div class="card" style="margin:0;">
      <h3>Priority Action Directives for Client</h3>
      <ul style="margin:0; padding-left:16px; color:#334155; font-size:11px; line-height:1.65;">
        <li><strong style="color:#dc2626;">Resolve Clash #1 (Halt Concurrent Magnesium &amp; Calcium):</strong> Enterocyte TRPM6/TRPM7 and TRPV6 channels become saturated, driving up to 82% of magnesium into unabsorbed fecal excretion.</li>
        <li><strong style="color:#d97706;">Resolve Clash #2 (Initiate 14-Day Adaptogen Washout):</strong> Unbroken 12-week Ashwagandha KSM-66 desensitizes glucocorticoid receptors and strains hepatic deiodinase; a 14-day clearance reset is mandated.</li>
        <li><strong style="color:#0284c7;">Resolve Clash #3 (Eliminate Fasted Lipophilic Ingestion):</strong> Vitamin D3+K2 and Omega-3 TG must move to lunch with dietary lipids for 3.4x greater mixed micelle formation and lymphatic absorption.</li>
      </ul>
    </div>

    <!-- Legal & Authenticity Bar -->
    <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:10px 13px; font-size:9.2px; color:#64748b;">
      AUTONOMOUS SOFTWARE ENGINE: CabinetScan AI Pharmacokinetic Engine (Local Client PII Redaction V4) &bull; MOLECULAR LITERATURE REFERENCE &bull; INFORMATIONAL USE ONLY &mdash; NOT A CLINICAL DIAGNOSIS OR EMERGENCY MEDICAL CARE.
    </div>

  </div>
  {make_footer(1, 10)}
</div>
""")

# ----------------- PAGE 2: INVENTORY OCR -----------------
PAGES.append(f"""
<div class="page">
  {make_header(2, 10, "SECTION 2 &bull; MULTIMODAL OCR DETECTED INVENTORY")}
  <div class="body-stack">
    <div>
      <h2>Detected Cabinet Inventory &amp; Compound Specs</h2>
      <p style="margin-bottom:6px;">Computer vision OCR scanned 8 individual supplement bottles with confirmed active chemical moieties, elemental potencies, and bioavailability tiers:</p>
    </div>
    
    <table class="table-custom">
      <colgroup>
        <col style="width: 22%;">
        <col style="width: 24%;">
        <col style="width: 24%;">
        <col style="width: 17%;">
        <col style="width: 13%;">
      </colgroup>
      <thead>
        <tr>
          <th>COMPOUND</th>
          <th>ACTIVE DOSE</th>
          <th>FORMULATION</th>
          <th>PRIMARY TARGET</th>
          <th>STATUS</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Magnesium Glycinate</strong></td>
          <td class="td-nowrap">400 mg Elemental</td>
          <td>Bisglycinate Chelate</td>
          <td>Slow-Wave Sleep / GABA</td>
          <td><span class="badge badge-warn">CLASH #1</span></td>
        </tr>
        <tr>
          <td><strong>Calcium Citrate</strong></td>
          <td class="td-nowrap">600 mg Elemental</td>
          <td>Organic Divalent Salt</td>
          <td>Bone Mineral Density</td>
          <td><span class="badge badge-crit">ANTAGONIST</span></td>
        </tr>
        <tr>
          <td><strong>Vitamin D3 + K2</strong></td>
          <td class="td-nowrap">5,000 IU / 100 mcg</td>
          <td>Cholecalciferol + MK-7</td>
          <td>Immune / Osteocalcin</td>
          <td><span class="badge badge-warn">CLASH #3</span></td>
        </tr>
        <tr>
          <td><strong>Omega-3 TG</strong></td>
          <td class="td-nowrap">2,000 mg (1,200 EPA)</td>
          <td>Re-esterified Triglyceride</td>
          <td>Cardiovascular Resolvins</td>
          <td><span class="badge badge-warn">CLASH #3</span></td>
        </tr>
        <tr>
          <td><strong>Ashwagandha KSM-66</strong></td>
          <td class="td-nowrap">600 mg Root Extract</td>
          <td>Full-Spectrum (5% Withan.)</td>
          <td>HPA Axis / Cortisol</td>
          <td><span class="badge badge-crit">CLASH #2</span></td>
        </tr>
        <tr>
          <td><strong>NMN (Sublingual)</strong></td>
          <td class="td-nowrap">500 mg Powder</td>
          <td>Nicotinamide Mononucleotide</td>
          <td>NAD+ Biosynthesis / SIRT1</td>
          <td><span class="badge badge-ok">OPTIMAL</span></td>
        </tr>
        <tr>
          <td><strong>Active B-Complex</strong></td>
          <td class="td-nowrap">1 Methylated Multi</td>
          <td>Methylfolate + Methyl-B12</td>
          <td>Cellular Methylation</td>
          <td><span class="badge badge-ok">HIGH POTENCY</span></td>
        </tr>
        <tr>
          <td><strong>L-Theanine</strong></td>
          <td class="td-nowrap">200 mg Pure</td>
          <td>Suntheanine Bio-Identical</td>
          <td>Alpha-Wave Sync</td>
          <td><span class="badge badge-ok">EXCELLENT</span></td>
        </tr>
      </tbody>
    </table>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:11px;">
      <div class="card" style="margin:0;">
        <h3>Tolerable Upper Intake Level (UL) Check</h3>
        <table class="table-custom" style="font-size:9.5px;">
          <thead><tr><th>Nutrient</th><th>Stack Dose</th><th>IOM Safe UL</th></tr></thead>
          <tbody>
            <tr><td>Supplemental Magnesium</td><td class="td-nowrap">400 mg</td><td>350 mg* (Glycinate tolerated)</td></tr>
            <tr><td>Total Calcium Intake</td><td class="td-nowrap">600 mg</td><td>2,500 mg/day Safe</td></tr>
            <tr><td>Cholecalciferol (D3)</td><td class="td-nowrap">5,000 IU</td><td>4,000&ndash;10,000 IU (Monitor 25-OH)</td></tr>
          </tbody>
        </table>
      </div>
      <div class="card" style="background:#ffffff; margin:0;">
        <h3>Pharmacokinetic Solubility &amp; Chelation Split</h3>
        <ul style="margin:0; padding-left:15px; font-size:10px; line-height:1.58; color:#334155;">
          <li><strong>Water-Soluble / Mucosal (2):</strong> Sublingual NMN + Active B-Complex (require fasted morning window).</li>
          <li><strong>Lipophilic LogP &gt; 7 (2):</strong> Vitamin D3+K2 &amp; Omega-3 TG (strictly require pancreatic lipase + bile salts).</li>
          <li><strong>Chelated Divalent Minerals (2):</strong> Mg Bisglycinate + Ca Citrate (must maintain &ge;4h separation).</li>
        </ul>
      </div>
    </div>

    <div class="card card-ok" style="margin:0;">
      <h3>Pharmacological Quality Assessment</h3>
      <p style="font-size:10.8px; line-height:1.58; margin:0;">
        The client has selected premium grade, methylated and chelated formulations with high raw material purity. However, <strong>pharmacological excellence is neutralized by uncoordinated administration timing</strong>. Separating incompatible transport channels unlocks up to 88% net absorption improvement without buying a single new bottle.
      </p>
    </div>
  </div>
  {make_footer(2, 10)}
</div>
""")

# ----------------- PAGE 3: CLASH #1 MAGNESIUM VS CALCIUM -----------------
PAGES.append(f"""
<div class="page">
  {make_header(3, 10, "SECTION 3 &bull; CLASH AUDIT #1 (ENTEROCYTE CATION CHANNEL SATURATION)")}
  <div class="body-stack">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h2>Clash #1: Enterocyte Cation Channel Competition</h2>
      <span class="badge badge-crit">SEVERITY: CRITICAL</span>
    </div>
    <div class="card card-crit" style="margin:0;">
      <h3 style="color:#dc2626;">Magnesium Glycinate (400 mg) VS Calcium Citrate (600 mg)</h3>
      <p style="font-size:11px; margin:0;"><strong>Molecular Pathway:</strong> Enterocyte Apical Channels (TRPM6 / TRPM7, TRPV6) &amp; Paracellular Claudin-16/19 Junctions.</p>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Mechanism of Kinetic Competition</h3>
      <p style="line-height:1.58; font-size:10.8px;">
        Both ionic Magnesium (Mg&sup2;&#8314;) and Calcium (Ca&sup2;&#8314;) utilize specialized enterocyte apical transport mechanisms in the duodenum and jejunum: 
        <strong>TRPM6 and TRPM7</strong> primarily mediate active Magnesium transport, while <strong>TRPV6</strong> mediates Calcium transport. Additionally, both divalent cations share passive paracellular electro-diffusion regulated by tight junction proteins <strong>claudin-16 and claudin-19</strong>.
      </p>
      <p style="line-height:1.58; font-size:10.5px; margin:0;">
        <em>Transporter Specificity Note:</em> While DMT1 (SLC11A2) predominantly handles transition metals (Fe&sup2;&#8314;, Zn&sup2;&#8314;), alkaline earth divalent ions create competitive electrochemical saturation at the microvillar border. Ingesting Calcium at 600 mg concurrently with 400 mg Magnesium suppresses Magnesium active transport efficiency.
      </p>
    </div>

    <div class="card" style="background:#f8fafc; border-color:#cbd5e1; margin:0;">
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; font-size:10.5px;">
        <div style="border-right:1px solid #e2e8f0; padding-right:12px;">
          <div style="color:#dc2626; font-weight:800;">CONCURRENT ADMINISTRATION:</div>
          <div style="margin-top:6px; color:#334155;">&bull; Calcium Absorption: ~74% Normal</div>
          <div style="color:#dc2626; font-weight:700;">&bull; Magnesium Absorption: ~18% (82% LOST)</div>
          <div class="bar-track" style="margin:6px 0;"><div class="bar-fill" style="width:18%; background:#dc2626;"></div></div>
          <div style="color:#64748b;">Result: 328 mg of elemental Magnesium passes unabsorbed into the colon, triggering osmotic bowel water draw.</div>
        </div>
        <div>
          <div style="color:#059669; font-weight:800;">CHRONO-SEPARATED (4+ HOURS):</div>
          <div style="margin-top:6px; color:#334155;">&bull; Calcium Absorption: 91% (Midday with food)</div>
          <div style="color:#059669; font-weight:700;">&bull; Magnesium Absorption: 94% (Bedtime fasted)</div>
          <div class="bar-track" style="margin:6px 0;"><div class="bar-fill" style="width:94%; background:#059669;"></div></div>
          <div style="color:#64748b;">Result: Restores NMDA receptor calm, parasympathetic heart-rate variability, and deep stage-3 sleep induction.</div>
        </div>
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Dietary Inhibitors to Avoid Around Bedtime Magnesium</h3>
      <p style="font-size:10.3px; margin:0; line-height:1.55;">
        Keep bedtime Magnesium separated by at least <strong>2 hours from high-phytate seeds/grains and casein dairy</strong> (yogurt, milk, cottage cheese), as dietary caseins and phytic acid chelate divalent Mg&sup2;&#8314; inside the gut lumen even when supplemental Calcium Citrate is shifted to lunch.
      </p>
    </div>

    <div class="card card-ok" style="margin:0;">
      <h3 style="color:#059669;">Mandatory Protocol Resolution</h3>
      <p style="font-size:10.8px; line-height:1.58; margin:0;">
        <strong>Step 1:</strong> Shift <strong>Calcium Citrate (600 mg)</strong> strictly to the <strong>12:30 PM Midday Lunch Meal</strong>.<br>
        <strong>Step 2:</strong> Shift <strong>Magnesium Glycinate (400 mg)</strong> strictly to <strong>22:15 PM Bedtime</strong> (empty stomach with 200 ml water).<br>
        <strong>Step 3:</strong> Maintain a minimum separation buffer of <strong>4 hours</strong> between all divalent mineral doses (Ca, Mg, Zn, Fe).
      </p>
    </div>
  </div>
  {make_footer(3, 10)}
</div>
""")

# ----------------- PAGE 4: CLASH #2 ASHWAGANDHA & THYROID -----------------
PAGES.append(f"""
<div class="page">
  {make_header(4, 10, "SECTION 4 &bull; CLASH AUDIT #2 (ENDOCRINE &amp; HEPATIC LOAD)")}
  <div class="body-stack">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h2>Clash #2: Adaptogen Desensitization &amp; Thyroid Stress</h2>
      <span class="badge badge-warn">SEVERITY: HIGH CONCERN</span>
    </div>
    <div class="card card-warn" style="margin:0;">
      <h3 style="color:#d97706;">Continuous 12-Week Ashwagandha (KSM-66 600 mg Daily)</h3>
      <p style="font-size:11px; margin:0;"><strong>Biological Target:</strong> Hypothalamic-Pituitary-Adrenal (HPA) Axis &amp; Hepatic Thyroid Hormone Deiodinase Conversion.</p>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Clinical Endocrinology &amp; LiverTox Mechanistic Review</h3>
      <p style="line-height:1.58; font-size:10.8px;">While Withaferin A and Withanolide glycosides are effective cortisol moderators during acute stress blocks, continuous daily intake beyond 8 consecutive weeks produces peripheral receptor desensitization and endocrine drift:</p>
      <ul style="padding-left:16px; font-size:10.5px; line-height:1.6; color:#334155; margin:4px 0 0 0;">
        <li><strong>Thyroid Up-Regulation:</strong> Unmonitored withanolides accelerate hepatic 5'-deiodinase conversion (Free T4 &rarr; Free T3), risking palpitations, heat intolerance, or rebound fatigue during discontinuation.</li>
        <li><strong>Idiosyncratic Transaminase Stress:</strong> Case safety literature (NIH LiverTox) associates prolonged uncycled botanical root extracts with transient mild elevations in ALT/AST enzymes.</li>
        <li><strong>Morning Cortisol Blunting:</strong> Chronically flattened AM cortisol awakens lethargic grogginess even after 8 hours in bed.</li>
      </ul>
    </div>

    <div class="card" style="margin:0;">
      <h3>Endocrine Receptor Sensitivity Cycling Model</h3>
      <table class="table-custom" style="font-size:9.8px;">
        <colgroup><col style="width:22%;"><col style="width:26%;"><col style="width:52%;"></colgroup>
        <thead><tr><th>Phase Window</th><th>Ashwagandha Dose</th><th>HPA Axis &amp; Thyroid Receptor Status</th></tr></thead>
        <tbody>
          <tr><td><strong>Current (Wk 12+)</strong></td><td><span class="badge badge-crit">PAUSE NOW</span></td><td>Glucocorticoid &amp; GABA-A receptor tolerance accumulated; flattening morning wakefulness drive.</td></tr>
          <tr><td><strong>Days 1&ndash;14 Reset</strong></td><td><span class="badge badge-warn">0 MG WASHOUT</span></td><td>Systemic clearance of withanolides; substitute non-hormonal L-Theanine (200 mg) for evening unwind.</td></tr>
          <tr><td><strong>Days 15+ Maintenance</strong></td><td><span class="badge badge-ok">5 ON / 2 OFF</span></td><td>Weekday stress buffering (Mon&ndash;Fri) with mandatory 48h weekend washout + 2-week break every 6 weeks.</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card card-ok" style="margin:0;">
      <h3 style="color:#059669;">Three-Phase Washout &amp; Substitution Protocol</h3>
      <p style="font-size:10.6px; line-height:1.58; margin:0;">
        <strong>Phase A (Days 1&ndash;14 Washout):</strong> Suspend Ashwagandha completely for 14 days to normalize baseline AM salivary cortisol awakening slope.<br>
        <strong>Phase B (Non-HPA Substitution):</strong> Rely on pure Suntheanine L-Theanine (200 mg) for GABAergic alpha-wave relaxation without hepatic CYP load.<br>
        <strong>Phase C (Pulsed Cycle Re-Entry):</strong> Resume at 5-Days-ON / 2-Days-OFF capping cycles strictly at 6 weeks before repeating a 14-day break.
      </p>
    </div>
  </div>
  {make_footer(4, 10)}
</div>
""")

# ----------------- PAGE 5: CLASH #3 & NEUROTRANSMITTER SYNERGY -----------------
PAGES.append(f"""
<div class="page">
  {make_header(5, 10, "SECTION 5 &bull; CLASH AUDIT #3 &amp; NEUROTRANSMITTER SYNERGY")}
  <div class="body-stack">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h2>Clash #3: Fasted Lipophilic Malabsorption &amp; Micellar Failure</h2>
      <span class="badge badge-warn">SEVERITY: MODERATE-HIGH</span>
    </div>

    <div class="card card-warn" style="margin:0;">
      <h3 style="color:#d97706;">Vitamin D3+K2 &amp; Omega-3 TG Ingested Fasted Without Dietary Lipids</h3>
      <p style="font-size:10.6px; line-height:1.54; margin:0;">
        <strong>Pharmacokinetic Bottleneck:</strong> Fat-soluble molecules (Cholecalciferol LogP 7.5, MK-7 LogP 9.8) require cholecystokinin-triggered gallbladder contraction and mixed micelle incorporation for lymphatic chylomicron transport. 
        Fasted ingestion bypasses bile acid secretion, resulting in high fecal loss. Moving both to the <strong>12:30 PM lipid-containing lunch meal drives a 3.4x bio-absorption gain</strong>.
      </p>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:11px;">
      <div class="card" style="background:#ffffff; margin:0;">
        <h3 style="color:#0284c7;">Dietary Lipid Threshold Calibration</h3>
        <table class="table-custom" style="font-size:9.6px;">
          <thead><tr><th>Meal Lipid Intake</th><th>Micellar D3 Uptake</th></tr></thead>
          <tbody>
            <tr><td>0g (Black Coffee Fasted)</td><td style="color:#dc2626; font-weight:700;">~22% Baseline</td></tr>
            <tr><td>5g (Light Egg/Snack)</td><td style="color:#d97706; font-weight:700;">~58% Moderate</td></tr>
            <tr><td>12g&ndash;18g (Olive Oil / Fish / Avocado)</td><td style="color:#059669; font-weight:700;">~91% Peak</td></tr>
          </tbody>
        </table>
      </div>
      <div class="card" style="margin:0;">
        <h3 style="color:#7c3aed;">Neurotransmitter Night Synergy</h3>
        <p style="font-size:10.2px; line-height:1.54; margin:0;">
          L-Theanine crosses the blood-brain barrier via LAT1 transporters (~30 min post-dose), dampening excitatory glutamate signaling while boosting alpha oscillations. Paired with unbound Magnesium Glycinate at 22:15 PM, sleep latency shortens without next-day grogginess.
        </p>
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Stacking Adjustments &amp; Audit Disposition Matrix</h3>
      <table class="table-custom" style="margin-top:6px;">
        <colgroup>
          <col style="width: 30%;"><col style="width: 24%;"><col style="width: 46%;">
        </colgroup>
        <thead>
          <tr><th>COMPOUND</th><th>AUDIT DECISION</th><th>PHARMACOKINETIC RATIONALE</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Ashwagandha KSM-66 (600 mg)</strong></td>
            <td><span class="badge badge-crit">14-DAY WASHOUT</span></td>
            <td>Unbroken 12-week exposure blunts cortisol feedback; mandates receptor washout.</td>
          </tr>
          <tr>
            <td><strong>Calcium Citrate (600 mg)</strong></td>
            <td><span class="badge badge-warn">MOVED TO 12:30 PM</span></td>
            <td>Removes competitive TRPM6/7 enterocyte channel inhibition against evening Mg.</td>
          </tr>
          <tr>
            <td><strong>Vitamin D3+K2 &amp; Omega-3 TG</strong></td>
            <td><span class="badge badge-cyan">MOVED TO LUNCH</span></td>
            <td>Pairs lipophilic Cholecalciferol &amp; EPA/DHA with 15g dietary fat &amp; bile emulsification.</td>
          </tr>
          <tr>
            <td><strong>Active B-Complex</strong></td>
            <td><span class="badge badge-warn">AM FASTED ONLY</span></td>
            <td>Methyl-B12 &amp; P-5-P elevate daytime catecholamines; exclude after 13:00 to guard deep sleep.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
  {make_footer(5, 10)}
</div>
""")

# ----------------- PAGE 6: HEPATIC CYP450 & RENAL LOAD -----------------
PAGES.append(f"""
<div class="page">
  {make_header(6, 10, "SECTION 6 &bull; HEPATIC CYP450 CLEARANCE &amp; RENAL FILTRATION")}
  <div class="body-stack">
    <div>
      <h2>Liver Cytochrome P450 &amp; Kidney Filtration Load Architecture</h2>
      <p style="margin:0;">Mapping Phase-I hepatic enzyme competition, Phase-II conjugation reserve, and glomerular osmotic clearance across all 8 compounds:</p>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
      <div class="card" style="margin:0;">
        <h3 style="color:#0284c7;">Hepatic CYP3A4 &amp; Hydroxylation</h3>
        <p style="font-size:10.4px; color:#334155; line-height:1.54; margin:0;">
          Vitamin D3 undergoes hepatic 25-hydroxylation (CYP2R1/CYP27A1), while polyphenols and adaptogen withanolides route through CYP3A4 and Phase-II UGT glucuronidation. Removing chronic Ashwagandha drops competitive enzyme load by ~34%.
        </p>
      </div>
      <div class="card" style="margin:0;">
        <h3 style="color:#059669;">Renal Osmotic &amp; Chelate Clearance</h3>
        <p style="font-size:10.4px; color:#334155; line-height:1.54; margin:0;">
          Excess water-soluble B-vitamins (riboflavin, methylfolate) and citrate counter-ions clear cleanly via glomeruli when fluid volume stays between <strong>2.8 and 3.2 Liters daily</strong>, guarding against urinary calcium salt crystallization.
        </p>
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Cytochrome P450 &amp; Conjugation Substrate Matrix</h3>
      <table class="table-custom" style="margin-top:6px; font-size:9.8px;">
        <colgroup><col style="width:22%;"><col style="width:24%;"><col style="width:20%;"><col style="width:34%;"></colgroup>
        <thead><tr><th>Enzyme / Pathway</th><th>Primary Stack Substrates</th><th>Clearance Load</th><th>Clinical Safety Interaction Note</th></tr></thead>
        <tbody>
          <tr><td><strong>CYP2R1 / VDR Axis</strong></td><td>Cholecalciferol (D3)</td><td><span class="badge badge-ok">LOW LOAD</span></td><td>Requires Magnesium as cofactor for enzymatic 25-OH activation.</td></tr>
          <tr><td><strong>CYP3A4 / UGT1A1</strong></td><td>Ashwagandha Withanolides</td><td><span class="badge badge-warn">PAUSED 14D</span></td><td>Washout clears shared Phase-I competition with exogenous meds.</td></tr>
          <tr><td><strong>MTHFR / COMT Pool</strong></td><td>Methylfolate, Methyl-B12</td><td><span class="badge badge-ok">OPTIMAL</span></td><td>Supports SAMe donor pool without niacin-amide methyl trapping.</td></tr>
          <tr><td><strong>TRPM6 / CaSR Renal</strong></td><td>Ca Citrate, Mg Glycinate</td><td><span class="badge badge-ok">BALANCED</span></td><td>Dividing AM/Noon/PM doses avoids post-prandial hypercalciuria.</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card" style="margin:0;">
      <h3>Organ Workload Distribution Profile (Post-Protocol Rebalancing)</h3>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; font-size:10px; margin-top:4px;">
        <div>
          <div style="display:flex; justify-content:space-between;"><span><strong>Baseline Hepatic Enzyme Burden</strong></span><span style="color:#d97706; font-weight:800;">68% Load Index</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:68%; background:#f59e0b;"></div></div>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between;"><span><strong>Optimized Washout Clearance Index</strong></span><span style="color:#059669; font-weight:800;">34% Load (-34% Drop)</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:34%; background:#059669;"></div></div>
        </div>
      </div>
    </div>

    <div class="card card-ok" style="margin:0;">
      <h3>Safety Margin &amp; Hydration Prescription</h3>
      <p style="font-size:10.6px; line-height:1.58; margin:0;">
        Pairing divalent mineral separation with adaptogen washout reduces hepatic/renal clearance stress by <strong>34%</strong>. Target <strong>500 ml plain filtered water upon waking</strong> plus <strong>2.5 L steadily across waking hours</strong> (tapering 90 min before bed).
      </p>
    </div>
  </div>
  {make_footer(6, 10)}
</div>
""")

# ----------------- PAGE 7: 3-WINDOW CIRCADIAN SCHEDULE -----------------
PAGES.append(f"""
<div class="page">
  {make_header(7, 10, "SECTION 7 &bull; THREE-WINDOW CIRCADIAN CHRONO-SCHEDULE")}
  <div class="body-stack">
    <div>
      <h2>Master Circadian Supplement Protocol</h2>
      <p style="margin:0;">Chronobiological timetable aligning gastric pH, cortisol awakening response, meal bile release, and nocturnal slow-wave sleep:</p>
    </div>

    <!-- Window 1: Morning -->
    <div class="card" style="border-left:4px solid #10b981; margin:0;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
        <h3 style="color:#059669; margin:0;">WINDOW 1 &bull; 07:30 AM (MORNING &bull; FASTED)</h3>
        <span class="badge badge-ok">CELLULAR ENERGY &amp; METHYLATION</span>
      </div>
      <p style="font-size:10.2px; color:#64748b; margin-bottom:5px;">Take with 400 ml room-temperature water on waking. Separate hot coffee by 30 minutes to protect mucosally absorbed peptides.</p>
      <div style="font-size:10.5px; color:#0f172a; line-height:1.58;">
        &bull; <strong>NMN Sublingual (500 mg):</strong> Hold under tongue 90 seconds for direct mucosal capillary uptake (SIRT1 circadian gene alignment).<br>
        &bull; <strong>Active Methylated B-Complex (1 capsule):</strong> Co-factor replenishment supporting mitochondrial ATP without disrupting evening melatonin.
      </div>
    </div>

    <!-- Window 2: Midday -->
    <div class="card" style="border-left:4px solid #0284c7; margin:0;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
        <h3 style="color:#0284c7; margin:0;">WINDOW 2 &bull; 12:30 PM (MIDDAY &bull; WITH LUNCH MEAL)</h3>
        <span class="badge badge-cyan">LIPOPHILIC ABSORPTION &amp; BONE MATRIX</span>
      </div>
      <p style="font-size:10.2px; color:#64748b; margin-bottom:5px;">Administer mid-meal alongside 15g+ healthy dietary fats (olive oil, avocado, pasture eggs, or wild fish) to maximize bile secretion.</p>
      <div style="font-size:10.5px; color:#0f172a; line-height:1.58;">
        &bull; <strong>Vitamin D3 + K2 (5,000 IU / 100 mcg MK-7):</strong> Mixed micelle transport elevates systemic uptake ~340% vs fasted dosing.<br>
        &bull; <strong>Omega-3 TG (2,000 mg / 1,200 mg EPA):</strong> Emulsifies cleanly into midday lipids; eliminates gastric fish burps.<br>
        &bull; <strong>Calcium Citrate (600 mg):</strong> Absorbed mid-day with clean 9+ hour separation from evening Magnesium Glycinate.
      </div>
    </div>

    <!-- Window 3: Bedtime -->
    <div class="card" style="border-left:4px solid #8b5cf6; margin:0;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
        <h3 style="color:#7c3aed; margin:0;">WINDOW 3 &bull; 22:15 PM (BEDTIME &bull; PRE-SLEEP BUFFER)</h3>
        <span class="badge" style="background:#f5f3ff; color:#7c3aed; border:1px solid #ddd6fe;">GABA ACTIVATION &amp; SLOW-WAVE SLEEP</span>
      </div>
      <p style="font-size:10.2px; color:#64748b; margin-bottom:5px;">Administer 30&ndash;45 minutes before lights out on an empty stomach with 200 ml room-temperature water.</p>
      <div style="font-size:10.5px; color:#0f172a; line-height:1.58;">
        &bull; <strong>Magnesium Glycinate (400 mg):</strong> Uncontested TRPM6/TRPM7 apical channel access for deep slow-wave sleep &amp; muscle recovery.<br>
        &bull; <strong>L-Theanine (200 mg):</strong> Smooths residual sympathetic beta brainwave chatter without hangover sedation.
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Physiological &amp; Medication Spacing Guardrails</h3>
      <table class="table-custom" style="font-size:9.6px;">
        <thead><tr><th>If Taking Common Daily Items</th><th>Mandatory Timing Buffer vs. This Stack</th></tr></thead>
        <tbody>
          <tr><td><strong>Thyroid Rx (Levothyroxine) / Iron</strong></td><td>Maintain strictly &ge;4 hours apart from Midday Calcium Citrate &amp; Bedtime Magnesium.</td></tr>
          <tr><td><strong>Morning Coffee / Green Tea Tannins</strong></td><td>Separate 45 minutes from non-heme minerals to preserve ~60% chelate bioavailability.</td></tr>
        </tbody>
      </table>
    </div>
  </div>
  {make_footer(7, 10)}
</div>
""")

# ----------------- PAGE 8: BIOMARKER TARGETS -----------------
PAGES.append(f"""
<div class="page">
  {make_header(8, 10, "SECTION 8 &bull; CONCIERGE LONGEVITY BIOMARKER TARGETS")}
  <div class="body-stack">
    <div>
      <h2>Recommended Concierge Laboratory Biomarkers (90-Day Audit)</h2>
      <p style="margin:0;">Validate internal efficacy and hepatic/renal safety at Day 90 using the longevity reference ranges below (share with your physician):</p>
    </div>

    <table class="table-custom">
      <colgroup>
        <col style="width: 28%;"><col style="width: 24%;"><col style="width: 48%;">
      </colgroup>
      <thead>
        <tr><th>BIOMARKER PANEL</th><th>LONGEVITY TARGET</th><th>CLINICAL INTERPRETATION &amp; STACK FEEDBACK</th></tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>ALT &amp; AST (Transaminases)</strong></td>
          <td class="td-nowrap"><strong>&lt; 22 U/L</strong></td>
          <td>Confirms zero hepatocellular stress following adaptogen washout and cycled re-entry.</td>
        </tr>
        <tr>
          <td><strong>eGFR &amp; Cystatin-C</strong></td>
          <td class="td-nowrap"><strong>&gt; 95 mL/min</strong></td>
          <td>High-sensitivity glomerular filtration confirmation independent of lean muscle mass.</td>
        </tr>
        <tr>
          <td><strong>Free T3 / Free T4 Ratio</strong></td>
          <td class="td-nowrap"><strong>0.30 &ndash; 0.35</strong></td>
          <td>Verifies balanced peripheral thyroid deiodinase kinetics post-Ashwagandha cycling.</td>
        </tr>
        <tr>
          <td><strong>25-OH Vitamin D (Serum)</strong></td>
          <td class="td-nowrap"><strong>55 &ndash; 75 ng/mL</strong></td>
          <td>Validates lunch fat-emulsified cholecalciferol uptake vs prior fasted plateau.</td>
        </tr>
        <tr>
          <td><strong>RBC Magnesium &amp; Calcium</strong></td>
          <td class="td-nowrap"><strong>5.6 &ndash; 6.4 mg/dL</strong></td>
          <td>Intracellular RBC Magnesium reflects tissue saturation far better than serum Mg alone.</td>
        </tr>
        <tr>
          <td><strong>hs-CRP &amp; Homocysteine</strong></td>
          <td class="td-nowrap"><strong>&lt; 0.5 &bull; &lt; 8.0 &micro;mol/L</strong></td>
          <td>Confirms systemic endothelial calm and adequate methylated B-vitamin status.</td>
        </tr>
      </tbody>
    </table>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
      <div class="card card-warn" style="margin:0;">
        <h3 style="color:#b45309;">Critical Pre-Lab Interference Warning (72h Rule)</h3>
        <p style="font-size:10.2px; line-height:1.55; margin:0;">
          <strong>Hold Active B-Complex for 72 Hours Before Venipuncture:</strong> Biotin contained in B-Complex stacks artificially distorts immunoassay lab platforms for Thyroid (TSH/Free T4) and cardiac troponin, creating false abnormal lab reports. Pause B-Complex 3 full days before blood draw.
        </p>
      </div>
      <div class="card" style="background:#ffffff; margin:0;">
        <h3>Standardized Phlebotomy Draw Window</h3>
        <ul style="margin:0; padding-left:15px; font-size:10px; line-height:1.58; color:#334155;">
          <li><strong>Time of Draw:</strong> Strictly 07:45 &ndash; 08:30 AM (within 60 min of waking) for clean AM Cortisol &amp; Testosterone comparability.</li>
          <li><strong>Fasted Window:</strong> 12 hours water-only fast prior; pause morning NMN until immediately post-draw.</li>
          <li><strong>Hydration:</strong> Drink 500 ml plain water 45 minutes pre-draw for accurate hematocrit.</li>
        </ul>
      </div>
    </div>

    <div class="card card-ok" style="margin:0;">
      <h3 style="color:#059669;">Day-90 Audit Benchmark Review Protocol</h3>
      <p style="font-size:10.5px; line-height:1.56; margin:0;">
        Once follow-up labs return above 55 ng/mL 25-OH Vitamin D, adjust maintenance D3+K2 from 5,000 IU down to 2,000&ndash;3,000 IU daily with physician sign-off to hold optimal plateau year-round.
      </p>
    </div>
  </div>
  {make_footer(8, 10)}
</div>
""")

# ----------------- PAGE 9: WASHOUT & PHASING PROTOCOL -----------------
PAGES.append(f"""
<div class="page">
  {make_header(9, 10, "SECTION 9 &bull; WASHOUT &amp; CYCLING CALENDAR")}
  <div class="body-stack">
    <div>
      <h2>14-Day Reset Calendar &amp; Weekly Execution Schedule</h2>
      <p style="margin:0;">Execute this phased reset plan to re-sensitize HPA/endocrine receptors while keeping daily adherence effortless:</p>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
      <div class="card card-warn" style="margin:0;">
        <h3 style="color:#d97706;">Days 1&ndash;14: Cellular Washout Window</h3>
        <p style="font-size:10.4px; line-height:1.56; margin:0;">
          &bull; <strong>Pause:</strong> Ashwagandha KSM-66 completely (14 days).<br>
          &bull; <strong>Continue:</strong> Morning NMN + B-Complex, Lunch D3/K2 + Omega-3 + Calcium, Night Mg + Theanine.<br>
          &bull; <strong>Hydrate:</strong> 3.0L water daily for smooth renal clearance.
        </p>
      </div>
      <div class="card card-ok" style="margin:0;">
        <h3 style="color:#059669;">Days 15+: Pulsed Longevity Cycling</h3>
        <p style="font-size:10.4px; line-height:1.56; margin:0;">
          &bull; <strong>5-Days-ON / 2-Days-OFF:</strong> Take adaptogens Mon&ndash;Fri; rest Saturday &amp; Sunday.<br>
          &bull; <strong>Quarterly Washout:</strong> Every 12 weeks run a 7-day full reset taking only nighttime Magnesium Glycinate.<br>
          &bull; <strong>Zero Receptor Tolerance:</strong> Preserves baseline responsiveness year-round.
        </p>
      </div>
    </div>

    <div class="card" style="background:#ffffff; margin:0;">
      <h3>Weekly 7-Day Adherence Matrix (Days 15+ Steady-State Template)</h3>
      <table class="table-custom" style="margin-top:6px; font-size:9.6px;">
        <thead><tr><th>Window</th><th>Mon &ndash; Fri Active Block</th><th>Sat &ndash; Sun Reset Days</th><th>Key Purpose</th></tr></thead>
        <tbody>
          <tr><td><strong>07:30 AM Fasted</strong></td><td>NMN 500mg + Active B-Complex</td><td>NMN 500mg Only (B-Complex Pause*)</td><td>Mitochondrial NAD+ + Neural Cleanse</td></tr>
          <tr><td><strong>12:30 PM Lunch</strong></td><td>D3+K2 + Omega-3 TG + Ca Citrate</td><td>D3+K2 + Omega-3 TG + Ca Citrate</td><td>Lipophilic Micelle Uptake + Bone Mass</td></tr>
          <tr><td><strong>18:00 PM / Dinner</strong></td><td><em>Ashwagandha 600mg (Post-Reset Only)</em></td><td><span class="badge badge-warn">OFF DAY (0 MG)</span></td><td>Prevents HPA &amp; Thyroid Desensitization</td></tr>
          <tr><td><strong>22:15 PM Bedtime</strong></td><td>Mg Glycinate 400mg + L-Theanine</td><td>Mg Glycinate 400mg + L-Theanine</td><td>Continuous Slow-Wave NREM Recovery</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card" style="background:#f0fdf4; border:1px solid #bbf7d0; margin:0;">
      <h3 style="color:#059669;">Annual Economic Efficiency Breakdown ($1,880 Client Value)</h3>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px; font-size:10.3px; line-height:1.52;">
        <div>
          <strong style="color:#0f172a;">1. Systemic Absorption Recovery ($1,740 / Year):</strong><br>
          Resolving Magnesium/Calcium transporter competition and shifting lipophilic D3+K2/Omega-3 to lunch recovers <strong>$145/month ($1,740/year)</strong> in active bioavailability previously lost.
        </div>
        <div>
          <strong style="color:#0f172a;">2. Pulsed Cycling Supply Savings ($140 / Year):</strong><br>
          Moving Ashwagandha to 5-Days-ON / 2-Days-OFF with quarterly washouts cuts annual refills from 12 to 8 bottles ($420 &rarr; $280), saving <strong>$140 direct cash/year</strong>.
        </div>
      </div>
    </div>
  </div>
  {make_footer(9, 10)}
</div>
""")

# ----------------- PAGE 10: ACTION PLAN & ASSISTANT DIRECTIVE -----------------
PAGES.append(f"""
<div class="page">
  {make_header(10, 10, "SECTION 10 &bull; EXECUTIVE DIRECTIVE &amp; VERIFICATION")}
  <div class="body-stack">
    
    <div>
      <h2>Executive Action Checklist &amp; Assistant Directive</h2>
      <p style="font-size:11px; margin:0;">Turnkey tray organization instructions for personal execution or household staff pill-organizer setup:</p>
    </div>

    <div class="tray-box" style="margin:0;">
      <h3 style="color:#059669; margin-bottom:8px;">Cabinet Reorganization Tray Protocol</h3>
      
      <div class="tray-row">
        <span class="badge badge-ok" style="min-width:68px; text-align:center;">TRAY A</span>
        <div>
          <strong>MORNING FASTED (07:30 AM &bull; Water Glass / Desk):</strong><br>
          <span style="color:#334155;">NMN Sublingual (500 mg) + Active Methyl B-Complex (1 capsule) &bull; Hold coffee 30 min post-sublingual.</span>
        </div>
      </div>

      <div class="tray-row">
        <span class="badge badge-cyan" style="min-width:68px; text-align:center;">TRAY B</span>
        <div>
          <strong>MIDDAY LUNCH (12:30 PM &bull; Kitchen / Dining Table):</strong><br>
          <span style="color:#334155;">Vitamin D3+K2 (5,000 IU / 100 mcg) + Omega-3 TG (2,000 mg) + Calcium Citrate (600 mg) w/ healthy meal fat.</span>
        </div>
      </div>

      <div class="tray-row">
        <span class="badge" style="min-width:68px; text-align:center; background:#f5f3ff; color:#7c3aed; border:1px solid #ddd6fe;">TRAY C</span>
        <div>
          <strong>BEDTIME PRE-SLEEP (22:15 PM &bull; Nightstand):</strong><br>
          <span style="color:#334155;">Magnesium Glycinate (400 mg) + L-Theanine (200 mg) &bull; Empty stomach 35 minutes pre-sleep.</span>
        </div>
      </div>

      <div class="tray-row">
        <span class="badge badge-crit" style="min-width:68px; text-align:center;">PAUSE 14D</span>
        <div>
          <strong>ARCHIVED STORAGE &bull; 14-DAY WASHOUT (Upper Pantry):</strong><br>
          <span style="color:#dc2626; font-weight:600;">Ashwagandha KSM-66 (600 mg) &mdash; Pause 14 days for receptor reset; reintroduce Mon&ndash;Fri only on Day 15.</span>
        </div>
      </div>
    </div>

    <div class="card" style="margin:0;">
      <h3>Digital Companion Tools Included With Dossier</h3>
      <p style="font-size:10.4px; line-height:1.58; color:#334155; margin:0;">
        &bull; <strong>Apple / Google Calendar Sync (.ics):</strong> Recurring reminders configured for 07:30, 12:30, and 22:15 intake windows.<br>
        &bull; <strong>Assistant Executive Directive Export:</strong> One-click summary formatted for WhatsApp or email sharing.<br>
        &bull; <strong>Physician Lab Prep Export:</strong> Reference biomarkers (Section 8) ready to share prior to Day-90 blood panel draw.
      </p>
    </div>

    <div style="border:1px solid #cbd5e1; border-radius:10px; padding:11px 14px; background:#f8fafc; display:flex; justify-content:space-between; align-items:center;">
      <div>
        <div style="font-weight:800; font-size:11.5px; color:#0f172a;">CabinetScan <span style="color:#059669; font-weight:900;">AI</span> Pharmacokinetic Engine</div>
        <div style="font-size:9.2px; color:#64748b;">Automated Molecular Literature Reference &bull; Local Zero-Knowledge Engine V4</div>
        <div style="font-size:8px; color:#64748b; margin-top:2px; font-family:'JetBrains Mono', monospace;">SHA-256 INTEGRITY: 8A4F91B7C2E50D6341FA89C02D183749E7B235F90A1E4C7D58129B6F84C31E92</div>
      </div>
      <div style="text-align:right;">
        <span class="badge badge-ok" style="font-size:9.5px; padding:5px 10px;">SPECIMEN AUDIT VERIFIED</span>
      </div>
    </div>

    <div style="padding:9px 12px; background:#fff5f5; border:1px solid #fecaca; border-radius:8px; text-align:center;">
      <div style="font-weight:700; color:#dc2626; font-size:9.5px; text-transform:uppercase; letter-spacing:0.04em; margin-bottom:2px;">
        EDUCATIONAL &amp; INFORMATIONAL REFERENCE NOTICE
      </div>
      <div style="font-size:8.8px; color:#334155; line-height:1.45;">
        Synthesized from public pharmacological literature for educational research and organizational purposes only. 
        Does not constitute a medical diagnosis, prescription, or clinical treatment plan, and is not a HIPAA-regulated medical record system. Always consult a licensed clinician before altering supplements or medications.
      </div>
    </div>

  </div>
  {make_footer(10, 10)}
</div>
""")

# Compile full HTML
full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CabinetScan AI - Master Clinical Dossier (10 Pages)</title>
<style>
{CSS}
</style>
</head>
<body>
{"".join(PAGES)}
</body>
</html>
"""

HTML_FILE.write_text(full_html, encoding="utf-8")
print(f"[+] 10-Page Master Clinical Dossier HTML written to {HTML_FILE}")

edge_bin = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
cmd = [
    edge_bin,
    "--headless",
    "--disable-gpu",
    f"--print-to-pdf={PDF_FILE.resolve()}",
    "--no-pdf-header-footer",
    str(HTML_FILE.resolve())
]
print("[*] Compiling 10-Page PDF via Microsoft Edge Headless...")
subprocess.run(cmd, check=True)
print(f"[+++] SUCCESS! Exactly 10-Page PDF compiled: {PDF_FILE} ({PDF_FILE.stat().st_size} bytes)")
for target in [
    Path(r"C:\Users\İBO\.gemini\antigravity\scratch\hse-english-site\sample_cabinetscan_dossier.pdf"),
    ROOT / "lib" / "pdfs" / "sample_cabinetscan_dossier.pdf",
    Path(r"C:\Users\İBO\.copilot\repos\lambospec-ai\lib\pdfs\sample_cabinetscan_dossier.pdf"),
    Path(r"C:\Users\İBO\.copilot\repos\rolex-counterfeit-detector-chronospec\lib\pdfs\sample_cabinetscan_dossier.pdf"),
]:
    shutil.copy2(PDF_FILE, target)
    print(f"  -> Synced to {target}")
