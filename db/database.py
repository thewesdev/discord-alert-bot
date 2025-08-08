import sqlite3

PRODUCT_TABLE = '''
CREATE TABLE IF NOT EXISTS products (
    LINK TEXT PRIMARY KEY,
    TITLE TEXT NOT NULL,
    IMAGE_URL TEXT NOT NULL,
    PIX_PRICE REAL NOT NULL,
    REAL_PRICE REAL NOT NULL,
    DISCOUNT_1X INTEGER NOT NULL,
    INSTALLMENT INTEGER NOT NULL
)
'''

CHANNEL_TABLE = '''
CREATE TABLE IF NOT EXISTS channels (
    GUILD_ID INT PRIMARY KEY,
    CHANNEL_ID INT NOT NULL UNIQUE
)
'''

SENT_PRODUCTS_TABLE = '''
CREATE TABLE IF NOT EXISTS sent_products (
    LINK TEXT PRIMARY KEY
)
'''

class Database:
    def __init__(self, db_path : str):
        self.db_path : str = db_path
        self.conn = sqlite3.connect(db_path)

        self.__init_db()
    
    def __init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(PRODUCT_TABLE)
            cursor.execute(CHANNEL_TABLE)
            cursor.execute(SENT_PRODUCTS_TABLE)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_link ON products(LINK)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sent_products_link ON sent_products(LINK)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_channels_guild_id ON channels(GUILD_ID)")
            conn.commit()
    
    def add_products(self, products : list[tuple[str, str, str, float, float, int, int]]):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.executemany(
                "INSERT OR IGNORE INTO products (LINK, TITLE, IMAGE_URL, PIX_PRICE, REAL_PRICE, DISCOUNT_1X, INSTALLMENT) VALUES (?, ?, ?, ?, ?, ?, ?)",
                products
            )
            conn.commit()
            print('\033[33m[DB]\033[0m Products Added')
    
    def add_channel(self, guild_id : int, channel_id : int):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO channels (GUILD_ID, CHANNEL_ID) VALUES (?, ?)",
                (guild_id, channel_id)
            )
            conn.commit()
            print('\033[33m[DB]\033[0m Channel Added')
    
    def get_all_channels(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT CHANNEL_ID FROM channels")
            print('\033[33m[DB]\033[0m All Channels Getted')
            return cursor.fetchall()

    def get_all_products(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products")
            print('\033[33m[DB]\033[0m All Products Getted')
            return cursor.fetchall()

    def get_random_product(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE LINK NOT IN (SELECT LINK FROM sent_products) ORDER BY RANDOM() LIMIT 1")
            print('\033[33m[DB]\033[0m Random Product Getted')
            return cursor.fetchone()
    
    def is_registered_product(self, link : str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM (SELECT LINK FROM products UNION SELECT LINK FROM sent_products) WHERE LINK=?", (link,))
            return cursor.fetchone() is not None
    
    def has_any_product(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT EXISTS(SELECT 1 FROM products LIMIT 1)")
            return cursor.fetchone()[0] == 1

    def mark_product_as_sent(self, product : tuple[str, str, str, float, float, int, int]):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products WHERE LINK=?", (product[0],))
            cursor.execute("INSERT OR IGNORE INTO sent_products (LINK) VALUES (?)", (product[0],))
            conn.commit()
    
    def delete_channel(self, guild_id : int):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM channels WHERE GUILD_ID=?",
                (guild_id,)
            )
            print('\033[33m[DB]\033[0m Channel Deleted')
            conn.commit()
