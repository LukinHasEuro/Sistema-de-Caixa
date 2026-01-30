from db.connection import get_connection

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        status TEXT NOT NULL,
        total REAL DEFAULT 0,
        pronto_em DATETIME
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER,
        nome TEXT,
        preco REAL,
        FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
    )
    """)

    conn.commit()
    conn.close()
