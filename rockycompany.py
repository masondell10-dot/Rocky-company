import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, CallbackContext

# Включаем логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Список товаров
products = {
    "1": {"name": "Игровой бот тг", "price": 499},
    "2": {"name": "Исправление/добпвлений функций", "price": 499},
    "3": {"name": "Чат менеджер тг", "price": 799},
}

# Команда /start
def start(update: Update, context: CallbackContext) -> None:
    update.message.reply_text('Добро пожаловать в магазин! Используйте /shop для просмотра товаров.')

# Команда /shop
def shop(update: Update, context: CallbackContext) -> None:
    keyboard = [[InlineKeyboardButton(product["name"], callback_data=product_id) for product_id, product in products.items()]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text('Выберите товар:', reply_markup=reply_markup)

# Обработка нажатия на кнопку товара
def button(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    query.answer()
    
    product_id = query.data
    product = products[product_id]
    
    query.edit_message_text(text=f"{product['name']} - {product['price']}₽\n\nДля покупки используйте команду /buy {product_id}")

# Команда /buy
def buy(update: Update, context: CallbackContext) -> None:
    if context.args:
        product_id = context.args[0]
        if product_id in products:
            product = products[product_id]
            update.message.reply_text(f"Подтвердите действие: {product['name']} за {product['price']}₽!")
            
            # Показываем реплай-клавиатуру с кнопкой "Подтвердить"
            reply_keyboard = [['Подтвердить']]
            markup = ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True)
            update.message.reply_text(
                f'Переведите {product["price"]}₽ на карту: 2200154587034066\n\n'
                'Нажмите "Подтвердить", когда закончите.', 
                reply_markup=markup
            )
        else:
            update.message.reply_text("Такого товара нет.")
    else:
        update.message.reply_text("Пожалуйста, укажите ID товара для покупки. Например: /buy 1")

# Функция для обработки текстовых сообщений
def handle_message(update: Update, context: CallbackContext) -> None:
    if update.message.text == 'Подтвердить':
        update.message.reply_text('Пожалуйста, отправьте скриншот перевода.')
    else:
        update.message.reply_text('Пожалуйста, используйте команду /buy для покупки товаров.')

# Функция для обработки фотографий (скриншотов)
def handle_photo(update: Update, context: CallbackContext) -> None:
    # Получаем файл фотографии
    photo_file = update.message.photo[-1].get_file()
    # Сохраняем файл на диск
    photo_file.download('screenshot.png')
    
    # Отправляем скриншот администратору
    admin_chat_id = '7908003796'
    context.bot.send_photo(chat_id=admin_chat_id, photo=open('screenshot.png', 'rb'))
    
    update.message.reply_text('Скриншот перевода отправлен администратору! Ожидайте подтверждения оплаты.')

# Основная функция
def main() -> None:
    # Инициализация Updater с вашим токеном
    updater = Updater("7507147338:AAF_31XA4bZAw1coMSq7Bf9Fn_Vm3GNzJWQ")

    # Получаем диспетчер для регистрации обработчиков
    dispatcher = updater.dispatcher

    # Регистрация обработчиков команд
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("shop", shop))
    dispatcher.add_handler(CallbackQueryHandler(button))
    dispatcher.add_handler(CommandHandler("buy", buy))
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))
    dispatcher.add_handler(MessageHandler(Filters.photo, handle_photo))

    # Запуск бота
    updater.start_polling()
    print("Бот запущен...")
    updater.idle()

if __name__ == '__main__':
    main()