"""Telegram bot — ob-havo kuzatuvchisi."""
import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ob_havo.api import VILOYATLAR, havoni_ol, mijoz_yarat
from ob_havo.settings import settings

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


async def _bitta_viloyat(nom: str) -> str:
    """Bitta hudud haroratini matn sifatida qaytaradi."""
    # Katta-kichik harfni moslashtirish
    for v in VILOYATLAR:
        if v.lower() == nom.lower():
            nom = v
            break
    try:
        async with mijoz_yarat() as mijoz:
            havo = await havoni_ol(mijoz, nom)
        return f"🌤 {havo.shahar}: {havo.harorat}°C"
    except Exception:
        return f"❌ '{nom}' — bunday hudud topilmadi"


async def _hammasi() -> str:
    """Barcha hududlarni matn sifatida qaytaradi."""
    cheklov = asyncio.Semaphore(2)
    natijalar = []

    async def _ol(shahar):
        async with cheklov:
            async with mijoz_yarat() as mijoz:
                return await havoni_ol(mijoz, shahar)

    vazifalar = [_ol(v) for v in VILOYATLAR]
    havolar = await asyncio.gather(*vazifalar, return_exceptions=True)
    for h in havolar:
        if isinstance(h, Exception):
            continue
        natijalar.append(f"🌤 {h.shahar}: {h.harorat}°C")
    return "\n".join(natijalar)


# ──────────────── Buyruqlar ────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Bot ishga tushganda."""
    matn = (
        "👋 Assalomu alaykum! Men O'zbekiston ob-havo botiman.\n\n"
        "📋 Buyruqlar:\n"
        "/havo — barcha 14 hudud harorati\n"
        "/havo <nom> — bitta hudud (masalan: /havo Samarqand)\n\n"
        "Yoki shunchaki shahar nomini yozing: Toshkent"
    )
    await update.message.reply_text(matn)


async def havo_buyrugi(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/havo yoki /havo <nom> buyrug'i."""
    if context.args:
        nom = " ".join(context.args)
        natija = await _bitta_viloyat(nom)
    else:
        natija = await _hammasi()
    await update.message.reply_text(natija)


async def matn_xabari(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Oddiy matn xabar — shahar nomi deb qabul qilamiz."""
    nom = update.message.text.strip()
    if not nom:
        return
    # Agar buyruq bo'lsa — e'tiborsiz qoldiramiz
    if nom.startswith("/"):
        return
    natija = await _bitta_viloyat(nom)
    await update.message.reply_text(natija)


# ──────────────── Asosiy funksiya ────────────────

def main() -> None:
    """Botni ishga tushiradi."""
    app = Application.builder().token(settings.bot_token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("havo", havo_buyrugi))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, matn_xabari))

    print("🤖 Bot ishga tushdi... (to'xtatish uchun Ctrl+C)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()