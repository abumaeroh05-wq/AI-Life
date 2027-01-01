# AI Life — ALB-001 (V0.1.1)

ต้นแบบ Artificial Life ที่มี AI เพียงหนึ่งตัวชื่อ ALB-001 ใช้ Neural Network ขนาดเล็กที่เขียนด้วย NumPy และเรียนรู้ด้วย Q-Learning จาก reward ที่ได้รับ ไม่เรียกใช้ ChatGPT, Claude, OpenAI, Anthropic, LLM หรือ AI API ภายนอก และไม่ต้องใช้ API key

## ความสามารถ

- จำลอง AI หนึ่งตัวในบ้าน 3D ผ่านเว็บเบราว์เซอร์
- รับข้อมูลสังเกตการณ์เป็นตัวเลข 26 ค่า
- เลือกการกระทำพื้นฐาน 7 แบบ เช่น รอ เดิน แตะวัตถุ และพัก
- ใช้ epsilon-greedy และ experience replay เพื่อเรียนรู้จากผลลัพธ์
- มีค่าจำลองพลังงาน ความอยากรู้อยากเห็น ความหิว mood valence arousal และ frustration ซึ่งไม่ใช่หลักฐานว่ามีความรู้สึกจริง
- ผู้เล่นให้ reward เชิงบวกหรือลบกับการกระทำล่าสุดได้
- บันทึกน้ำหนัก Neural Network โลก และประสบการณ์ด้วย NumPy/SQLite ในเครื่อง

## ข้อจำกัด

นี่เป็นการทดลองเรียนรู้งานแคบ ๆ ไม่ใช่ AGI หรือจิตใจมนุษย์ AI ยังไม่เข้าใจภาษา ภาพจากกล้อง เสียง หรือสังคมมนุษย์ โมเดลทารกในฉากเป็น procedural mesh เพื่อทดลอง ไม่ใช่โมเดลมนุษย์สมจริงที่ rig แล้ว

## สิ่งที่ต้องติดตั้ง

- Python 3.11 ขึ้นไป
- Node.js 20 ขึ้นไป
- npm

## วิธีเปิดใช้งาน

เปิด Terminal แรก:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

เปิด Terminal ที่สอง:

```bash
cd frontend
npm install
npm run dev
```

เปิด URL ที่ Vite แสดง (ปกติคือ http://localhost:5173) หรือ Windows ใช้ไฟล์ `setup-and-run.bat`; macOS/Linux ใช้ `./setup-and-run.sh`

ทดสอบ Backend:

```bash
cd backend
python -m pytest -q
```

## การเก็บข้อมูล

ค่าเริ่มต้นเก็บใน `backend/data/` ประกอบด้วย `alb1_brain.npz` และ `memory.sqlite3` หากต้องการรักษาความจำและน้ำหนักที่เรียนรู้ ให้สำรองโฟลเดอร์นี้ไว้

## Render Free

ไฟล์ `render.yaml` ตั้งค่า Web Service หนึ่งตัวบน Free plan ที่ Singapore ไม่มีการสร้าง Paid Disk หรือ Paid Compute แต่ Render Free สามารถ sleep เมื่อไม่มี traffic และพื้นที่เก็บข้อมูลเป็น ephemeral ดังนั้น SQLite และ checkpoint อาจหายเมื่อ restart, redeploy หรือ sleep ไม่รับประกันการทำงาน 24/7 หรือความจำถาวรบน Render Free
