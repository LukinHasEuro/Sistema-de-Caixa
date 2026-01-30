from db.connection import get_connection

def criar_pedido():
    conn = get_connection()
    c = conn.cursor()

    c.execute(
        "INSERT INTO pedidos (status) VALUES (?)",
        ("iniciado",)
    )

    pedido_id = c.lastrowid
    conn.commit()
    conn.close()

    return pedido_id
