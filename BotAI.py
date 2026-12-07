from datetime import datetime, timezone, timedelta
from google.oauth2.service_account import Credentials
import gspread
import requests
import time

# ตั้งค่าใน terminal ก่อนรัน เช่น (Windows)  set BOT_TOKEN=xxxx
BOT_TOKEN  = "ใส่บอทโทเคน"
AI_KEY = "ใส่ API ของ AI"
CHAT_ID   = "ใส่ CHAT ID"
last_time = -1

MODEL  = "openai/gpt-oss-20b"
TG_receive_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
TG_send_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
AI_URL = "https://api.groq.com/openai/v1/chat/completions"
listData = ["ram 8GB ddr4 bus3200", "ram 16GB ddr4 bus3200"]
SCOPES = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
HEADERS = {"Content-Type": "application/json", "Authorization": f"Bearer {AI_KEY}"}

creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
client = gspread.authorize(creds)
spreadsheet = client.open("ชื่อไฟล์ sheet")
worksheet = spreadsheet.sheet1

last_id = None
print("🤖 กำลังรอข้อความ...")

def update_time():
  thai_tz = timezone(timedelta(hours=7))
  now = datetime.now(thai_tz)
  timedata = [now.hour, now.minute]
  print(f"ปัจจุบันเวลา {timedata[0]}:{timedata[1]}น.")

  return timedata

def update_ai(system, user):
  messages = [
    {"role": "system", "content": system},
    {"role": "user", "content": user}
  ]
  data = {
    "model": MODEL,
    "messages": messages,
    "max_tokens": 2500,
    "temperature": 0.2,
    "reasoning_effort": "low",
    "tool_choice": "auto",
    "tools": [{"type": "browser_search"}]
  }
  responseai = requests.post(AI_URL, headers=HEADERS, json=data)
  if responseai.status_code == 200:
    result = responseai.json()
    answerai = result["choices"][0]["message"]["content"]
    print(f"AI ตอบกลับมาว่า: {answerai}")
    return answerai
  else:
    err_ai = (f"เกิดข้อผิดพลาดของ AI: {responseai.status_code} - {responseai.text}")
    print(err_ai)
    return err_ai

def update_chat(text):
  try:
    responsebot = requests.post(TG_send_URL, json={"chat_id": CHAT_ID, "text": text})
    if responsebot.status_code == 200:
      print("ส่งข้อความเข้า Telegram สำเร็จแล้ว!")
    else:
      err_bot = (f"เกิดข้อผิดพลาดของ Bot: {responsebot.status_code} - {responsebot.text}")
      print(err_bot)
      return err_bot
  except requests.exceptions.RequestException as e:
      print(f"⚠️ การเชื่อมต่อมีปัญหา: {e} กำลังลองใหม่ใน 5 วินาที...")
      time.sleep(5)

def update_data(source, text):
  nb = 1
  opt = 5
  main = 0
  datasheets = []
  while True:
    try:
      i = 0
      keys = ["สินค้า:", "ราคา:", "ร้าน:", "แพลตฟอร์ม:", "ลิงก์สินค้า:"]
      after_marker = text.split(f"─────────────── {nb}", 1)[1]
      for line in after_marker.splitlines():
        if i < len(keys) and keys[i] in line:
          value = line.split(keys[i], 1)[1].strip()
          datasheets.append(value)
          i += 1
      nb += 1
    except IndexError:
      break
  for io in range(nb - 1):
    row = [
      datetime.now().strftime("%Y-%m-%d / %H:%M:%S"),
      *datasheets[main:opt],
      source,
    ]
    main = opt
    opt += 5
    worksheet.append_row(row)
    worksheet.format("C2:C", {
      "numberFormat": {
        "type": "NUMBER",
        "pattern": "#,##0"
      }
    })

  print("บันทึกข้อมูลสำเร็จ")

while True:
  try:
    params = {"offset": last_id, "timeout": 30}
    res = requests.get(TG_receive_URL, params=params, timeout=20).json()
  except requests.RequestException as e:
    print("เชื่อมต่อ Telegram ไม่สำเร็จ:", e)
    time.sleep(3)
    continue

  TimeData = update_time()
  user_prompt = "-"
  system_prompt = f"""คุณคือ Bot สำรวจราคาสินค้าฮาร์ดแวร์
หน้าที่ของคุณ:
  1. ค้นหาข้อมูลราคาล่าสุดบนอินเทอร์เน็ตของสินค้าทุกชิ้นในระบบ
  2. สรุปราคาปัจจุบันในตลาดไทย (หน่วยบาท) มาให้ชัดเจนทีละชิ้น
  3. ระบุชื่อร้านค้าและแพลตฟอร์มที่พบราคานั้นอย่างแน่ชัด (เช่น Advice, JIB, IhaveCPU,)
  4. ร้านค้าที่ไม่เอามาใช้งาน ได้แก่ GTO Engineer, Shopee, Lazada

  ⚠️ ข้อบังคับในการแสดงผลบน Telegram (สำคัญมาก):
  - ลิงก์สินค้าที่แนบมา จะต้องเป็นลิงก์ตรงของสินค้าชิ้นนั้นจากหน้าร้านค้าเท่านั้น ห้ามเอาลิงก์ของสินค้าแนะนำหรือสินค้าชิ้นอื่นมาแปะเด็ดขาด (ตรวจทานชื่อสินค้าในลิงก์ให้ตรงกับที่รายงานด้วย)
  - ห้ามเขียนประโยคยาวติดต่อกันในแถวเดียวเด็ดขาด ให้ขึ้นบรรทัดใหม่สั้นๆ เสมอ
  - ข้อความต่อหนึ่งแถวต้องแคบและกระชับเพื่อให้พอดีกับหน้าจอมือถือ ไม่ล้นขอบจอ
  - ถ้ามีรายชื่อสินค้าแค่ 1 ชิ้นให้ทำการรายงานสินค้านั้น 3 ร้านค้า/ถ้ามีรายชื่อมากกว่า 1 ให้รายงาน 1 ชื่อ 1 ร้านปกติ
  - ให้สรุปข้อมูลสินค้าแต่ละชิ้นตามรูปแบบโครงสร้างนี้เท่านั้น:
  
  🤖 รายงานผลการสำรวจราคาสินค้าล่าสุดครับ: [เขียนแค่บรรทัดบนสุด]
  ─────────────── 1
  
    📦 สินค้า: [ชื่อสินค้า]
    💰 ราคา: [ราคา(ไม่ต้องใส่สกุลเงิน)]
    🏪 ร้าน: [ชื่อร้านค้า]
    🌐 แพลตฟอร์ม: [ชื่อแพลตฟอร์ม(ไม่ต้องใส่คำว่า 'เว็บไซต์')]
    🔗 ลิงก์สินค้า: [ใส่ลิงก์ URL สินค้า]
  ─────────────── [ชองชิ้นที่ (ต่อจากข้างบน)]
    [ข้อมูล]
    
นี่คือรายชื่อสินค้าที่ต้องไปหาราคาตอนนี้:
  """

  if TimeData is not None:
    if 6 <= int(TimeData[0]) <= 18 and int(TimeData[1]) <= 5 and last_time != int(TimeData[0]):
      answer = update_ai(f"{system_prompt}{listData}", user_prompt)
      update_chat(answer)
      update_data("ระบบ", answer)

  for update in res.get("result", []):
    last_id = update["update_id"] + 1
    if "message" in update and "text" in update["message"]:
      user_prompt = update["message"]["text"]
      print(f"บอทได้รับคำว่า {user_prompt}")
      if "/add" in user_prompt:
        addlist = user_prompt.split(".")
        if 1 < len(addlist):
          listData.append(addlist[1])
          update_chat(f"เพิ่มการติดตามราคาของ {addlist[1]} ลงในกระดานติดตามราคาสินค้าแล้ว")
        else:
          update_chat(f"กรุณากรอกชื่อสินค้าที่จะเพิ่มด้วยครับ")
      elif "/del" in user_prompt:
        dellist = user_prompt.split(".")
        if 1 < len(dellist):
          if dellist[1] in listData:
            listData.remove(dellist[1])
            update_chat(f"ลบการติดตามราคาของ {dellist[1]} ในกระดานติดตามราคาสินค้าแล้ว")
          else:
            update_chat(f"ไม่พบการติดตามราคาของ {dellist[1]} ในกระดานติดตามราคาสินค้า")
        else:
          update_chat(f"กรุณากรอกชื่อสินค้าที่จะลบด้วยครับ")
      elif user_prompt == "/list":
        update_chat(f"นี่คือของทั้งหมดในกระดานติดตามราคาสินค้า: \n" + " \n".join(listData))
      elif "/Ck" in user_prompt:
        Cklist = user_prompt.split(".")
        if 1 < len(Cklist):
          answer = update_ai(f"{system_prompt}{Cklist[1]}", user_prompt)
          update_chat(answer)
          update_data("ผู้ใช้", answer)
        else:
          joined_data = "\n".join(listData)
          answer = update_ai(f"{system_prompt}{joined_data}", user_prompt)
          update_chat(answer)
          update_data("ผู้ใช้", answer)
      else:
        answer = update_ai("คุณคือ AI Bot Telegram คุยเล่นกับเจ้านายที่ชื่อ กัปตัน", user_prompt)
        update_chat(answer)

  time.sleep(1)
