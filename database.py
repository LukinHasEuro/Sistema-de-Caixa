import sqlite3

DB_NAME = "caixa.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT,
            nome_cliente TEXT DEFAULT '',
            status TEXT NOT NULL,
            metodo_pagamento TEXT,
            total REAL DEFAULT 0,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
            pronto_em DATETIME,
            idempotency_key TEXT
        )
    """)


    # Garante que a mesma idempotency_key nunca gere dois pedidos, mesmo
    # em caso de duas requisições concorrentes (proteção contra corrida).
    cur.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_pedidos_idempotency_key
        ON pedidos(idempotency_key)
        WHERE idempotency_key IS NOT NULL
    """)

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

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sessoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_acesso TEXT UNIQUE NOT NULL,
            token_refresh TEXT UNIQUE NOT NULL,
            expira_em DATETIME NOT NULL,
            refresh_expira_em DATETIME NOT NULL,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            user_agent TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("Banco de dados inicializado.")