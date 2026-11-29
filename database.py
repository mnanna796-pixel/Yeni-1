import aiosqlite
from config import DB_PATH
from datetime import datetime

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # İstifadəçilər
        await db.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, full_name TEXT, username TEXT, phone TEXT,
            balance REAL DEFAULT 0.0, referal_id INTEGER, referal_count INTEGER DEFAULT 0, 
            last_bonus TEXT, reg_date TEXT, is_vip INTEGER DEFAULT 0, is_blocked INTEGER DEFAULT 0)""")
        
        # Məhsullar
        await db.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, name TEXT, 
            price REAL, description TEXT, image_url TEXT)""")
        
        # Məcburi Abunəlik
        await db.execute("""CREATE TABLE IF NOT EXISTS force_subs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT, link TEXT, type TEXT)""")
        
        # Tapşırıqlar
        await db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, link TEXT, 
            reward REAL, chat_id TEXT, status TEXT DEFAULT 'active')""")
        
        # Tapşırıq Tarixçəsi (Təkrar qazanmanın qarşısını almaq üçün)
        await db.execute("""CREATE TABLE IF NOT EXISTS task_completions (
            user_id INTEGER, task_id INTEGER, PRIMARY KEY (user_id, task_id))""")
        
        # Promo Kodlar
        await db.execute("""CREATE TABLE IF NOT EXISTS promo_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE, amount REAL, 
            usage_limit INTEGER, used_count INTEGER DEFAULT 0, is_active INTEGER DEFAULT 1)""")
        
        # Reklam Sifarişləri
        await db.execute("""CREATE TABLE IF NOT EXISTS ad_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, ad_type TEXT, 
            title TEXT, link TEXT, price REAL, status TEXT DEFAULT 'pending', created_at TEXT)""")
        
        # Sifarişlər (Xmarket üçün)
        await db.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER, 
            price REAL, status TEXT DEFAULT 'pending', created_at TEXT)""")
        
        # Əməliyyat Tarixçəsi (Loglar)
        await db.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount REAL, 
            reason TEXT, date TEXT)""")

        # Pul çıxarışı sorğuları
        await db.execute("""CREATE TABLE IF NOT EXISTS withdraw_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount REAL, 
            status TEXT DEFAULT 'pending', created_at TEXT)""")

        # Admini bazaya əlavə et
        from config import ADMIN_ID
        await db.execute("INSERT OR IGNORE INTO users (user_id, full_name, balance) VALUES (?, ?, ?)", (ADMIN_ID, "Admin", 1000.0))
        
        # Məcburi abunəlikləri əlavə et (əgər boşdursa)
        async with db.execute("SELECT COUNT(*) FROM force_subs") as cursor:
            if (await cursor.fetchone())[0] == 0:
                from config import CHANNEL_ID, CHANNEL_URL, CHAT_ID, CHAT_URL
                await db.execute("INSERT INTO force_subs (chat_id, link, type) VALUES (?, ?, ?)", (CHANNEL_ID, CHANNEL_URL, "kanal"))
                await db.execute("INSERT INTO force_subs (chat_id, link, type) VALUES (?, ?, ?)", (CHAT_ID, CHAT_URL, "qrup"))
        
        await db.commit()

# --- KÖMƏKÇİ FUNKSİYALAR ---
async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            return await cursor.fetchone()

async def update_balance(user_id: int, amount: float, reason: str = "Sistem"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        await db.execute("INSERT INTO transactions (user_id, amount, reason, date) VALUES (?, ?, ?, ?)", (user_id, amount, reason, now))
        await db.commit()

async def get_products(category: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        if category:
            async with db.execute("SELECT * FROM products WHERE category = ?", (category,)) as cursor:
                return await cursor.fetchall()
        else:
            async with db.execute("SELECT * FROM products") as cursor:
                return await cursor.fetchall()
