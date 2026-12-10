import os
import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
import imageio_ffmpeg
import yt_dlp

# --- Config ---
BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_HOST = os.environ["RENDER_EXTERNAL_URL"]  # Render avtomatik beradi
WEBHOOK_PATH = f"/webhook/{BOT_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"
PORT = int(os.environ.get("PORT", 10000))

DOWNLOAD_DIR = Path("/tmp/downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# ffmpeg binary path from imageio-ffmpeg
FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def is_supported_url(url: str) -> bool:
    supported = ("youtube.com", "youtu.be", "instagram.com", "instagr.am")
    return any(s in url.lower() for s in supported)


def download_video(url: str, output_dir: Path) -> str | None:
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": str(output_dir / "%(id)s.%(ext)s"),
        "ffmpeg_location": FFMPEG_PATH,
        "postprocessors": [],
        "keepvideo": False,
        "quiet": True,
        "no_warnings": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            path = Path(filename).with_suffix(".mp4")
            if path.exists():
                return str(path)
            video_id = info.get("id", "")
            for f in output_dir.glob(f"{video_id}.*"):
                return str(f)
    except yt_dlp.utils.DownloadError as e:
        logger.error("Download error: %s", e)
    return None


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "👋 Salom!\n\n"
        "Men YouTube va Instagram videolarini yuklab beraman.\n\n"
        "Faqat video havolasini yuboring — men yuklab beraman. 🎬\n\n"
        "Misol:\n"
        "• https://www.youtube.com/watch?v=...\n"
        "• https://www.instagram.com/reel/..."
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "ℹ️ <b>Qanday ishlatish:</b>\n\n"
        "1. YouTube yoki Instagram video havolasini yuboring.\n"
        "2. Men uni asl sifatda yuklab beraman.\n\n"
        "<b>Qo'llab-quvvatlanadi:</b>\n"
        "• YouTube videolar va Shorts\n"
        "• Instagram Reels, postlar va Stories",
        parse_mode="HTML",
    )


@dp.message(F.text)
async def handle_link(message: Message):
    text = message.text.strip()

    if not text.startswith("http"):
        await message.answer("❓ Iltimos, to'g'ri havola yuboring.")
        return

    if not is_supported_url(text):
        await message.answer(
            "❌ Bu havola qo'llab-quvvatlanmaydi.\n"
            "Faqat YouTube va Instagram havolalari ishlaydi."
        )
        return

    status_msg = await message.answer("⬇️ Yuklab olinmoqda, iltimos kuting...")

    loop = asyncio.get_event_loop()
    file_path = await loop.run_in_executor(None, download_video, text, DOWNLOAD_DIR)

    if not file_path or not Path(file_path).exists():
        await status_msg.edit_text(
            "❌ Yuklab bo'lmadi. Havola noto'g'ri yoki video mavjud emas."
        )
        return

    file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)

    if file_size_mb > 50:
        await status_msg.edit_text(
            f"⚠️ Video hajmi {file_size_mb:.1f} MB — Telegram 50 MB dan kattasini qabul qilmaydi.\n"
            "Kichikroq video sinab ko'ring."
        )
        Path(file_path).unlink(missing_ok=True)
        return

    await status_msg.edit_text("📤 Yuborilmoqda...")

    try:
        video = FSInputFile(file_path)
        await message.answer_video(
            video=video,
            caption="✅ Mana sizning videongiz!",
            supports_streaming=True,
        )
        await status_msg.delete()
    except Exception as e:
        logger.error("Send error: %s", e)
        await status_msg.edit_text("❌ Yuborishda xatolik yuz berdi.")
    finally:
        Path(file_path).unlink(missing_ok=True)


async def on_startup(bot: Bot):
    await bot.set_webhook(WEBHOOK_URL)
    logger.info("Webhook set: %s", WEBHOOK_URL)


async def on_shutdown(bot: Bot):
    await bot.delete_webhook()


async def health(request):
    return web.Response(text="OK")


def main():
    app = web.Application()
    app.router.add_get("/", health)

    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    web.run_app(app, host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
