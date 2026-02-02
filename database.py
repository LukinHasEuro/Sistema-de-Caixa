import sqlite3

DB_NAME = "caixa.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    # Tabela de Pedidos
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT,
            status TEXT NOT NULL,
            metodo_pagamento TEXT,
            total REAL DEFAULT 0,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
            pronto_em DATETIME
        )
    """)
    # Tabela de Itens - Agora com QUANTIDADE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS itens_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            quantidade INTEGER DEFAULT 1, 
            observacao TEXT, 
            FOREIGN KEY (pedido_id) REFERENCES pedidos (id)
        )
    """)
    conn.commit()
    conn.close()
    print("Banco de dados inicializado.")