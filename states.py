from aiogram.fsm.state import State, StatesGroup

# --- İSTİFADƏÇİ STATES ---
class PromoState(StatesGroup):
    code = State()

class TransferState(StatesGroup):
    target_id = State()
    amount = State()

class WithdrawState(StatesGroup):
    amount = State()

class AdOrderState(StatesGroup):
    title = State()
    link = State()
    confirm = State()

class SupportState(StatesGroup):
    message = State()

# --- ADMIN STATES ---
class AdminAddTask(StatesGroup):
    title = State()
    link = State()
    reward = State()
    chat_id = State()

class AdminAddProduct(StatesGroup):
    category = State()
    name = State()
    price = State()
    description = State()
    image_url = State()

class AdminBroadcast(StatesGroup):
    message = State()

class AdminBalance(StatesGroup):
    user_id = State()
    amount = State()

class AdminPromo(StatesGroup):
    code = State()
    amount = State()
    limit = State()

class AdminReplySupport(StatesGroup):
    reply = State()
