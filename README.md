# Telegram Video Yuklovchi Bot

YouTube va Instagram videolarini asl sifatda yuklab beradi.

## O'rnatish

### 1. Python o'rnating
Python 3.10+ kerak: https://python.org

### 2. Kutubxonalarni o'rnating
```bash
pip install -r requirements.txt
```

### 3. ffmpeg o'rnating (video birlashtirish uchun)
Windows: https://ffmpeg.org/download.html  
Yuklab oling, `C:\ffmpeg\bin` ga o'rnating va PATH ga qo'shing.

Yoki Chocolatey bilan:
```bash
choco install ffmpeg
```

### 4. Bot tokenini oling
1. Telegramda @BotFather ga yozing
2. `/newbot` buyrug'ini yuboring
3. Nomini kiriting
4. Token oling (shunday ko'rinadi: `1234567890:ABCdef...`)

### 5. Tokenni kiriting
`bot.py` faylida shu qatorni toping:
```python
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
```
`YOUR_BOT_TOKEN_HERE` o'rniga tokeningizni kiriting.

Yoki muhit o'zgaruvchisi orqali:
```bash
set BOT_TOKEN=1234567890:ABCdef...
```

### 6. Botni ishga tushiring
```bash
python bot.py
```

## Qo'llab-quvvatlanadi
- YouTube (video, Shorts)
- Instagram (Reels, postlar, Stories)

## Eslatma
Telegram 50 MB dan katta fayllarni qabul qilmaydi.
