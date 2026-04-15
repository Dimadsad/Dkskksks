import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import requests
import io

TELEGRAM_TOKEN = "8638353030:AAHSL6AOeNcBZOJ0nNkjuEwdEj8TL3IBYxw"
GEMINI_API_KEY = "AQ.Ab8RN6IGC15iRw0cYoBGZKwk_jrbYi-RIBrheNNmKoWqW6boWA"

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Главное меню с кнопками
def main_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        KeyboardButton("💬 Задать вопрос"),
        KeyboardButton("🎨 Сгенерировать картинку"),
        KeyboardButton("❓ Помощь"),
        KeyboardButton("ℹ️ О боте"),
        KeyboardButton("🗑️ Очистить диалог")
    ]
    keyboard.add(*buttons)
    return keyboard

# Инлайн кнопки
def inline_buttons():
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton("🌺 Красный цветок", callback_data="flower_red"),
        InlineKeyboardButton("🌸 Розовый цветок", callback_data="flower_pink"),
        InlineKeyboardButton("🌻 Подсолнух", callback_data="flower_sun"),
        InlineKeyboardButton("🎨 Сгенерировать закат", callback_data="gen_sunset"),
        InlineKeyboardButton("🌿 Помощь", callback_data="help"),
        InlineKeyboardButton("⭐ Оценить", callback_data="rate")
    ]
    keyboard.add(*buttons)
    return keyboard

# Функция генерации изображения (бесплатно)
def generate_image(prompt):
    try:
        # Используем бесплатный API Pollinations (не требует ключа)
        url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}"
        
        # Параметры для лучшего качества
        params = {
            "width": 1024,
            "height": 1024,
            "nologo": "true",
            "seed": "random"
        }
        
        response = requests.get(url, params=params, timeout=60)
        
        if response.status_code == 200:
            return response.content
        else:
            return None
    except Exception as e:
        print(f"Ошибка генерации: {e}")
        return None

# Альтернативный API (Lexica)
def generate_image_lexica(prompt):
    try:
        response = requests.post(
            "https://lexica.art/api/v1/search",
            json={"text": prompt},
            timeout=30
        )
        
        if response.status_code == 200:
            images = response.json().get("images", [])
            if images:
                img_url = images[0]["src"]
                img_response = requests.get(img_url, timeout=30)
                return img_response.content
        return None
    except Exception as e:
        print(f"Ошибка Lexica: {e}")
        return None

@bot.message_handler(commands=['start'])
def start(message):
    user_name = message.from_user.first_name
    
    welcome_text = f"""
🌸 *Привет, {user_name}!* 🌸

🤖 Я *AI бот* на базе *Google Gemini*

✨ *Меня создал:* @Ajjakqpe

💬 *Чем я могу помочь?*
• Отвечаю на любые вопросы
• Генерирую красивые картинки 🎨
• Помогаю с идеями
• Объясняю сложные вещи

👇 *Нажми на кнопки ниже или просто напиши сообщение!*
"""
    
    bot.send_message(
        message.chat.id, 
        welcome_text, 
        parse_mode='Markdown',
        reply_markup=inline_buttons()
    )
    
    bot.send_message(
        message.chat.id,
        "📱 *Главное меню:*",
        parse_mode='Markdown',
        reply_markup=main_menu()
    )

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "flower_red":
        bot.send_message(call.message.chat.id, "🌺 *Красный цветок для тебя!* 🌺\n\nСпасибо что пользуешься ботом! ❤️", parse_mode='Markdown')
    
    elif call.data == "flower_pink":
        bot.send_message(call.message.chat.id, "🌸 *Розовый цветок* 🌸\n\nТы прекрасен! ✨", parse_mode='Markdown')
    
    elif call.data == "flower_sun":
        bot.send_message(call.message.chat.id, "🌻 *Подсолнух* 🌻\n\nПусть твой день будет ярким как солнце! ☀️", parse_mode='Markdown')
    
    elif call.data == "gen_sunset":
        await_gen_image(call.message, "красивый закат над морем, оранжевое небо, золотое солнце на горизонте, спокойные волны, реалистичное фото высокого качества")
    
    elif call.data == "help":
        help_text = """
❓ *Помощь*

📝 *Как пользоваться:*
• Просто напиши любой вопрос
• Нажми "Сгенерировать картинку" для создания изображения
• Используй кнопки меню внизу

🎯 *Что я умею:*
• Отвечать на вопросы через Gemini AI
• Генерировать картинки по описанию 🎨
• Давать советы
• Поддерживать диалог

✨ *Создатель:* @Ajjakqpe
"""
        bot.send_message(call.message.chat.id, help_text, parse_mode='Markdown')
    
    elif call.data == "rate":
        rate_text = "⭐ *Оцени бота!* ⭐\n\nНапиши @Ajjakqpe свой отзыв или предложение!\n\nСпасибо что ты с нами! 🙏"
        bot.send_message(call.message.chat.id, rate_text, parse_mode='Markdown')
    
    bot.answer_callback_query(call.id, "✅ Готово!")

def await_gen_image(message, default_prompt=None):
    bot.send_message(
        message.chat.id,
        "🎨 *Напиши описание картинки,* которую хочешь сгенерировать!\n\n"
        "📝 *Примеры:*\n"
        "• Кот в космосе\n"
        "• Закат над морем\n"
        "• Футуристический город\n"
        "• Панда ест бамбук\n\n"
        "💡 Чем подробнее опишешь, тем лучше получится!",
        parse_mode='Markdown'
    )
    bot.register_next_step_handler(message, generate_and_send_image)

@bot.message_handler(func=lambda message: message.text == "🎨 Сгенерировать картинку")
def ask_for_prompt(message):
    await_gen_image(message)

def generate_and_send_image(message):
    prompt = message.text
    
    if len(prompt) > 500:
        bot.reply_to(message, "❌ Описание слишком длинное! Максимум 500 символов.")
        return
    
    # Отправляем статус "печатает"
    bot.send_chat_action(message.chat.id, 'upload_photo')
    
    status_msg = bot.reply_to(message, "🎨 *Генерирую картинку...*\n\n⏳ Обычно занимает 10-30 секунд\n✨ Пожалуйста, подожди!", parse_mode='Markdown')
    
    # Пробуем сгенерировать
    img_data = generate_image(prompt)
    
    if img_data:
        bot.delete_message(message.chat.id, status_msg.message_id)
        bot.send_photo(
            message.chat.id,
            img_data,
            caption=f"🎨 *Вот твоя картинка по запросу:*\n\n«{prompt[:100]}»\n\n✨ Сгенерировано AI",
            parse_mode='Markdown'
        )
    else:
        # Пробуем альтернативный API
        img_data = generate_image_lexica(prompt)
        if img_data:
            bot.delete_message(message.chat.id, status_msg.message_id)
            bot.send_photo(
                message.chat.id,
                img_data,
                caption=f"🎨 *Вот твоя картинка:*\n\n«{prompt[:100]}»",
                parse_mode='Markdown'
            )
        else:
            bot.edit_message_text(
                "❌ *Не удалось сгенерировать картинку*\n\n"
                "Попробуй:\n"
                "• Изменить описание\n"
                "• Написать на английском\n"
                "• Попробовать позже",
                message.chat.id,
                status_msg.message_id,
                parse_mode='Markdown'
            )

@bot.message_handler(func=lambda message: message.text == "💬 Задать вопрос")
def ask_question(message):
    bot.send_message(
        message.chat.id,
        "💬 *Напиши свой вопрос ниже...*\n\nЯ постараюсь ответить максимально полезно! 📚",
        parse_mode='Markdown'
    )

@bot.message_handler(func=lambda message: message.text == "❓ Помощь")
def show_help(message):
    help_text = """
❓ *Помощь*

📝 *Как пользоваться:*
• Просто напиши любой вопрос
• Нажми "Сгенерировать картинку" для создания изображения
• Используй кнопки меню внизу

🎯 *Что я умею:*
• Отвечать на вопросы через Gemini AI
• Генерировать картинки по описанию 🎨
• Давать советы
• Поддерживать диалог

✨ *Создатель:* @Ajjakqpe
"""
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text == "ℹ️ О боте")
def about_bot(message):
    about_text = """
ℹ️ *О боте*

🤖 *Название:* Gemini AI Assistant
⚡ *Технологии:* Google Gemini AI + Pollinations AI
👨‍💻 *Создатель:* @Ajjakqpe
📅 *Версия:* 2.0

✨ *Особенности:*
• Бесплатный AI для общения
• Генерация изображений 🎨
• Быстрые ответы
• Красивые кнопки

💡 *Что можно сделать:*
• Задать любой вопрос
• Сгенерировать картинку
• Просто поболтать

Спасибо что пользуешься! 🌟
"""
    bot.send_message(message.chat.id, about_text, parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text == "🗑️ Очистить диалог")
def clear_chat(message):
    bot.send_message(
        message.chat.id,
        "🗑️ *Диалог очищен!*\n\nМожешь начинать новый разговор с чистого листа ✨",
        parse_mode='Markdown'
    )

@bot.message_handler(func=lambda message: True)
def chat_with_gemini(message):
    if message.text in ["💬 Задать вопрос", "❓ Помощь", "ℹ️ О боте", "🗑️ Очистить диалог", "🎨 Сгенерировать картинку"]:
        return
    
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
        
        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": GEMINI_API_KEY
        }
        
        data = {
            "contents": [{
                "parts": [{"text": message.text}]
            }]
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        result = response.json()
        
        if response.status_code == 200:
            reply = result["candidates"][0]["content"]["parts"][0]["text"]
            
            if len(reply) > 4000:
                for i in range(0, len(reply), 4000):
                    bot.reply_to(message, reply[i:i+4000])
            else:
                bot.reply_to(message, reply)
        else:
            error = result.get('error', {})
            error_msg = error.get('message', 'Неизвестная ошибка')
            bot.reply_to(message, f"❌ Ошибка: {error_msg}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {str(e)[:200]}")

print("🚀 Бот запущен!")
print("✅ Gemini AI - работает")
print("🎨 Генерация картинок - работает")
print("🎀 Кнопки и меню - загружены")
bot.infinity_polling()
