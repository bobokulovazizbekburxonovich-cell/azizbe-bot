import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio
import json
import os

# Logging
logging.basicConfig(level=logging.INFO)

# Sozlamalar
BOT_TOKEN = "8259217208:AAGC5mMs5oYXxbIevOtrAwnf4Chuwci4_nM"  # Bu yerga o'z bot tokeningizni kiriting
ADMIN_ID = 6192627258
CHANNEL_USERNAME = "@azizbestore"
PRICES_FILE = "prices.json"

# Default narxlar (HTML format)
DEFAULT_PRICES = {
    "premium": """<b>С учётом входа в аккаунт:</b>
<b>подписка на месяц — 49 000 сум</b>
<b>подписка на год — 289 000 сум</b>

<b>Премиум (без входа):</b>
<b>подписка на 3 месяца — 170 000 сум</b>
<b>подписка на 6 месяца — 225 000 сум</b>
<b>подписка на год  — 400 000 сум</b>

t.me/bobokulov | t.me/mykelli""",
    
    "stars": """<b>Маленькие пакеты:</b>
<b>50 — 15 000 сум</b>
<b>75  — 25 000 сум</b>
<b>100 — 30 000 сум</b>
<b>150 — 45 000 сум</b>
<b>200 — 60 000 сум</b>
<b>250 — 75 000 сум</b>
<b>300 — 90 000 сум</b>
<b>350 — 105 000 сум</b>

<b>Средние пакеты:</b>
<b>500 — 135 000 сум</b>
<b>600 — 162 000 сум</b>
<b>700 — 189 000 сум</b>
<b>800 — 216 000 сум</b>
<b>900 — 243 000 сум</b>
<b>1000 — 270 000 сум</b>

<b>Большие пакеты:</b>
<b>1500 — 360 000 сум</b>
<b>2000 — 480 000 сум</b>
<b>2500 — 600 000 сум</b>
<b>3000 — 720 000 сум</b>
<b>3500 — 840 000 сум</b> 
<b>4000 — 960 000 сум</b>
<b>4500 — 1 080 000 сум</b>
<b>5000 — 1 200 000 сум</b>
<b>5000+ = 230 сум за шт</b>

t.me/bobokulov | t.me/mykelli""",
    
    "roblox": """<b>80 robux — 15 000 сум</b>
<b>400+100 robux — 75 000 сум</b>
<b>800 + 200 robux — 150 000 сум</b>
<b>1700 + 300 robux — 300 000 сум</b>
<b>4500 + 725 robux — 750 000 сум</b>
<b>10000 + 1000 robux — 1 500 000 сум</b> 
<b>22500 + 1500 robux — 3 000 000 сум</b>

<b>Roblox Premium — 150 000/месяц</b>
<b>после покупки Roblox Premium:</b>
<b>1000 robux каждый месяц</b>
<b>скидка до 35% на покупки robux</b>

t.me/bobokulov | t.me/mykelli""",
    
    "brawl": """<b>pro pass — 183 000 сум | +1250 ID | =2000 опыта</b>
<b>brawl pass plus — 75 000 сум | +500 ID | =30%</b>
<b>brawl pass — 54 000 сум | +350 ID | =10%</b>

<b>30+3 gem — 15 000 сум | +100 ID</b>
<b>80+8 gem — 37 000 сум | +250 ID</b>
<b>170+17 gem — 75 000 сум | +500 ID</b>
<b>360+36 gem — 149 000 сум | +1000 ID</b>
<b>950+95 gem — 378 000 сум | +2500 ID</b> 
<b>2000+200 gem — 743 000 сум | +5000 ID</b>

<b>и любой товар из магазина!</b>

t.me/bobokulov | t.me/mykelli""",
    
    "nft": """<b>я помогу вам с покупкой NFT-подарка, но только через @portals. вы можете выбрать любой подарок, который вас интересует, и мы рассчитаем его стоимость. если цена вас устроит, мы заключим договор, а если нет — то нет.</b>

<b>с радостью помогу вам приобрести Telegram username через сервис fragment.com. вы можете выбрать любой понравившийся вам никнейм, и мы рассчитаем его стоимость. если цена вас устроит, мы заключим договор. в противном случае, увы, не получится.</b>

<b>после покупки я помогу вам с активацией вашего нового имени на канале или личном аккаунте — это не имеет значения!</b>

t.me/bobokulov | t.me/mykelli"""
}

# States admin panel uchun
class AdminStates(StatesGroup):
    waiting_for_category = State()
    waiting_for_new_price = State()

# Narxlarni yuklash va saqlash
def load_prices():
    if os.path.exists(PRICES_FILE):
        with open(PRICES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return DEFAULT_PRICES.copy()

def save_prices(prices):
    with open(PRICES_FILE, 'w', encoding='utf-8') as f:
        json.dump(prices, f, ensure_ascii=False, indent=2)

prices = load_prices()

# Bot va dispatcher
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Menu tugmalari
def get_main_menu():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/premium"), KeyboardButton(text="/stars")],
            [KeyboardButton(text="/roblox"), KeyboardButton(text="/brawl")],
            [KeyboardButton(text="/nft"), KeyboardButton(text="/help")]
        ],
        resize_keyboard=True
    )
    return keyboard

# Kanal tekshirish
async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# /start komandasi
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    
    # Kanal a'zoligini tekshirish
    is_subscribed = await check_subscription(user_id)
    
    if not is_subscribed:
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
                [InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check_subscription")]
            ]
        )
        await message.answer(
            "<b>Для использования бота необходимо подписаться на наш канал!</b>\n\n"
            "<b>После подписки нажмите кнопку ниже:</b>",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        return
    
    # Xush kelibsiz xabari
    welcome_text = """<b>Добро пожаловать в "Азизбе store"</b>

<b>Здесь ты можешь купить:</b>
<b>🌟Telegram Premium</b>
<b>✨Telegram Stars</b>
<b>🔹Roblox (Robux)</b>
<b>💎Brawl Pass (plus, pro pass) / Gem</b> 
<b>🎁NFT подарки и Telegram Username</b>

<b>Чтобы посмотреть прайс используй команды!</b>
<b>команды: /help</b>"""
    
    await message.answer(welcome_text, reply_markup=get_main_menu(), parse_mode="HTML")

# Obunani tekshirish callback
@dp.callback_query(F.data == "check_subscription")
async def check_sub_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    is_subscribed = await check_subscription(user_id)
    
    if is_subscribed:
        welcome_text = """<b>Добро пожаловать в "Азизбе store"</b>

<b>Здесь ты можешь купить:</b>
<b>🌟Telegram Premium</b>
<b>✨Telegram Stars</b>
<b>🔹Roblox (Robux)</b>
<b>💎Brawl Pass (plus, pro pass) / Gem</b> 
<b>🎁NFT подарки и Telegram Username</b>

<b>Чтобы посмотреть прайс используй команды!</b>
<b>команды: /help</b>"""
        
        await callback.message.edit_text(welcome_text, parse_mode="HTML")
        await callback.message.answer("<b>Выберите команду из меню:</b>", reply_markup=get_main_menu(), parse_mode="HTML")
    else:
        await callback.answer("❌ Вы еще не подписались на канал!", show_alert=True)

# /help komandasi
@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = """<b>/premium = Telegram Premium</b>
<b>/stars = Telegram Stars</b>
<b>/roblox = Roblox</b>
<b>/brawl = Brawl Stars</b>
<b>/nft = NFT / Username</b>"""
    
    await message.answer(help_text, parse_mode="HTML")

# /premium komandasi
@dp.message(Command("premium"))
async def cmd_premium(message: types.Message):
    await message.answer(prices["premium"], parse_mode="HTML")

# /stars komandasi
@dp.message(Command("stars"))
async def cmd_stars(message: types.Message):
    await message.answer(prices["stars"], parse_mode="HTML")

# /roblox komandasi
@dp.message(Command("roblox"))
async def cmd_roblox(message: types.Message):
    await message.answer(prices["roblox"], parse_mode="HTML")

# /brawl komandasi
@dp.message(Command("brawl"))
async def cmd_brawl(message: types.Message):
    await message.answer(prices["brawl"], parse_mode="HTML")

# /nft komandasi
@dp.message(Command("nft"))
async def cmd_nft(message: types.Message):
    await message.answer(prices["nft"], parse_mode="HTML")

# Admin panel
@dp.message(Command("admin"))
async def cmd_admin(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("<b>❌ У вас нет доступа к админ панели!</b>", parse_mode="HTML")
        return
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Изменить Premium", callback_data="edit_premium")],
            [InlineKeyboardButton(text="⭐ Изменить Stars", callback_data="edit_stars")],
            [InlineKeyboardButton(text="🎮 Изменить Roblox", callback_data="edit_roblox")],
            [InlineKeyboardButton(text="💎 Изменить Brawl Stars", callback_data="edit_brawl")],
            [InlineKeyboardButton(text="🎁 Изменить NFT/Username", callback_data="edit_nft")]
        ]
    )
    
    await message.answer("<b>👨‍💼 Админ Панель</b>\n\n<b>Выберите категорию для изменения прайса:</b>", 
                        reply_markup=keyboard, parse_mode="HTML")

# Admin panel callbacks
@dp.callback_query(F.data.startswith("edit_"))
async def edit_price_callback(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Доступ запрещен!", show_alert=True)
        return
    
    category = callback.data.split("_")[1]
    await state.update_data(category=category)
    await state.set_state(AdminStates.waiting_for_new_price)
    
    category_names = {
        "premium": "Premium",
        "stars": "Stars",
        "roblox": "Roblox",
        "brawl": "Brawl Stars",
        "nft": "NFT/Username"
    }
    
    await callback.message.edit_text(
        f"<b>📝 Изменение прайса для {category_names[category]}</b>\n\n"
        f"<b>Текущий прайс:</b>\n\n{prices[category]}\n\n"
        f"<b>Отправьте новый прайс:</b>",
        parse_mode="HTML"
    )

# Yangi praysni qabul qilish
@dp.message(AdminStates.waiting_for_new_price)
async def process_new_price(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    data = await state.get_data()
    category = data['category']
    
    new_price = message.text
    prices[category] = new_price
    save_prices(prices)
    
    await message.answer(f"<b>✅ Прайс для {category} успешно обновлен!</b>", parse_mode="HTML")
    await state.clear()

# Botni ishga tushirish
async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
