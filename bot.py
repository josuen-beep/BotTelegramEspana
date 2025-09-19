import os
import asyncio
import requests
from telegram import Bot, Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from bs4 import BeautifulSoup

# ======================
# Configuración
# ======================
TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
URL = 'https://www.cgeonline.com.ar/tramites/citas/varios/cita-varios.html?t=4'

bot = Bot(token=TOKEN)
previous_status = None  # Para saber si había citas o no antes

# ======================
# Función para revisar disponibilidad
# ======================
async def check_page():
    global previous_status
    while True:
        try:
            response = requests.get(URL)
            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text(separator=" ").lower()

            # Buscamos si el mensaje de "no hay citas" está presente
            no_citas_text = "en este momento no hay citas disponibles"
            hay_citas = no_citas_text not in text

            # Solo avisamos si cambió el estado
            if previous_status is not None and hay_citas != previous_status:
                if hay_citas:
                    await bot.send_message(CHAT_ID, "📢 ¡Citas disponibles! Revisá la web ahora.")
                else:
                    await bot.send_message(CHAT_ID, "ℹ️ Volvieron a no estar disponibles las citas.")
            previous_status = hay_citas

        except Exception as e:
            print(f"Error al revisar la página: {e}")

        await asyncio.sleep(60)  # Revisa cada minuto

# ======================
# Responder mensajes
# ======================
async def reply_running(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Running")

# ======================
# Función principal
# ======================
async def main():
    # Crear app del bot
    app = ApplicationBuilder().token(TOKEN).build()

    # Handler para mensajes de texto
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_running))

    # Mensaje de inicio
    await bot.send_message(CHAT_ID, "✅ Bot iniciado. Monitoreando disponibilidad de citas...")

    # Ejecutar loop de revisión en background
    asyncio.create_task(check_page())

    # Iniciar polling
    await app.start()
    await app.updater.start_polling()

# ======================
# Ejecutar bot
# ======================
if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    loop.create_task(main())
    loop.run_forever()
