"""Generate Lab 2A mock sales workbook for TACC Claude workshop."""
import json
import random
from datetime import date

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUT = "/Users/tan/git/Training/TAAC/Lab_Data/Lab2A_TACC_Sales_Mock_2025-2026.xlsx"
random.seed(2026)

MONTHS = [date(2025, m, 1) for m in range(1, 13)] + [date(2026, m, 1) for m in range(1, 11)]

# brand, business unit, channel, country, base THB/month, monthly growth, season, start, decline_from
COMBOS = [
    ("Cold Beverage Dispenser", "B2B Strategic Partner", "7-Eleven", "Thailand", 38e6, 0.003, "hot", None, None),
    ("All Café", "B2B Strategic Partner", "7-Eleven", "Thailand", 22e6, 0.010, None, None, None),
    ("7-Select Tea Sachet", "B2B Strategic Partner", "7-Eleven", "Thailand", 9e6, 0.005, None, None, None),
    ("Hot Beverage Dispenser", "B2B Strategic Partner", "Food Chain", "Thailand", 6e6, 0.008, None, None, None),
    ("Na-Arun", "B2C Own Brand", "Café & Restaurant", "Thailand", 10e6, 0.006, None, None, None),
    ("Na-Arun", "B2C Own Brand", "Modern Trade & Wholesale", "Thailand", 7e6, 0.002, None, None, None),
    ("Na-Arun", "B2C Own Brand", "Online (Shopee/Lazada)", "Thailand", 1.5e6, 0.030, None, None, None),
    ("TRIVA", "B2C Own Brand", "Café & Restaurant", "Thailand", 8e6, 0.012, None, None, None),
    ("TRIVA", "B2C Own Brand", "Online (Shopee/Lazada)", "Thailand", 1.2e6, 0.025, None, None, None),
    ("Hay Jelly", "B2C Own Brand", "7-Eleven", "Thailand", 5e6, 0.0, None, None, date(2025, 6, 1)),
    ("Hay Jelly", "B2C Own Brand", "Online (Shopee/Lazada)", "Thailand", 0.8e6, -0.015, None, None, None),
    ("Eight Plus", "B2C Own Brand", "7-Eleven", "Thailand", 1.5e6, 0.15, None, date(2026, 3, 1), None),
    ("Eight Plus", "B2C Own Brand", "Online (Shopee/Lazada)", "Thailand", 0.4e6, 0.12, None, date(2026, 3, 1), None),
    ("Cold Beverage Dispenser", "International", "7-Eleven", "Cambodia", 3.5e6, 0.010, "hot", None, None),
    ("All Café", "International", "7-Eleven", "Cambodia", 1.8e6, 0.015, None, None, None),
    ("TRIVA", "International", "7-Eleven", "Cambodia", 0.9e6, 0.010, None, None, None),
    ("Cold Beverage Dispenser", "International", "7-Eleven", "Laos", 0.6e6, 0.020, "hot", None, None),
    ("TRIVA", "International", "Thai Restaurant & Supermarket", "Malaysia", 1.2e6, 0.050, None, None, None),
    ("TRIVA", "International", "Online (Shopee/Lazada)", "Malaysia", 0.3e6, 0.060, None, None, None),
    ("Na-Arun", "International", "Café & Thai Restaurant", "Vietnam", 0.8e6, 0.035, None, None, None),
    ("Na-Arun", "International", "Thai Restaurant & Asian Grocer", "Australia", 0.7e6, 0.005, None, None, None),
    ("TRIVA", "International", "Thai Restaurant & Asian Grocer", "Australia", 0.5e6, -0.010, None, None, None),
]

GP = {"Cold Beverage Dispenser": 0.22, "All Café": 0.25, "7-Select Tea Sachet": 0.18,
      "Hot Beverage Dispenser": 0.24, "Na-Arun": 0.32, "TRIVA": 0.35, "Hay Jelly": 0.28, "Eight Plus": 0.40}
PRICE = {"Cold Beverage Dispenser": 1850, "All Café": 2200, "7-Select Tea Sachet": 960,
         "Hot Beverage Dispenser": 2400, "Na-Arun": 1150, "TRIVA": 1480, "Hay Jelly": 720, "Eight Plus": 1350}
SEASON_HOT = {3: 1.25, 4: 1.30, 5: 1.20, 11: 0.90, 12: 0.88}

rows = []
for brand, bu, ch, country, base, g, season, start, decline in COMBOS:
    for i, m in enumerate(MONTHS):
        if start and m < start:
            continue
        n = i if not start else (m.year - start.year) * 12 + m.month - start.month
        val = base * (1 + g) ** n
        if decline and m >= decline:
            k = (m.year - decline.year) * 12 + m.month - decline.month
            val = base * (1 - 0.025) ** (k + 1)
        if season == "hot":
            val *= SEASON_HOT.get(m.month, 1.0)
        val *= random.uniform(0.96, 1.04)
        sales = round(val, -3)
        margin = GP[brand] + (0.03 if bu == "International" else 0) + random.uniform(-0.01, 0.01)
        rows.append({
            "Month": m, "Year": m.year, "Quarter": f"Q{(m.month - 1) // 3 + 1}",
            "Brand": brand, "Business Unit": bu, "Channel": ch, "Country": country,
            "Units (cartons)": round(sales / PRICE[brand]),
            "Net Sales (THB)": sales, "Gross Profit (THB)": round(sales * margin, -3),
        })

clean = pd.DataFrame(rows)

# ---- answer-key facts from CLEAN data ----
facts = {}
c = clean
facts["total_2025"] = c[c.Year == 2025]["Net Sales (THB)"].sum()
ytd25 = c[(c.Year == 2025) & (c.Month.apply(lambda d: d.month) <= 10)]
ytd26 = c[c.Year == 2026]
facts["ytd_jan_oct_2025"] = ytd25["Net Sales (THB)"].sum()
facts["ytd_jan_oct_2026"] = ytd26["Net Sales (THB)"].sum()
by_brand = pd.DataFrame({
    "YTD25": ytd25.groupby("Brand")["Net Sales (THB)"].sum(),
    "YTD26": ytd26.groupby("Brand")["Net Sales (THB)"].sum(),
}).fillna(0)
by_brand["growth_%"] = (by_brand.YTD26 / by_brand.YTD25 - 1) * 100
by_country = pd.DataFrame({
    "YTD25": ytd25.groupby("Country")["Net Sales (THB)"].sum(),
    "YTD26": ytd26.groupby("Country")["Net Sales (THB)"].sum(),
})
by_country["growth_%"] = (by_country.YTD26 / by_country.YTD25 - 1) * 100
gp_brand = (ytd26.groupby("Brand")["Gross Profit (THB)"].sum() / ytd26.groupby("Brand")["Net Sales (THB)"].sum() * 100)

# targets 2026 (annual)
growth_target = {"Cold Beverage Dispenser": 0.05, "All Café": 0.12, "7-Select Tea Sachet": 0.06,
                 "Hot Beverage Dispenser": 0.10, "Na-Arun": 0.10, "TRIVA": 0.15, "Hay Jelly": 0.05}
fy25_brand = c[c.Year == 2025].groupby("Brand")["Net Sales (THB)"].sum()
targets = []
for b, v in fy25_brand.items():
    targets.append({"Brand": b, "FY2025 Actual (THB)": v, "Growth Target": growth_target[b],
                    "FY2026 Target (THB)": round(v * (1 + growth_target[b]), -5)})
targets.append({"Brand": "Eight Plus", "FY2025 Actual (THB)": 0, "Growth Target": None,
                "FY2026 Target (THB)": 45_000_000})
tdf = pd.DataFrame(targets)
ytd_t = tdf.set_index("Brand")["FY2026 Target (THB)"]
pace = (by_brand.YTD26 / (ytd_t * 10 / 12) * 100).round(1)

# ---- inject data-quality traps ----
dirty = clean.copy()
idx_outlier = dirty[(dirty.Brand == "Na-Arun") & (dirty.Channel == "Café & Restaurant") &
                    (dirty.Month == date(2026, 7, 1))].index[0]
orig_outlier = dirty.at[idx_outlier, "Net Sales (THB)"]
dirty.at[idx_outlier, "Net Sales (THB)"] = orig_outlier * 10
dup = dirty[(dirty.Brand == "TRIVA") & (dirty.Country == "Malaysia") &
            (dirty.Channel == "Thai Restaurant & Supermarket") & (dirty.Month == date(2026, 2, 1))]
dirty = pd.concat([dirty, dup]).sort_index(kind="stable").reset_index(drop=True)
blank_rows = dirty[(dirty.Brand == "Hot Beverage Dispenser") & (dirty.Year == 2026) &
                   (dirty.Month.apply(lambda d: d.month).isin([4, 5, 6]))].index
dirty.loc[blank_rows, "Gross Profit (THB)"] = None
idx_country = dirty[(dirty.Brand == "TRIVA") & (dirty.Channel == "Online (Shopee/Lazada)") &
                    (dirty.Country == "Malaysia") & (dirty.Month == date(2026, 8, 1))].index[0]
dirty.at[idx_country, "Country"] = "malaysia "
dirty = dirty.sort_values(["Month", "Business Unit", "Brand", "Channel"], kind="stable").reset_index(drop=True)

dictionary = pd.DataFrame([
    ("Month", "เดือนของยอดขาย (วันที่ 1 ของเดือน)"),
    ("Year / Quarter", "ปี ค.ศ. และไตรมาส"),
    ("Brand", "แบรนด์/กลุ่มสินค้า"),
    ("Business Unit", "B2B Strategic Partner / B2C Own Brand / International"),
    ("Channel", "ช่องทางขาย"),
    ("Country", "ประเทศที่ขาย"),
    ("Units (cartons)", "จำนวนขายเป็นลัง"),
    ("Net Sales (THB)", "ยอดขายสุทธิ (บาท)"),
    ("Gross Profit (THB)", "กำไรขั้นต้น (บาท)"),
    ("", ""),
    ("⚠ หมายเหตุ", "ข้อมูลจำลองเพื่อการฝึกอบรมเท่านั้น ไม่ใช่ตัวเลขจริงของ T.A.C. Consumer PCL."),
    ("ช่วงข้อมูล", "ม.ค. 2025 – ต.ค. 2026 (22 เดือน)"),
], columns=["Field", "คำอธิบาย"])

with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    dictionary.to_excel(xw, sheet_name="README", index=False)
    dirty.to_excel(xw, sheet_name="Sales", index=False)
    tdf.to_excel(xw, sheet_name="Targets_2026", index=False)

wb = load_workbook(OUT)
hdr = PatternFill("solid", fgColor="1F4E3D")
for ws in wb.worksheets:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = hdr
        cell.alignment = Alignment(horizontal="center")
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        width = max(len(str(ws.cell(r, col).value or "")) for r in range(1, min(ws.max_row, 200) + 1))
        ws.column_dimensions[letter].width = min(max(width + 2, 10), 70)
    ws.freeze_panes = "A2"
ws = wb["Sales"]
for r in range(2, ws.max_row + 1):
    ws.cell(r, 1).number_format = "yyyy-mm"
    for col in (8, 9, 10):
        ws.cell(r, col).number_format = "#,##0"
ws.auto_filter.ref = ws.dimensions
wt = wb["Targets_2026"]
for r in range(2, wt.max_row + 1):
    wt.cell(r, 2).number_format = "#,##0"
    wt.cell(r, 3).number_format = "0%"
    wt.cell(r, 4).number_format = "#,##0"
wb.save(OUT)

M = 1e6
report = {
    "rows_dirty": len(dirty),
    "total_2025_M": round(facts["total_2025"] / M, 1),
    "ytd25_M": round(facts["ytd_jan_oct_2025"] / M, 1),
    "ytd26_M": round(facts["ytd_jan_oct_2026"] / M, 1),
    "ytd_growth_%": round((facts["ytd_jan_oct_2026"] / facts["ytd_jan_oct_2025"] - 1) * 100, 1),
    "brand": {b: [round(r.YTD25 / M, 1), round(r.YTD26 / M, 1), None if r.YTD25 == 0 else round(r["growth_%"], 1)]
              for b, r in by_brand.iterrows()},
    "country": {k: [round(r.YTD25 / M, 1), round(r.YTD26 / M, 1), round(r["growth_%"], 1)] for k, r in by_country.iterrows()},
    "gp_%_2026": gp_brand.round(1).to_dict(),
    "pace_vs_target_%": pace.to_dict(),
    "outlier_orig_M": round(orig_outlier / M, 2),
    "outlier_dirty_M": round(orig_outlier * 10 / M, 2),
    "dup_sales_M": round(dup["Net Sales (THB)"].iloc[0] / M, 2),
    "cold_disp_TH_2025_by_month_M": [round(v / M, 1) for v in c[(c.Brand == "Cold Beverage Dispenser") & (c.Country == "Thailand") & (c.Year == 2025)]["Net Sales (THB)"]],
}
json.dump(report, open("/private/tmp/claude-501/-Users-tan--claude-spares-spare-RXkQ9K/f679ac63-1395-4dbc-81a6-36c658dcac2b/scratchpad/sales_facts.json", "w"), ensure_ascii=False, indent=1, default=str)
print(json.dumps(report, ensure_ascii=False, indent=1, default=str))
