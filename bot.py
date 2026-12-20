import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from curl_cffi import requests as cffi_requests

# Tu token
TOKEN = "9201473575:AAGFhaKwVPa3GyFkNloJIqmsmcC_3VYpgHE" 

# Cabeceras para imitar a Chrome
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive"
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

    # AQUÍ SE CREA LA VARIABLE 'cookie' CORRECTAMENTE
    cookie_str = " ".join(args)
    
    headers = HEADERS.copy()
    headers["Cookie"] = cookie_str

    try:
        response = cffi_requests.post(
            "https://api.netflix.com/users/me/devices", 
            headers=headers,
            timeout=10,
            impersonate="chrome120"
        )
        
        if response.status_code == 200:
            data = response.json()
            
            user_code = None
            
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
