import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from curl_cffi import requests as cffi_requests

TOKEN = "9201473575:AAGFhaKwVPa3GyFkNloJIqmsmcC_3VYpgHE" 

# Cabeceras que imitan a un navegador Chrome moderno para engañar a Netflix
headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-X200) AppleWebKit/537.36",
    "X-Netflix.Device.Id": "bot-device-id", # ID falso ayuda a veces
    "Cookie": cookie,
    "Content-Type": "application/json",
    "Accept": "application/json"
}

async def start(update: Update, context: ContextTypes):
    await update.message.reply_text(
        "👋 Hola! Soy tu activador de Netflix.\n"
        "Envíame tu cookie con: /activar [TU_COOKIE_COMPLETA]"
    )

async def activar_tv(update: Update, context: ContextTypes):
    args = context.args
    
    if not args:
        await update.message.reply_text("⚠️ Faltan datos. Usa: /activar ncl=xxxx;ud=yyyy...")
        return

    # Unir los argumentos para formar la cookie completa
    cookie_str = " ".join(args)
    
    # Headers combinados
    headers = HEADERS.copy()
    headers["Cookie"] = cookie_str

    try:
        # Usamos curl_cffi para emular TLS fingerprint de Chrome
        response = cffi_requests.post(
            "https://api.netflix.com/users/me/devices", 
            headers=headers,
            timeout=10,
            impersonate="chrome120" # Esto hace que parezcas Chrome real
        )
        
        if response.status_code == 200:
            data = response.json()
            
            user_code = None
            
            # Intentamos encontrar el código en las diferentes estructuras posibles
            if 'devices' in data and len(data['devices']) > 0:
                device_info = data['devices'][0]
                user_code = device_info.get('userCode') or device_info.get('activationCode')
            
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
                await update.message.reply_text(f"❌ API OK pero sin código. JSON: `{data}`")
                
        else:
            # Si sigue dando error, mostramos el texto exacto para depurar
            await update.message.reply_text(f"❌ Error: {response.status_code}\n{response.text[:200]}")

    except Exception as e:
        await update.message.reply_text(f"❌ Excepción: {str(e)}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("activar", activar_tv))
    print("Bot corriendo...")
    app.run_polling()

if __name__ == "__main__":
    main()
