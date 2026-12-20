print(f"DEBUG: Token recibido es: {TOKEN[:10]}...") # Solo muestra los primeros 10 chars
import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# Token de tu bot (lo sacas de @BotFather)
TOKEN = os.getenv("9201473575:AAGFhaKwVPa3GyFkNloJIqmsmcC_3VYpgHE")

async def start(update: Update, context: ContextDefaults):
    await update.message.reply_text(
        "👋 Hola! Soy tu activador de Netflix.\n"
        "Para obtener el código para tu TV LG, envía el comando:\n"
        "/activar [TU_COOKIE]"
    )

async def activar_tv(update: Update, context: ContextDefaults):
    # Obtenemos la cookie del mensaje. Si no hay argumentos, pedimos ayuda.
    args = context.args
    
    if not args:
        await update.message.reply_text(
            "⚠️ Faltan datos. Usa así: /activar ncl=xxxx;ud=yyyy..."
        )
        return

    cookie = " ".join(args) # Unir los argumentos por si hay espacios
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-X200) AppleWebKit/537.36",
        "Cookie": cookie,
        "Content-Type": "application/json"
    }

    try:
        # Petición a la API interna de Netflix para crear dispositivo
        # Usamos la URL estándar para webOS/TV
        response = requests.post(
            "https://api.netflix.com/users/me/devices", 
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Intentamos extraer el código. La estructura puede variar, 
            # pero usualmente está en 'devices' o como respuesta directa.
            if 'devices' in data and len(data['devices']) > 0:
                device_info = data['devices'][0]
                user_code = device_info.get('userCode', 'No encontrado')
                
                await update.message.reply_text(
                    f"✅ ¡Listo!\n\n"
                    f"Introduce este código en tu TV LG:\n"
                    f"🔑 **{user_code}**\n\n"
                    f"⏳ Tienes 15 minutos."
                )
            else:
                # A veces la API responde diferente, mostramos el raw JSON para debug
                await update.message.reply_text(f"Error: {data}")
                
        else:
            await update.message.reply_text(f"❌ Error de Netflix: {response.status_code}\n{response.text}")

    except Exception as e:
        await update.message.reply_text(f"❌ Error de conexión: {str(e)}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    
    start_handler = CommandHandler("start", start)
    activar_handler = CommandHandler("activar", activar_tv)
    
    app.add_handler(start_handler)
    app.add_handler(activar_handler)
    
    print("Bot corriendo...")
    app.run_polling()

if __name__ == "__main__":
    main()
