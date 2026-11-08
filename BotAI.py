import requests
import time

# ตั้งค่าใน terminal ก่อนรัน เช่น (Windows)  set BOT_TOKEN=xxxx
BOT_TOKEN  = "9298164457:AAGFs-HVp5k15h4gYhZP1d3OHiVNz8NdT5k"
GEMINI_KEY = "AQ.Ab8RN6LxlxQFsXfFnRP1GoKB6iE3ODA-1ARi9jmghLt0kP4jSA"
CHAT_ID   = "9058958466"
LAST_TIME = -1

TG_receive_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
TG_send_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
AI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
TIME_URL = "https://timeapi.io/api/v1/time/current/zone?timezone=Asia%2FBangkok"
MODEL  = "gemini-3.5-flash-lite"
FILENAME = "data.json"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {GEMINI_KEY}"
}

last_id = None
print("🤖 กำลังรอข้อความ...")

def update_time():
  response = requests.get(TIME_URL)
  if response.status_code == 200:
    result_time = response.json()
    answer_time = result_time["time"]
    timedata = answer_time.split(":")
    #print(f"{timedata}")
    return timedata
  else:
    print(f"เกิดข้อผิดพลาด: {response.status_code}")
    return None

TimeKill = update_time()

def update_ai(system, user):
  messages = [
    {"role": "system", "content": system},
    {"role": "user", "content": user}
  ]
  data = {
    "model": MODEL,
    "messages": messages,
    "max_tokens": 2500,
    "temperature": 0.2
  }
  responseai = requests.post(AI_URL, headers=HEADERS, json=data)
  if responseai.status_code == 200:
    result = responseai.json()
    answerai = result["choices"][0]["message"]["content"]
    print(f"AI ตอบกลับมาว่า: {answerai}")
    return answerai
  else:
    print(f"เกิดข้อผิดพลาดของ AI: {responseai.status_code} - {responseai.text}")
    return f"เกิดข้อผิดพลาดของ AI: {responseai.status_code} - {responseai.text}"

while True:
  with open(FILENAME, "r", encoding="utf-8") as f:
    listData = json.load(f)
    
  params = {"offset": last_id, "timeout": 30}
  res = requests.get(TG_receive_URL, params=params).json()
  TimeData = update_time()
  user_prompt = "-"
  system_prompt = f"""คุณคือ Bot สำรวจราคาสินค้าฮาร์ดแวร์
หน้าที่ของคุณ:
  1. ค้นหาข้อมูลราคาล่าสุดบนอินเทอร์เน็ตของสินค้าทุกชิ้นในระบบ
  2. สรุปราคาปัจจุบันในตลาดไทย (หน่วยบาท) มาให้ชัดเจนทีละชิ้น
  3. ระบุชื่อร้านค้าและแพลตฟอร์มที่พบราคานั้นอย่างแน่ชัด (เช่น Advice, JIB, IhaveCPU, Shopee, Lazada)

  ⚠️ ข้อบังคับในการแสดงผลบน Telegram (สำคัญมาก):
  - ห้ามเขียนประโยคยาวติดต่อกันในแถวเดียวเด็ดขาด ให้ขึ้นบรรทัดใหม่สั้นๆ เสมอ
  - ข้อความต่อหนึ่งแถวต้องแคบและกระชับเพื่อให้พอดีกับหน้าจอมือถือ ไม่ล้นขอบจอ
  - ให้สรุปข้อมูลสินค้าแต่ละชิ้นตามรูปแบบโครงสร้างนี้เท่านั้น:

  📦 [ชื่อสินค้า]
  💰 ราคา: [ราคา] บาท
  🏪 ร้าน: [ชื่อร้านค้า]
  🌐 แพลตฟอร์ม: [ชื่อแพลตฟอร์ม]
  ────────────────

นี่คือรายชื่อสินค้าที่ต้องไปหาราคาตอนนี้:
{listData}"""

  if 6 <= int(TimeData[0]) <= 18 and int(TimeData[1]) == 0 and LAST_TIME != int(TimeData[0]):
    answer = update_ai(system_prompt, user_prompt)
    requests.post(TG_send_URL,data={"chat_id": CHAT_ID, "text": f"นี่คือราคาของทั้งหมดในกระดานติดตามราคาสินค้า {answer}"})
    LAST_TIME = TimeData[0]

  for update in res.get("result", []):
    last_id = update["update_id"] + 1
    if "message" in update and "text" in update["message"]:
      user_prompt = update["message"]["text"]
      print(f"บอทได้รับคำว่า {user_prompt}")
      if "/add" in user_prompt:
        addlist = user_prompt.split(".")
        if 1 < len(addlist):
          listData.append(addlist[1])
          requests.post(TG_send_URL, data={"chat_id": CHAT_ID, "text": f"เพิ่มการติดตามราคาของ {addlist[1]} ลงในกระดานติดตามราคาสินค้าแล้ว"})
        else:
          requests.post(TG_send_URL, data={"chat_id": CHAT_ID,"text": f"กรุณากรอกชื่อของด้วยครับ"})
      elif "/del" in user_prompt:
        dellist = user_prompt.split(".")
        if dellist[1] in listData:
          listData.remove(dellist[1])
          requests.post(TG_send_URL, data={"chat_id": CHAT_ID,"text": f"ลบการติดตามราคาของ {dellist[1]} ในกระดานติดตามราคาสินค้าแล้ว"})
        else:
          requests.post(TG_send_URL, data={"chat_id": CHAT_ID,"text": f"ไม่พบการติดตามราคาของ {dellist[1]} ในกระดานติดตามราคาสินค้า"})
      elif user_prompt == "/list":
        requests.post(TG_send_URL,data={"chat_id": CHAT_ID, "text": f"นี่คือของทั้งหมดในกระดานติดตามราคาสินค้า {listData}"})
      elif user_prompt == "/Ck":
        answer = update_ai(system_prompt, user_prompt)
        requests.post(TG_send_URL,data={"chat_id": CHAT_ID, "text": f"นี่คือราคาของทั้งหมดในกระดานติดตามราคาสินค้า {answer}"})
      else:
        answer = update_ai("คุณคือ AI Bot Telegram คุยเล่นกับเจ้านายที่ชื่อ กัปตัน", user_prompt)
        response_BOT = requests.post(TG_send_URL, data={"chat_id": CHAT_ID,"text": answer})
        if response_BOT.status_code == 200:
          print("AI ส่งข้อความเข้า Telegram สำเร็จแล้ว!")
        else:
          print(f"เกิดข้อผิดพลาด BOT: {response_BOT.status_code} - {response_BOT.text}")
            
    with open(FILENAME, "w", encoding="utf-8") as f:
      json.dump(my_list, f, ensure_ascii=False, indent=4)

    if (TimeData[0] - TimeKill[0]) = 4:
      break

        time.sleep(1)
