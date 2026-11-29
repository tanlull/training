"""Generate Track A/C/D Excel packs for TACC Claude workshop."""
import json
import random
from datetime import date

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUT = "/Users/tan/git/Training/TAAC/Lab_Data/"
NOTE = "⚠ ข้อมูลจำลองเพื่อการฝึกอบรมเท่านั้น ชื่อบริษัท บุคคล และตัวเลขทั้งหมดเป็นสมมุติ"
random.seed(7)
facts = {}


def write(path, sheets, money_cols=()):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for name, df in sheets.items():
            df.to_excel(xw, sheet_name=name, index=False, startrow=1)
    wb = load_workbook(path)
    fill = PatternFill("solid", fgColor="1F4E3D")
    for ws in wb.worksheets:
        ws["A1"] = NOTE
        ws["A1"].font = Font(bold=True, color="C0392B")
        for cell in ws[2]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = fill
            cell.alignment = Alignment(horizontal="center", wrap_text=True)
        for col in range(1, ws.max_column + 1):
            w = max(len(str(ws.cell(r, col).value or "")) for r in range(2, ws.max_row + 1))
            ws.column_dimensions[get_column_letter(col)].width = min(max(w + 2, 10), 60)
            hdr = str(ws.cell(2, col).value or "")
            if any(k in hdr for k in money_cols):
                for r in range(3, ws.max_row + 1):
                    ws.cell(r, col).number_format = "#,##0.00" if "USD" in hdr else "#,##0"
        ws.freeze_panes = "A3"
    wb.save(path)
    print("saved", path.split("/")[-1])


# ---------------------------------------------------------------- Track A
price = pd.DataFrame([
    ["NA-TT-3IN1-30", "Na-Arun Thai Tea 3in1", "25 g × 30 sachets × 12 packs", 19.80, 1450, 100, 12],
    ["NA-TTC-3IN1-30", "Na-Arun Thai Tea Coconut 3in1 (new)", "25 g × 30 sachets × 12 packs", 21.50, 1450, 100, 12],
    ["NA-GT-3IN1-30", "Na-Arun Green Milk Tea 3in1", "25 g × 30 sachets × 12 packs", 20.40, 1450, 100, 12],
    ["TV-BS-750", "TRIVA Brown Sugar Syrup", "750 ml × 12 bottles", 52.00, 1100, 50, 18],
    ["TV-TT-POW-1KG", "TRIVA Thai Tea Powder", "1 kg × 12 bags", 64.00, 1250, 50, 12],
], columns=["SKU", "Product", "Pack / Carton", "FOB Bangkok (USD/carton)", "Cartons per 20ft container",
            "MOQ (cartons/SKU)", "Shelf life (months)"])
leads = pd.DataFrame([
    ["Mekong Bloom Trading JSC", "Vietnam", "Ho Chi Minh City", "Food service distributor", 1800, 9, "Yes",
     "Coffee beans, syrups, dairy", "Na-Arun 3in1, TRIVA syrup", "Gulfood 2026", "2026-11-20",
     "Wants nationwide exclusivity 3 yrs; asks for marketing support"],
    ["Hanoi Leaf & Bean Co.", "Vietnam", "Hanoi", "Café chain (own 45 outlets)", 45, 4, "No",
     "Own-brand drinks", "TRIVA Thai Tea Powder", "LinkedIn inbound", "2026-10-02",
     "Small volume but fast decision; pays by LC"],
    ["KL Asia Gourmet Sdn Bhd", "Malaysia", "Kuala Lumpur", "Importer – Asian grocery", 320, 15, "Yes",
     "Thai & Japanese grocery", "Na-Arun full range", "Gulfood 2026", "2026-11-18",
     "Already carries a competing Thai tea brand under exclusive contract until 2027-06"],
    ["Penang Bubble Supply", "Malaysia", "Penang", "Bubble tea supplier", 600, 6, "No",
     "Tapioca pearls, syrups", "TRIVA syrup", "Distributor referral", "2026-09-15",
     "Requires Halal certificate for all SKUs"],
    ["Manila Café Partners Inc.", "Philippines", "Manila", "Food service distributor", 950, 11, "Yes",
     "Coffee, creamer, syrups", "Na-Arun 3in1", "Gulfood 2026", "2026-11-21",
     "New market for TACC; asks for FDA-PH registration support"],
], columns=["Company", "Country", "City", "Type", "Outlets served", "Years in business", "Cold chain",
            "Current categories", "Interested SKU", "Source", "Last contact", "Notes"])
write(OUT + "TrackA_Export_Pack.xlsx", {"PriceList_FOB": price, "Distributor_Leads": leads}, ("USD",))

# ---------------------------------------------------------------- Track C
spec = pd.DataFrame([
    ["Moisture (%)", "≤ 5.0"], ["Particle size D90 (µm)", "≤ 20"], ["Total Plate Count (CFU/g)", "≤ 10,000"],
    ["Yeast & Mold (CFU/g)", "≤ 100"], ["Lead (Pb, ppm)", "≤ 1.0"], ["Color", "Bright green, no yellowing"],
    ["Certification", "FSSC 22000 or ISO 22000 — must be valid on PO date"],
    ["Halal", "Required for SKUs exported to Malaysia"],
    ["Annual requirement", "2,400 kg"],
], columns=["Parameter", "Specification (Matcha powder, culinary grade)"])
sup = pd.DataFrame([
    ["Supplier A – Kyoto Green Co. (สมมุติ)", "Japan", 1150, 100, 45, "30 days", "FSSC 22000", "2027-08-31", "Yes",
     4.2, 15, 3200, 40, 0.3, "Bright green"],
    ["Supplier B – Yunnan Tea Source (สมมุติ)", "China", 690, 500, 30, "60 days", "FSSC 22000", "2026-09-30", "No",
     4.8, 18, 8500, 90, 0.8, "Green, slight yellow"],
    ["Supplier C – Siam Matcha Trading (สมมุติ)", "Japan/Thailand repack", 880, 200, 14, "45 days", "ISO 22000",
     "2027-03-31", "Yes", 5.6, 17, 4100, 60, 0.4, "Bright green"],
], columns=["Supplier", "Origin", "Price (THB/kg)", "MOQ (kg)", "Lead time (days)", "Payment term",
            "Food safety cert", "Cert expiry", "Halal", "Moisture (%)", "D90 (µm)", "TPC (CFU/g)",
            "Yeast & Mold (CFU/g)", "Pb (ppm)", "Color (lab)"])
sup["Annual cost at 2,400 kg (THB)"] = sup["Price (THB/kg)"] * 2400
write(OUT + "TrackC_Supplier_Quotes.xlsx", {"Spec": spec, "Quotes_and_Lab": sup}, ("THB",))
facts["trackC_annual"] = dict(zip(sup.Supplier, sup["Annual cost at 2,400 kg (THB)"]))

# ---------------------------------------------------------------- Track D
months = [date(2026, m, 1) for m in range(1, 10)]
lines = {
    ("Marketing", "Advertising – Online"): 900_000,
    ("Marketing", "Trade Shows & Events"): 350_000,
    ("Sales", "Travel – Export"): 280_000,
    ("Logistics", "Freight to DC"): 1_450_000,
    ("Logistics", "Warehouse Rental"): 620_000,
    ("IT", "SAP Consulting"): 600_000,
    ("IT", "Software Licenses"): 240_000,
    ("HR", "Training"): 180_000,
    ("HR", "Recruitment"): 120_000,
    ("Factory", "Electricity"): 1_100_000,
}
rows = []
for (dept, acct), base in lines.items():
    for m in months:
        b = base
        if acct == "Trade Shows & Events" and m.month == 2:
            b = 2_500_000
        if acct == "SAP Consulting" and m.month > 6:
            b = 0
        a = b * random.uniform(0.95, 1.05)
        if acct == "Trade Shows & Events" and m.month == 2:
            a = 3_400_000
        if acct == "Advertising – Online" and 3 <= m.month <= 6:
            a = b * 1.25
        if acct == "Freight to DC" and m.month >= 5:
            a = b * 1.09
        if acct == "SAP Consulting":
            a = 0 if m.month <= 3 else (1_200_000 if m.month <= 6 else 0)
        if acct == "Electricity" and m.month >= 4:
            a = b * 0.85
        if acct == "Training":
            a = b * 0.40
        if acct == "Travel – Export" and m.month >= 7:
            a = b * 1.30
        rows.append([m, dept, acct, round(b, -3), round(a, -3)])
bva = pd.DataFrame(rows, columns=["Month", "Department", "Account", "Budget (THB)", "Actual (THB)"])
summ = bva.groupby(["Department", "Account"])[["Budget (THB)", "Actual (THB)"]].sum()
summ["Var"] = summ["Actual (THB)"] - summ["Budget (THB)"]
summ["Var%"] = (summ["Var"] / summ["Budget (THB)"] * 100).round(1)
facts["trackD_bva"] = {f"{d}|{a}": [int(r["Budget (THB)"]), int(r["Actual (THB)"]), int(r.Var), r["Var%"]]
                       for (d, a), r in summ.iterrows()}
facts["trackD_total"] = [int(bva["Budget (THB)"].sum()), int(bva["Actual (THB)"].sum())]

quotes = pd.DataFrame([
    ["Vendor X – Fast Line Logistics (สมมุติ)", "4,200 บาท/เที่ยว (6 ล้อ, 600 ลัง/เที่ยว)",
     "บวก Fuel surcharge 8% เมื่อราคาดีเซลเฉลี่ยเกิน 33 บาท/ลิตร (ปัจจุบัน 33.5)", "1 ปี", "97%", "500,000 บาท/เที่ยว"],
    ["Vendor Y – Thai Cargo Plus (สมมุติ)", "6.50 บาท/ลัง",
     "ขั้นต่ำ 100,000 บาท/เดือน", "1 ปี", "91%", "300,000 บาท/เที่ยว"],
    ["Vendor Z – Eastern Truck Service (สมมุติ)", "3,600 บาท/เที่ยว + ค่าขึ้นลงสินค้า 1.20 บาท/ลัง",
     "สัญญา 2 ปี ยกเลิกก่อนกำหนดปรับ 3 เดือนของค่าบริการเฉลี่ย", "2 ปี", "95%", "1,000,000 บาท/เที่ยว"],
], columns=["Vendor", "Pricing", "Conditions", "Contract term", "On-time delivery (past 6 months)", "Cargo insurance"])
volume = pd.DataFrame([
    ["Low season (Jun–Sep)", 4, 12000], ["Normal", 5, 18000], ["Peak (Mar–May)", 3, 24000],
], columns=["Scenario", "Months per year", "Cartons per month"])
penalty = pd.DataFrame([["7-Eleven DC ปรับ 5,000 บาท ต่อเที่ยวที่ส่งช้ากว่าเวลานัด"],
                        ["ปริมาณต่อเที่ยว 600 ลัง (ทุก Vendor)"]], columns=["Notes"])
write(OUT + "TrackD_BackOffice_Pack.xlsx",
      {"Budget_vs_Actual_2026": bva, "Logistics_Quotes": quotes, "Logistics_Volume": volume, "Logistics_Notes": penalty},
      ("THB",))
wb = load_workbook(OUT + "TrackD_BackOffice_Pack.xlsx")
for r in range(3, wb["Budget_vs_Actual_2026"].max_row + 1):
    wb["Budget_vs_Actual_2026"].cell(r, 1).number_format = "yyyy-mm"
wb.save(OUT + "TrackD_BackOffice_Pack.xlsx")

# logistics answer
res = {}
for name, months_n, ctn in volume.itertuples(index=False):
    trips = ctn / 600
    x = trips * 4200 * 1.08
    y = max(ctn * 6.5, 100_000)
    z = trips * 3600 + ctn * 1.2
    late = {k: trips * (1 - ot) * 5000 for k, ot in (("X", .97), ("Y", .91), ("Z", .95))}
    res[name] = {"X": round(x), "Y": round(y), "Z": round(z),
                 "X+pen": round(x + late["X"]), "Y+pen": round(y + late["Y"]), "Z+pen": round(z + late["Z"]),
                 "months": months_n}
annual = {k: sum(v[k] * v["months"] for v in res.values()) for k in ("X", "Y", "Z", "X+pen", "Y+pen", "Z+pen")}
facts["trackD_logistics"] = res
facts["trackD_logistics_annual"] = annual
json.dump(facts, open("/private/tmp/claude-501/-Users-tan--claude-spares-spare-RXkQ9K/f679ac63-1395-4dbc-81a6-36c658dcac2b/scratchpad/xlsx_facts.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(facts, ensure_ascii=False, indent=1))
