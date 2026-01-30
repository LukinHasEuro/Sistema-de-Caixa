from flask import Blueprint, render_template, send_file
from database import get_connection
from datetime import datetime
import pandas as pd

export_bp = Blueprint("export", __name__, url_prefix="/export")

@export_bp.route("/")
def index():
    return render_template("export/index.html")

@export_bp.route("/excel")
def excel():
    conn = get_connection()

    query = """
        SELECT 
          p.id AS pedido_id,
          p.codigo,
          p.status,
          p.pronto_em,
          i.nome AS item,
          i.preco,
          p.total
    FROM pedidos p
    JOIN itens_pedido i ON i.pedido_id = p.id
    ORDER BY p.id
"""


    df = pd.read_sql_query(query, conn)
    conn.close()

    nome_arquivo = datetime.now().strftime(
        "pedidos_feira_%Y-%m-%d_%H-%M.xlsx"
    )

    df.to_excel(nome_arquivo, index=False)

    return send_file(nome_arquivo, as_attachment=True)
