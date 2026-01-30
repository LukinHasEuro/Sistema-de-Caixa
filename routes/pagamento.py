from flask import Blueprint, render_template, redirect
from database import get_connection
from utils.codigo import gerar_codigo
from utils.qr import gerar_qr
from utils.print import imprimir_codigo
from utils.export_utils import salvar_backup_excel

pagamento_bp = Blueprint("pagamento", __name__, url_prefix="/pagamento")

@pagamento_bp.route("/pix/<int:pedido_id>")
def pix(pedido_id):
    qr = gerar_qr(f"PIX_FAKE_PEDIDO_{pedido_id}", pedido_id)
    return render_template("pagamento/pix.html", pedido_id=pedido_id, qr=qr)

@pagamento_bp.route("/confirmar/<int:pedido_id>")
def confirmar(pedido_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT codigo, status FROM pedidos WHERE id = ?",
        (pedido_id,)
    )
    pedido = cur.fetchone()

    if not pedido:
        conn.close()
        return "Pedido não encontrado", 404

    if pedido["codigo"]:
        codigo = pedido["codigo"]

    else:
        codigo = gerar_codigo()
        cur.execute(
            """
            UPDATE pedidos
            SET status = 'em_preparo', codigo = ?
            WHERE id = ?
            """,
            (codigo, pedido_id)
        )
        conn.commit()
        imprimir_codigo(codigo)
        salvar_backup_excel()
    conn.close()

    return f"""
        <h1>Pedido confirmado!</h1>
        <h2>Código para retirada:</h2>
        <h1 style="font-size:80px;">{codigo}</h1>
    """
