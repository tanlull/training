# Claude AI Hands-on Workshop for TACC (T.A.C. Consumer PCL)

**รูปแบบ:** Workshop เน้นลงมือทำ 3 ชั่วโมง (สัดส่วน Hands-on ~70%)
**ผู้เรียน:** พนักงาน TACC ที่มี Claude subscription อยู่แล้ว
**เป้าหมาย:** จบคลาสแล้วผู้เรียนแต่ละคนมี (1) Prompt ที่ใช้กับงานจริงของตัวเองได้ทันที (2) Claude Project ของทีม 1 อัน (3) Use case อย่างน้อย 3 เรื่องที่จะใช้ต่อในสัปดาห์ถัดไป

---

## 1. บริบทลูกค้า (จากเว็บไซต์ tacconsumer.com)

| หัวข้อ | สิ่งที่พบ | นำมาใช้ในคลาสอย่างไร |
|---|---|---|
| ธุรกิจ | ผลิต/จัดหา/จัดจำหน่าย ชา กาแฟ เครื่องดื่ม Lifestyle และ Health & Wellness ทั้ง B2B และ B2C | โจทย์ทุก Lab อิงสินค้า/ลูกค้าจริงของ TACC |
| B2B | Strategic Partner กับ CP All: ตู้กดเครื่องดื่มเย็นใน 7-Eleven, All Café, ตู้เครื่องดื่มร้อนในเชนร้านอาหาร, 7-Select | Lab การเขียนข้อเสนอ/สรุปประชุม Key Account |
| แบรนด์ B2C | ณ อรุณ (Na-Arun), TRIVA, Café Vision, Hay Jelly, Eight Plus | Lab การตลาด, เนื้อหาเปิดตัวรสชาติใหม่ |
| ต่างประเทศ | กัมพูชา ลาว มาเลเซีย เวียดนาม ออสเตรเลีย, ออกงาน Gulfood | Lab Market research + อีเมลหาดิสทริบิวเตอร์ (ไทย/อังกฤษ) |
| License Business | TACC Character: Rilakkuma (San-X), Bellygom, Mochi Mochi Panda, Warbie Yama, Dogplease, Yale ฯลฯ | Lab ข้อเสนอ Co-branding + ข้อควรระวังเรื่อง IP |
| R&D / QA / โรงงาน | Strategic R&D Team, โรงงานบ้านบึง ชลบุรี, FSSC 22000 / ISO 22000 / HACCP / GMP | Lab SOP, Checklist, เปรียบเทียบ Supplier |
| Governance | CG 5 ดาว, ESG100, CAC, นโยบาย Information Security และ PDPA, Carbon Footprint | Module Responsible AI ผูกกับนโยบายของบริษัทเอง |
| Digital | ใช้ SAP (กับ NETIZEN), เคยขึ้นเวที SAP NOW AI Tour 2025 | วาง Claude เป็น "ผู้ช่วยงานความรู้" คู่กับระบบ SAP ไม่ใช่มาแทน |
| ฝ่ายงาน | ขายในประเทศ, ขายต่างประเทศ, การตลาด, จัดซื้อ, HR/ธุรการ, R&D/QA, Licensing, IR/บัญชี | ใช้แบ่ง Breakout Track ใน Module 4 |

> หมายเหตุ: ไม่พบสื่อการสอนด้าน AI/Claude บนเว็บไซต์ (ลิงก์ "base training resource" ที่ให้มาเป็นหน้าแรกของเว็บบริษัท) หากมีชุดสื่อเดิม ส่งลิงก์มาเพื่อปรับให้สอดคล้อง

---

## 2. ตารางเวลา (180 นาที)

| เวลา | Module | Hands-on |
|---|---|---|
| 0:00–0:15 | 0. Kick-off & Setup check | ✔ |
| 0:15–0:40 | 1. Prompt ให้ได้งาน (Thai business prompting) | Lab 1 |
| 0:40–1:15 | 2. ทำงานกับไฟล์และข้อมูล | Lab 2 |
| 1:15–1:25 | พัก | |
| 1:25–2:00 | 3. Projects & Artifacts: สร้าง "ผู้ช่วยประจำทีม" | Lab 3 |
| 2:00–2:35 | 4. Breakout ตามสายงาน (เลือก 1 Track) | Lab 4 |
| 2:35–2:50 | 5. ใช้ AI อย่างรับผิดชอบ (PDPA, IP, Fact-check) | Quiz |
| 2:50–3:00 | Showcase + Action Plan | ✔ |

---

## 3. รายละเอียดแต่ละ Module

### Module 0: Kick-off & Setup check (15 นาที)
- เช็กการ Login, ประเภท Plan (Pro / Team / Enterprise), เปิดฟีเจอร์ที่ต้องใช้ (File upload, Web search, Artifacts, การสร้างไฟล์)
- แนะนำหน้าจอ: Chat, Projects, การเลือก Model, Settings (ภาษา, Profile preferences)
- **Warm-up (5 นาที):** ให้ทุกคนพิมพ์ "อธิบายงานของฉันในฝ่าย ___ ที่ TACC แล้วเสนอ 5 งานที่ AI ช่วยได้" แล้วแชร์ในกลุ่ม 2–3 คำตอบ

### Module 1: Prompt ให้ได้งาน (25 นาที)
**เนื้อหา (10 นาที)**
- โครง Prompt 5 ส่วน: **บทบาท → บริบท → งานที่ต้องการ → รูปแบบผลลัพธ์ → ข้อจำกัด**
- เทคนิคที่ใช้ได้ทันที: ให้ตัวอย่าง, ให้ถามกลับก่อนตอบ ("ถามฉันก่อน 3 ข้อ"), สั่งแก้ทีละรอบ (Iterate), กำหนดภาษา/โทน (ไทยทางการ, อังกฤษธุรกิจ)
- Before/After: Prompt สั้น ๆ vs Prompt ครบโครง

**Lab 1 (15 นาที):** ปรับ Prompt ที่ไม่ดีให้ดีขึ้น แล้วเทียบผล
1. ร่างอีเมลแจ้งทีม Category ของ 7-Eleven เรื่องเลื่อนวันส่งสินค้าเมนูใหม่ใน All Café
2. ตอบข้อร้องเรียนร้านคาเฟ่ที่สั่ง TRIVA แล้วได้รับสินค้าช้า (โทนสุภาพ รักษาความสัมพันธ์)
3. สรุปประชุม (วางโน้ตดิบ) เป็น Action items + ผู้รับผิดชอบ + Deadline

### Module 2: ทำงานกับไฟล์และข้อมูล (35 นาที)
**เนื้อหา (8 นาที):** อัปโหลด Excel/CSV/PDF/รูปภาพ, ให้ Claude วิเคราะห์ ทำกราฟ หาข้อสังเกต, ข้อจำกัด (ต้องตรวจตัวเลขเสมอ)

**Lab 2 (27 นาที):** ใช้ **ข้อมูลจำลอง** (ผู้สอนเตรียม ห้ามใช้ข้อมูลจริงที่เป็นความลับ)
- **2A ยอดขาย (Excel):** ยอดขายรายเดือน แยกแบรนด์ (ณ อรุณ / TRIVA / All Café / Hay Jelly) × ช่องทาง (7-Eleven, Food chain, Café, Online, Export) × ประเทศ
  - หาแบรนด์/ช่องทางที่โตและหดตัว, ทำกราฟ, เขียน Executive summary 5 บรรทัด
  - ต่อยอด: ให้สร้างเป็นไฟล์ Excel/PowerPoint สรุปผล
- **2B เอกสารยาว (PDF):** สรุปรายงานประจำปี / One Report (56-1) ของบริษัทที่เปิดเผยต่อสาธารณะ → ทำ Q&A 10 ข้อ, ดึงเป้าหมายด้านความยั่งยืน
- **2C รูปภาพ:** ถ่ายรูปฉลาก/เมนูหน้าร้าน → ให้ถอดข้อความ ตรวจคำผิด แปลเป็นอังกฤษ/เวียดนาม

### Module 3: Projects & Artifacts (35 นาที)
**เนื้อหา (10 นาที)**
- **Projects** = พื้นที่งานที่มี "Custom instructions + Knowledge files" ใช้ซ้ำได้ ไม่ต้องอธิบายบริบทใหม่ทุกครั้ง
- **Artifacts** = ผลงานที่แก้ต่อได้ (เอกสาร, ตาราง, หน้าเว็บ, แผนภาพ, Mini app)

**Lab 3 (25 นาที):** สร้าง Project ชื่อ **"TACC Brand Assistant"**
1. ใส่ Instructions: ข้อมูลบริษัท, โทนแบรนด์, กลุ่มลูกค้า, ภาษาที่ใช้, สิ่งที่ห้ามพูด (เช่น Health claim ที่ อย. ไม่อนุญาต)
2. ใส่ Knowledge: Product fact sheet (จำลอง), Brand guideline สั้น ๆ
3. สั่งงานจริงใน Project:
   - แคปชันโซเชียล 3 แบบ (Facebook / Instagram / TikTok) สำหรับเปิดตัวรสชาติใหม่ของ ณ อรุณ
   - เมนูการ์ดสำหรับร้านคาเฟ่ที่ใช้ TRIVA (ไทย + อังกฤษ)
   - Artifact: One-page product sheet หรือ Landing page ของ Eight Plus
4. แชร์ Project ให้เพื่อนในทีม (ถ้าเป็น Team/Enterprise plan)

### Module 4: Breakout ตามสายงาน (35 นาที) — เลือก 1 Track
แต่ละ Track มี Prompt template ให้ แล้วผู้เรียนนำงานจริงของตัวเองมาลองต่อ (ใช้ข้อมูลที่ไม่ลับ)

| Track | ผู้เรียน | โจทย์ Hands-on |
|---|---|---|
| **A. Sales & Export** | ขายในประเทศ, ขายต่างประเทศ, Strategic Partner | ใช้ Web search/Research ศึกษาตลาดคาเฟ่และร้านอาหารไทยในเวียดนาม/มาเลเซีย → สรุปคู่แข่ง ราคา ช่องทาง; ร่างอีเมลแนะนำสินค้าถึงดิสทริบิวเตอร์ (อังกฤษ); เตรียมเอกสาร Pitch สำหรับงาน Gulfood |
| **B. Marketing & Licensing** | การตลาด, TACC Character, PR/Event | แผนแคมเปญ Co-branding ตัวละคร × สินค้า (Timeline, Channel, KPI); ร่าง Proposal ให้ Brand partner; ไอเดีย Pop-up/Event; ตรวจข้อความให้ไม่ละเมิด Brand guideline ของเจ้าของลิขสิทธิ์ |
| **C. R&D / QA / Operations** | R&D, QA, โรงงาน, Supply chain | ร่าง SOP การตรวจรับวัตถุดิบ; Checklist ตาม FSSC 22000 / GMP; ตารางเปรียบเทียบ Supplier (ราคา, MOQ, Lead time, Certification); ไอเดียสูตร/รสชาติใหม่จากเทรนด์ Health & Wellness |
| **D. Back Office** | HR/ธุรการ, จัดซื้อ, บัญชี/การเงิน, IR | HR: Job description + คำถามสัมภาษณ์, สรุปนโยบายเป็น FAQ พนักงาน; จัดซื้อ: เปรียบเทียบใบเสนอราคา 3 เจ้า; การเงิน: วิเคราะห์ Variance งบ vs จริง (ข้อมูลจำลอง); IR: ร่างคำตอบ Q&A นักลงทุนจากงบที่เปิดเผยแล้ว |

**ผลลัพธ์ของ Module นี้:** ผลงาน 1 ชิ้น + Prompt ที่บันทึกลง Prompt Library ของทีม

### Module 5: ใช้ AI อย่างรับผิดชอบ (15 นาที)
- **ข้อมูลอะไรห้ามใส่:** ข้อมูลส่วนบุคคล (PDPA), สูตรการผลิต, ราคา/สัญญากับคู่ค้า (เช่น CP All), ข้อมูลภายในก่อนเปิดเผยต่อตลาดหลักทรัพย์ → ผูกกับนโยบาย Information Security และนโยบายคุ้มครองข้อมูลส่วนบุคคลของ TACC
- **Fact-check:** ตัวเลข, กฎหมาย/ข้อกำหนด อย., Health claim ต้องตรวจจากแหล่งจริง
- **ลิขสิทธิ์ตัวละคร:** ภาพ/ข้อความเกี่ยวกับตัวละครที่ได้ License ต้องผ่าน Approval ของ Licensor เสมอ
- **Human-in-the-loop:** AI ร่าง คนตัดสินใจและรับผิดชอบ
- **Quiz 5 ข้อ** (สถานการณ์: "แบบนี้ใส่ Claude ได้ไหม?")

### Showcase + Action Plan (10 นาที)
- ตัวแทน 1 คน/Track โชว์ผลงาน 2 นาที
- ทุกคนเขียน **3 Use case ที่จะใช้สัปดาห์หน้า** + เวลาที่คาดว่าจะประหยัดได้
- แจก Prompt Cheat Sheet และลิงก์ Prompt Library

---

## 4. สิ่งที่ต้องเตรียมก่อนคลาส

**ฝั่งผู้สอน**
- [ ] แบบสำรวจก่อนเรียน: ฝ่าย, ระดับการใช้ AI, Plan ที่ใช้, งานที่อยากให้ AI ช่วย 3 อย่าง
- [ ] ชุดข้อมูลจำลอง: Sales Excel, Product fact sheet, ใบเสนอราคา 3 ใบ, งบ vs จริง, โน้ตประชุม
- [ ] เอกสารสาธารณะ: One Report / รายงานความยั่งยืนของ TACC (PDF)
- [ ] Prompt template ของทั้ง 4 Track (ไทย/อังกฤษ)
- [ ] สไลด์ + Prompt Cheat Sheet 1 หน้า
- [ ] Prompt Library กลาง (Google Sheet / SharePoint)

**ฝั่งลูกค้า (TACC)**
- [ ] ยืนยัน Plan ของ Claude (Pro / Team / Enterprise) และฟีเจอร์ที่ Admin เปิดให้ (Web search, Connectors, การสร้างไฟล์)
- [ ] รายชื่อผู้เรียนแยกตามฝ่าย (ใช้จัด Track)
- [ ] ผู้เรียนนำ Laptop มา, Login Claude ไว้ล่วงหน้า, Wi-Fi ที่ใช้งาน claude.ai ได้
- [ ] ฝ่าย IT/Compliance ยืนยันว่าข้อมูลประเภทใดใช้ได้ในคลาส

---

## 5. ผลลัพธ์ที่ลูกค้าได้รับ
1. ผู้เรียนเขียน Prompt แบบมีโครงสร้างได้ และรู้วิธีสั่งแก้ทีละรอบ
2. วิเคราะห์ไฟล์ Excel/PDF และสร้างเอกสาร/สไลด์จาก Claude ได้
3. Claude Project ของทีม 1 อัน (เช่น TACC Brand Assistant) พร้อมใช้ต่อ
4. Prompt Library แยกตามฝ่าย
5. Use case backlog ของแต่ละคน → ใช้ติดตามผลหลังคลาส 2–4 สัปดาห์

## 6. ข้อเสนอเพิ่มเติม (Optional)
- **Follow-up 1 ชั่วโมง (2–4 สัปดาห์หลังคลาส):** รีวิว Use case จริง, แก้ Prompt ที่ยังไม่ได้ผล
- **Advanced session:** Connectors (Google Drive/Gmail/SharePoint), Skills, ระบบอัตโนมัติ สำหรับ Champion ของแต่ละฝ่าย
- **AI Usage Guideline ของบริษัท:** ร่างร่วมกับฝ่าย IT/Compliance จากสิ่งที่ได้ใน Module 5
