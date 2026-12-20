import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# 1. CORRECCIÓN CRÍTICA AQUÍ:
# Si quieres usar la variable de entorno de Render, usa: TOKEN = os.getenv("BOT_TOKEN")
# Si quieres usar el token directo (como parece que intentabas hacer), ponlo entre comillas simples:
TOKEN = "9201473575:AAGFhaKwVPa3GyFkNloJIqmsmcC_3VYpgHE" 

# O si prefieres que venga de Render (recomendado para seguridad):
# TOKEN = os.getenv("BOT_TOKEN", "9201473575:AAGFhaKwVPa3GyFkNloJIqmsmcC_3VYpgHE")

async def start(update: Update, context: ContextTypes):
    await update.message.reply_text(
        "👋 Hola! Soy tu activador de Netflix.\n"
        "Para obtener el código para tu TV LG, envía:\n"
        "/activar [TU_COOKIE_COMPLETA]"
    )

async def activar_tv(update: Update, context: ContextTypes):
    args = context.args
    
    if not args:
        await update.message.reply_text(
            "⚠️ Faltan datos. Usa así: /activar ncl=xxxx;ud=yyyy..."
        )
        return

    cookie = " ".join(args)
    
    # Headers actualizados para evitar bloqueos por User-Agent
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-X200) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36",
        "Cookie": cookie,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    try:
        # Petición a la API
        response = requests.post(
            "https://api.netflix.com/users/me/devices", 
            headers=headers,
            timeout=10 # Tiempo de espera de 10 segundos
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Lógica más segura para extraer el código
            user_code = None
            
            # Intento 1: Buscar en 'devices'
            if 'devices' in data and len(data['devices']) > 0:
                device_info = data['devices'][0]
                user_code = device_info.get('userCode') or device_info.get('activationCode')
            
            # Intento 2: Buscar directamente en la raíz (algunas APIs responden así)
            elif 'userCode' in data:
                user_code = data['userCode']
            
            if user_code:
                await update.message.reply_text(
                    f"✅ ¡Código generado!\n\n"
                    f"Introduce este código en tu TV LG:\n"
                    f"🔑 **{user_code}**\n\n"
                    f"⏳ Tienes 15 minutos."
                )
            else:
                # Debug: Mostrar la respuesta real si falla la extracción
                await update.message.reply_text(f"❌ La API respondió OK pero no pude leer el código.\nJSON: `{data}`")
                
        else:
            await update.message.reply_text(f"❌ Error de Netflix: {response.status_code}\n{response.text[:200]}")

    except requests.exceptions.Timeout:
        await update.message.reply_text("⏳ La petición tardó demasiado. Verifica tu conexión.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error inesperado: {str(e)}")

def main():
    # Debug: Verificar que TOKEN no es None
    if not TOKEN:
        print("⚠️ Advertencia: TOKEN está vacío o es None")
    else:
        print(f"✅ Bot iniciado con token: {TOKEN[:10]}...")

    app = ApplicationBuilder().token(TOKEN).build()
    
    start_handler = CommandHandler("start", start)
    activar_handler = CommandHandler("activar", activar_tv)
    
    app.add_handler(start_handler)
    app.add_handler(activar_handler)
    
    print("Bot corriendo... Esperando comandos...")
    app.run_polling()

if __name__ == "__main__":
    main()
