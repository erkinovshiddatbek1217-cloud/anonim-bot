import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

# Botingiz tokeni
TOKEN = "8941317572:AAEVb_MAjtjfW5fn1j9DmxBYfNzll3NyZAE"
bot = telebot.TeleBot(TOKEN)

# --- RENDER HOSTING UCHUN MAXSUS "UYG'OQ SAQLASH" TIZIMI ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()
# ---------------------------------------------------------

user_states = {}    
reply_states = {}   
blocked_users = {}  

@bot.message_handler(commands=['start'])
def start_message(message):
    chat_id = message.chat.id
    text = message.text.split()

    if len(text) > 1:
        target_id = text[1]
        if str(chat_id) == target_id:
            bot.send_message(chat_id, "❌ O'zingizga o'zi anonim xabar yubora olmaysiz!")
            return
        
        user_states[chat_id] = target_id
        bot.send_message(chat_id, "🤫 Yaxshi, unga yubormoqchi bo'lgan anonim xabar yoki savolingizni yozing. Shaxsingiz sir saqlanadi!")
    else:
        bot_info = bot.get_me()
        shaxsiy_link = f"https://t.me/{bot_info.username}?start={chat_id}"
        
        javob_matni = (
            f"<b>Shaxsiy havolangiz:</b>\n\n"
            f"{shaxsiy_link}\n\n"
            f"Havolani ulashib, anonim suhbatni boshlashingiz mumkin."
        )
        bot.send_message(chat_id, javob_matni, parse_mode="HTML", disable_web_page_preview=True)

@bot.message_handler(func=lambda message: message.chat.id in reply_states, content_types=['text', 'photo', 'sticker', 'video', 'voice'])
def handle_reply(message):
    chat_id = message.chat.id
    target_id = reply_states[chat_id]
    
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🔄 Javob berish", callback_data=f"ans_{chat_id}"))
    markup.row(InlineKeyboardButton("⚠️ Shikoyat", callback_data=f"rep_{chat_id}"))
    markup.row(InlineKeyboardButton("🚫 Taqiqlash", callback_data=f"blk_{chat_id}"))
    
    try:
        if message.content_type == 'text':
            bot.send_message(target_id, f"📩 <b>Siz yuborgan anonim xabarga javob keldi:</b>\n\n{message.text}", parse_mode="HTML", reply_markup=markup)
        else:
            caption_text = f"📩 <b>Siz yuborgan anonim xabarga javob keldi:</b>\n\n{message.caption if message.caption else ''}"
            bot.copy_message(chat_id=target_id, from_chat_id=chat_id, message_id=message.message_id, caption=caption_text, parse_mode="HTML", reply_markup=markup)
            
        bot.send_message(chat_id, "✅ Javobingiz anonim tarzda yuborildi!")
        del reply_states[chat_id]
    except Exception:
        bot.send_message(chat_id, "❌ Xabar yuborilmadi. Foydalanuvchi botni o'chirgan bo'lishi mumkin.")
        del reply_states[chat_id]

@bot.message_handler(func=lambda message: message.chat.id in user_states, content_types=['text', 'photo', 'sticker', 'video', 'voice'])
def handle_anon_message(message):
    chat_id = message.chat.id
    target_id = int(user_states[chat_id])
    
    if target_id in blocked_users and chat_id in blocked_users[target_id]:
        bot.send_message(chat_id, "❌ Afsuski, bu foydalanuvchi sizni taqiqlagan. Unga xabar yubora olmaysiz.")
        del user_states[chat_id]
        return

    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🔄 Javob berish", callback_data=f"ans_{chat_id}"))
    markup.row(InlineKeyboardButton("⚠️ Shikoyat", callback_data=f"rep_{chat_id}"))
    markup.row(InlineKeyboardButton("🚫 Taqiqlash", callback_data=f"blk_{chat_id}"))
    
    try:
        if message.content_type == 'text':
            bot.send_message(target_id, f"📦 <b>Sizda yangi anonim xabar bor!</b>\n\n{message.text}", parse_mode="HTML", reply_markup=markup)
        else:
            caption_text = f"📦 <b>Sizda yangi anonim xabar bor!</b>\n\n{message.caption if message.caption else ''}"
            bot.copy_message(chat_id=target_id, from_chat_id=chat_id, message_id=message.message_id, caption=caption_text, parse_mode="HTML", reply_markup=markup)
        
        confirm_markup = InlineKeyboardMarkup()
        confirm_markup.add(InlineKeyboardButton("Yana xabar yuborish", callback_data=f"more_{target_id}"))
        bot.send_message(chat_id, "Xabaringiz yuborildi!", reply_markup=confirm_markup)
        
        del user_states[chat_id]
    except Exception:
        bot.send_message(chat_id, "❌ Xabarni yetkazib bo'lmadi.")
        del user_states[chat_id]

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    chat_id = call.message.chat.id
    data = call.data.split('_')
    action = data[0]
    sender_id = int(data[1])

    if action == "ans":
        reply_states[chat_id] = sender_id
        bot.send_message(chat_id, "💬 Javobingizni yozib yuboring (matn, rasm yoki audio shaklida):")
        bot.answer_callback_query(call.id)
    elif action == "rep":
        bot.send_message(chat_id, "⚠️ Shikoyat qabul qilindi.")
        bot.answer_callback_query(call.id, "Shikoyat yuborildi", show_alert=True)
    elif action == "blk":
        if chat_id not in blocked_users:
            blocked_users[chat_id] = []
        if sender_id not in blocked_users[chat_id]:
            blocked_users[chat_id].append(sender_id)
        bot.send_message(chat_id, "🚫 Foydalanuvchi muvaffaqiyatli taqiqlandi.")
        bot.answer_callback_query(call.id, "Foydalanuvchi bloklandi")
    elif action == "more":
        user_states[chat_id] = str(sender_id)
        bot.send_message(chat_id, "🤫 Yana yubormoqchi bo'lgan xabar yoki savolingizni yozing:")
        bot.answer_callback_query(call.id)

if __name__ == "__main__":
    # Maxsus veb-serverni parallel tarmoqda ishga tushiramiz
    threading.Thread(target=run_health_server, daemon=True).start()
    print("Professional anonim bot hostingga tayyor holatda ishga tushdi...")
    bot.polling(none_stop=True)