from flask import Blueprint, render_template
from database import get_connection
from datetime import datetime, timedelta

telao_bp = Blueprint("telao", __name__, url_prefix="/telao")

@telao_bp.route("/")
def telao():
    # 1. Calcula exatamente qual é o horário limite (agora - 5 minutos)
    limite_br = (datetime.now() - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
    
    conn = get_connection()
    # 2. A query agora é simples: 
    # Mostra se for 'em_preparo' OU se for 'pronto' feito DEPOIS do limite.
    pedidos = conn.execute(
        """
        SELECT codigo, status, nome_cliente
        FROM pedidos 
        WHERE status = 'em_preparo' 
           OR (status = 'pronto' AND pronto_em > ?)
        ORDER BY status DESC, id DESC
        """,
        (limite_br,) # Passamos o horário calculado pelo Python aqui
    ).fetchall()
    conn.close()
    
    return render_template("telao/index.html", pedidos=pedidos)