import os
from datetime import datetime
import pandas as pd
from db.connection import get_connection

def exportar_excel():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT p.codigo, p.data_hora, p.total, p.status,
               p.forma_pagamento, i.produto, i.quantidade, i.preco
        FROM pedidos p
        LEFT JOIN itens_pedido i ON p.id = i.pedido_id
    """, conn)
    conn.close()

    os.makedirs("export", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"pedidos_feira_{timestamp}.xlsx"
    path = os.path.join("export", filename)

    df.to_excel(path, index=False)
    return path
