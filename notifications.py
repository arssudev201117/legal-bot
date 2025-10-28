async def notify_admin(bot, admin_chat_id, order_id, user_name, username, message, service_type):
    if not admin_chat_id:
        return
    
    notification = f"""🚨 <b>НОВАЯ ЗАЯВКА #{order_id}</b>

👤 <b>Клиент:</b> {user_name} (@{username})
📞 <b>ID:</b> <code>{order_id}</code>
💼 <b>Услуга:</b> {service_type}
📝 <b>Сообщение:</b> {message}

⏰ <b>Время:</b> {__import__('datetime').datetime.now().strftime('%H:%M %d.%m.%Y')}"""
    
    try:
        await bot.send_message(admin_chat_id, notification, parse_mode='HTML')
    except Exception as e:
        print(f"Ошибка отправки уведомления: {e}")
