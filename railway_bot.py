from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
import os
import logging
from database import save_client
from notifications import notify_admin

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("8098405422:AAFzVS3qwgBJsE68pSzQwrl7UxBC-ReTLyY")
ADMIN_CHAT_ID = os.getenv("8120137835")

def main_menu():
    keyboard = [
        [KeyboardButton("📋 Услуги и цены"), KeyboardButton("💬 Консультация")],
        [KeyboardButton("⭐ Отзывы"), KeyboardButton("👨‍⚖️ О юристе")],
        [KeyboardButton("📞 Связаться")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: CallbackContext):
    await update.message.reply_text(
        "👨‍⚖️ Добро пожаловать! Я ваш персональный юрист-помощник.\n\nВыберите опцию ниже:",
        reply_markup=main_menu()
    )

async def handle_services(update: Update, context: CallbackContext):
    text = """📋 <b>Юридические услуги и цены:</b>

⚖️ <b>Консультации:</b>
• Устная консультация - 2 000₽
• Письменная консультация - 3 500₽
• Анализ документов - 5 000₽

📄 <b>Документы:</b>
• Составление иска - 5 000₽
• Договоры - от 3 000₽
• Жалобы/претензии - 4 000₽

🏛️ <b>Судебное представительство:</b>
• Одно заседание - 15 000₽
• Ведение дела - от 30 000₽

<b>📝 Чтобы заказать услугу, напишите мне сообщение с описанием вашей ситуации</b>"""
    await update.message.reply_text(text, parse_mode='HTML')

async def handle_consultation(update: Update, context: CallbackContext):
    text = """💬 <b>Заказ консультации</b>

Опишите вашу ситуацию, и я:
• Проведу правовой анализ
• Оценю перспективы дела  
• Предложу оптимальное решение
• Сообщу стоимость услуг

<b>Напишите ваш вопрос ниже 👇</b>"""
    await update.message.reply_text(text, parse_mode='HTML')

async def handle_about(update: Update, context: CallbackContext):
    text = """👨‍⚖️ <b>О юристе</b>

<b>Профессиональный юрист</b> с 8-летним опытом

🎓 <b>Образование:</b> Высшее юридическое
🏛️ <b>Специализация:</b> Гражданское, семейное, жилищное право
📊 <b>Опыт:</b> Более 200 успешных дел

<b>✅ Гарантирую конфиденциальность и профессиональный подход</b>"""
    await update.message.reply_text(text, parse_mode='HTML')

async def handle_reviews(update: Update, context: CallbackContext):
    text = """⭐ <b>Отзывы клиентов</b>

«Очень благодарна за помощь с договором аренды! Всё сделали быстро и качественно.» - <i>Анна К.</i>

«Помогли решить спор с застройщиком, вернули деньги за квартиру.» - <i>Сергей М.</i>

«Консультация была очень полезной, всё объяснили доступным языком.» - <i>Марина П.</i>"""
    await update.message.reply_text(text, parse_mode='HTML')

async def handle_contact(update: Update, context: CallbackContext):
    text = """📞 <b>Связь с юристом</b>

💬 <b>Telegram:</b> @ваш_юрист
📧 <b>Email:</b> lawyer@example.com
🕒 <b>Время работы:</b> Пн-Пт 9:00-18:00

<b>Для оперативной связи:</b>
Напишите ваш вопрос прямо сейчас"""
    await update.message.reply_text(text, parse_mode='HTML')

async def handle_message(update: Update, context: CallbackContext):
    user_message = update.message.text
    user_name = update.message.from_user.first_name
    user_id = update.message.from_user.id
    username = update.message.from_user.username or user_name

    # Определяем тип услуги
    service_type = "консультация"
    if any(word in user_message.lower() for word in ['договор', 'документ', 'иск']):
        service_type = "составление документов"
    elif any(word in user_message.lower() for word in ['суд', 'представительство']):
        service_type = "судебное представительство"

    # Сохраняем заявку
    order_id = save_client(user_id, username, user_message, service_type)
    
    # Отправляем уведомление админу
    await notify_admin(context.bot, ADMIN_CHAT_ID, order_id, user_name, username, user_message, service_type)

    # Ответ пользователю
    if any(word in user_message.lower() for word in ['срочно', 'срочная']):
        response_text = f"🔔 <b>СРОЧНЫЙ ЗАПРОС #{order_id} ПРИНЯТ!</b>\n\n{user_name}, я свяжусь с вами в ближайшие 10-15 минут."
    else:
        response_text = f"✅ <b>ЗАПРОС #{order_id} ПРИНЯТ</b>\n\n{user_name}, я изучу ваш вопрос и свяжусь с вами в течение 1 часа."
    
    await update.message.reply_text(response_text, parse_mode='HTML')

def main():
    try:
        app = Application.builder().token(TOKEN).build()
        
        app.add_handler(CommandHandler("start", start))
        app.add_handler(MessageHandler(filters.Text("📋 Услуги и цены"), handle_services))
        app.add_handler(MessageHandler(filters.Text("💬 Консультация"), handle_consultation))
        app.add_handler(MessageHandler(filters.Text("👨‍⚖️ О юристе"), handle_about))
        app.add_handler(MessageHandler(filters.Text("⭐ Отзывы"), handle_reviews))
        app.add_handler(MessageHandler(filters.Text("📞 Связаться"), handle_contact))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        logger.info("🤖 Бот запущен и готов к работе!")
        app.run_polling()
        
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")

if __name__ == '__main__':
    main()