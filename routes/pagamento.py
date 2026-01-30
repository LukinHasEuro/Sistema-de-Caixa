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
    # 1. Conecta ao banco para buscar o valor real do pedido
    conn = get_connection()
    pedido = conn.execute("SELECT total FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    conn.close()

    # 2. Verifica se o pedido existe e pega o valor
    valor_total = pedido[0] if pedido else 0

    # 3. Gera o QR Code
    qr = gerar_qr(f"PIX_FAKE_PEDIDO_{pedido_id}", pedido_id)

    return render_template("pagamento/pix.html", 
                           pedido_id=pedido_id, 
                           qr=qr, 
                           valor=valor_total)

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

    # Pegamos o código atual
    codigo_row = pedido['codigo'] if isinstance(pedido, dict) or hasattr(pedido, 'keys') else pedido[0]

    if not codigo_row or codigo_row == '---':
        codigo = gerar_codigo()
        cur.execute(
            "UPDATE pedidos SET status = 'em_preparo', codigo = ? WHERE id = ?", 
            (codigo, pedido_id)
        )
        
        cur.execute("SELECT nome, observacao FROM itens_pedido WHERE pedido_id = ?", (pedido_id,))
        itens_para_cozinha = cur.fetchall()
        
        conn.commit()
        
        try:
            imprimir_codigo(codigo, itens_para_cozinha) 
        except Exception as e:
            print(f"Erro ao imprimir: {e}")
            
        salvar_backup_excel()
    else:
        codigo = codigo_row
        cur.execute("SELECT nome, observacao FROM itens_pedido WHERE pedido_id = ?", (pedido_id,))
        itens_para_cozinha = cur.fetchall()
    
    conn.close()

    lista_html = ""
    for item in itens_para_cozinha:
        nome = item['nome'] if isinstance(item, dict) or hasattr(item, 'keys') else item[0]
        obs = item['observacao'] if isinstance(item, dict) or hasattr(item, 'keys') else item[1]
        
        lista_html += f"<li style='margin-bottom:5px;'><strong>{nome}</strong>"
        if obs and obs.strip():
            lista_html += f" <br><span style='color:#ff4444; font-size:0.9rem;'>({obs})</span>"
        lista_html += "</li>"

    return f"""
    <div style="text-align:center; font-family:sans-serif; padding:40px 20px; background:#1a1a1a; color:white; min-height:100vh;">
        <h1 style="color:#ffcc00; margin-bottom:10px;">✅ Pedido Confirmado!</h1>
        <p style="color:#aaa;">Seu pedido foi enviado para a cozinha.</p>
        
        <div style="margin:30px auto; width:220px; background:#2d2d2d; padding:20px; border-radius:15px; border:2px solid #ffcc00; box-shadow: 0 0 20px rgba(255,204,0,0.2);">
            <span style="font-size:1rem; display:block; color:#888; letter-spacing:1px;">SUA SENHA</span>
            <span style="font-size:80px; font-weight:bold; color:#ffcc00; line-height:1;">{codigo}</span>
        </div>

        <div style="max-width:350px; margin: 0 auto 30px auto; background:#252525; padding:15px; border-radius:10px; text-align:left; border-left:4px solid #ffcc00;">
            <h4 style="margin:0 0 10px 0; color:#888; font-size:0.9rem; text-transform:uppercase;">Resumo do Pedido:</h4>
            <ul style="list-style:none; padding:0; margin:0; font-size:1.1rem;">
                {lista_html}
            </ul>
        </div>

        <p style="color:#888; font-size:0.9rem;">Acompanhe sua senha no painel de chamadas.</p>
        <br>
        <a href="/pedido/" style="color:#1a1a1a; background:#ffcc00; text-decoration:none; font-weight:bold; padding:15px 30px; border-radius:30px; display:inline-block;">NOVO PEDIDO</a>
        
        <script>
            setTimeout(() => {{ window.location.href = "/pedido/"; }}, 15000);
        </script>
    </div>
    """