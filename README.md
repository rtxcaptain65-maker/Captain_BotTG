# Hardware Price Tracker AI Bot

โปรเจกต์ Telegram Bot สำหรับติดตามราคาสินค้าคอมพิวเตอร์และฮาร์ดแวร์ โดยใช้ AI จาก Groq API ช่วยค้นหาและสรุปราคาสินค้าจากอินเทอร์เน็ต พร้อมส่งรายงานผ่าน Telegram และบันทึกข้อมูลลง Google Sheets

## Features

- AI ช่วยค้นหาและสรุปราคาสินค้า
- รายงานราคาสินค้าผ่าน Telegram
- เพิ่มและลบรายการสินค้าที่ต้องการติดตาม
- ตรวจสอบรายการสินค้าผ่านคำสั่ง `/list`
- ค้นหาราคาสินค้าเฉพาะรายการ
- รายงานราคาอัตโนมัติตามช่วงเวลาที่กำหนด
- บันทึกข้อมูลลง Google Sheets

## Requirements

- Python 3.10+
- Telegram Bot Token
- Groq API Key
- Google Cloud Service Account
- Google Sheets API และ Google Drive API

## Installation

ติดตั้ง Library ที่จำเป็นด้วยคำสั่ง:

```bash
pip install requests gspread google-auth
```

Clone โปรเจกต์:

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_PROJECT_FOLDER
```

## Configuration

เปิดไฟล์ `BotAI.py` และตั้งค่าข้อมูลต่อไปนี้:

```python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
AI_KEY = "YOUR_GROQ_API_KEY"
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"
```

ตั้งชื่อ Google Sheets:

```python
spreadsheet = client.open("YOUR_SPREADSHEET_NAME")
```

นำไฟล์ `credentials.json` จาก Google Cloud มาไว้ในโฟลเดอร์เดียวกับ `BotAI.py` และแชร์ Google Sheets ให้กับอีเมลของ Service Account โดยกำหนดสิทธิ์เป็น Editor

## Usage

เริ่มต้นใช้งานด้วยคำสั่ง:

```bash
python BotAI.py
```

เมื่อโปรแกรมเริ่มทำงาน จะแสดงข้อความ:

```text
🤖 กำลังรอข้อความ...
```

จากนั้นสามารถใช้งานผ่าน Telegram ได้ทันที

## Telegram Commands

| Command | Description |
|---|---|
| `/add.ชื่อสินค้า` | เพิ่มสินค้าในรายการติดตาม |
| `/del.ชื่อสินค้า` | ลบสินค้าออกจากรายการติดตาม |
| `/list` | แสดงรายการสินค้าทั้งหมด |
| `/Ck` | ค้นหาราคาสินค้าในรายการทั้งหมด |
| `/Ck.ชื่อสินค้า` | ค้นหาราคาสินค้าที่ระบุ |

สามารถส่งข้อความทั่วไปเพื่อพูดคุยกับ AI ได้เช่นกัน

## Google Sheets

ระบบจะบันทึกข้อมูลต่อไปนี้:

- วันที่และเวลาที่ค้นหา
- ชื่อสินค้า
- ราคาสินค้า
- ชื่อร้านค้า
- แพลตฟอร์ม
- ลิงก์สินค้า
- แหล่งที่มาของข้อมูล

## Automatic Price Tracking

ระบบจะตรวจสอบเวลาในเขตเวลา UTC+7 และค้นหาราคาสินค้าอัตโนมัติในช่วง 06:00–18:05 น. โดยตรวจสอบในช่วง 5 นาทีแรกของแต่ละชั่วโมง

## Project Structure

```text
Hardware-Price-Tracker/
├── BotAI.py
├── credentials.json
└── README.md
```

## Security

ห้ามเผยแพร่ข้อมูลสำคัญต่อไปนี้ลง GitHub:

- Telegram Bot Token
- Groq API Key
- Google Service Account Credentials

ควรใช้ Environment Variables และเพิ่มไฟล์สำคัญลงใน `.gitignore` ก่อนเผยแพร่ Repository แบบ Public

## Notes

- โปรแกรมต้องทำงานอยู่ตลอดเวลาเพื่อรับคำสั่งและค้นหาราคาอัตโนมัติ
- รายการสินค้าที่เพิ่มระหว่างใช้งานจะยังไม่ถูกบันทึกถาวร
- ข้อมูลราคาจาก AI อาจมีความคลาดเคลื่อน ควรตรวจสอบกับร้านค้าต้นทางก่อนซื้อ

## Technologies

Python | Telegram Bot API | Groq API | Google Sheets API
