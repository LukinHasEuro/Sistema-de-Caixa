from db.connection import get_connection

def confirmar_pagamento(pedido_id, forma):
    conn = get_connection()
    conn.execute("""
        UPDATE pedidos
        SET status='pago', forma_pagamento=?
        WHERE id=?
    """, (forma, pedido_id))
    conn.commit()
    conn.close()

def cancelar_pedido(pedido_id):
    conn = get_connection()
    conn.execute("""
        UPDATE pedidos
        SET status='cancelado'
        WHERE id=? AND status IN ('iniciado','aguardando_pagamento')
    """, (pedido_id,))
    conn.commit()
    conn.close()
