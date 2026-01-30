from flask import Blueprint, render_template, redirect
from database import get_connection
from utils.codigo import gerar_codigo
from utils.qr import gerar_qr
from utils.print import imprimir_codigo
from utils.export_utils import salvar_backup_excel
import time

pagamento_bp = Blueprint("pagamento", __name__, url_prefix="/pagamento")

@pagamento_bp.route("/pix/<int:pedido_id>")
def pix(pedido_id):

    qr = gerar_qr(f"PIX_FAKE_PEDIDO_{pedido_id}", pedido_id)
    return render_template("pagamento/pix.html", pedido_id=pedido_id, qr=qr)
@pagamento_bp.route("/dinheiro/<int:pedido_id>")
def dinheiro(pedido_id):
    conn = get_connection()
    pedido = conn.execute("SELECT total FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    conn.close()
    valor = pedido[0] if pedido else 0
    return render_template("pagamento/dinheiro.html", pedido_id=pedido_id, valor=valor)

@pagamento_bp.route("/confirmar/<int:pedido_id>")
def confirmar(pedido_id):
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT codigo, status FROM pedidos WHERE id = ?", (pedido_id,))
    pedido = cur.fetchone()

    if not pedido:
        conn.close()
        return "Pedido não encontrado", 404

    codigo_atual = pedido[0] if isinstance(pedido, tuple) else pedido['codigo']

    if codigo_atual and codigo_atual != '---':
        codigo = codigo_atual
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
        
        # Ações automáticas após confirmação
        try:
            imprimir_codigo(codigo) 
        except:
            print("Erro ao imprimir, verifique a impressora.")
            
        salvar_backup_excel()
    
    conn.close()

    return f"""
    <div style="text-align:center; font-family:sans-serif; padding-top:50px; background:#1a1a1a; color:white; height:100vh;">
        <h1 style="color:#ffcc00;">✅ Pagamento Confirmado!</h1>
        <p>Seu pedido já foi enviado para a cozinha.</p>
        <div style="margin:40px auto; width:200px; background:#2d2d2d; padding:20px; border-radius:15px; border:2px solid #ffcc00;">
            <span style="font-size:1.2rem; display:block; color:#888;">CÓDIGO DE RETIRADA</span>
            <span style="font-size:80px; font-weight:bold; color:#ffcc00;">{codigo}</span>
        </div>
        <p>Acompanhe pelo painel de senhas.</p>
        <p>Um atendente irá entregar sua senha impressa em breve.</p>
        <br>
        <a href="/pedido/" style="color:#ffcc00; text-decoration:none; border:1px solid #ffcc00; padding:10px 20px; border-radius:20px;">VOLTAR AO INÍCIO</a>
        <script>
            setTimeout(() => {{ window.location.href = "/pedido/"; }}, 10000);
        </script>
    </div>
    """