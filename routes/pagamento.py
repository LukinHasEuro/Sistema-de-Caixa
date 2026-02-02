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

    codigo_row = pedido['codigo'] if isinstance(pedido, dict) or hasattr(pedido, 'keys') else pedido[0]

    # Busca itens COM QUANTIDADE para impressão e tela
    if not codigo_row or codigo_row == '---':
        codigo = gerar_codigo()
        cur.execute("UPDATE pedidos SET status = 'em_preparo', codigo = ? WHERE id = ?", (codigo, pedido_id))
        
        # SQL atualizado para pegar quantidade também
        cur.execute("SELECT nome, observacao, quantidade FROM itens_pedido WHERE pedido_id = ?", (pedido_id,))
        itens_para_cozinha = cur.fetchall()
        
        conn.commit()
        
        try:
            imprimir_codigo(codigo, itens_para_cozinha) 
        except Exception as e:
            print(f"Erro ao imprimir: {e}")
            
        salvar_backup_excel()
    else:
        codigo = codigo_row
        cur.execute("SELECT nome, observacao, quantidade FROM itens_pedido WHERE pedido_id = ?", (pedido_id,))
        itens_para_cozinha = cur.fetchall()
    
    conn.close()

    # Monta a lista visual para o cliente no tablet
    lista_html = ""
    for item in itens_para_cozinha:
        if isinstance(item, dict) or hasattr(item, 'keys'):
            nome, obs, qtd = item['nome'], item['observacao'], item['quantidade']
        else:
            nome, obs, qtd = item[0], item[1], item[2]
        
        # Exibe "2x Hamburguer" na tela de confirmação
        lista_html += f"<li style='margin-bottom:10px;'>{qtd}x <strong>{nome}</strong>"
        if obs and obs.strip():
            lista_html += f" <br><span style='color:#ff4444; font-size:0.9rem;'>({obs})</span>"
        lista_html += "</li>"

    # ... (Restante do seu código HTML permanece o mesmo)

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <meta name="mobile-web-app-capable" content="yes">
        <meta name="theme-color" content="#1a1a1a">
        <style>
            html, body {{
                margin: 0; padding: 0; width: 100%; height: 100%;
                background: #1a1a1a; color: white; font-family: sans-serif;
                overflow: hidden; position: fixed; overscroll-behavior-y: none;
            }}
            .main-container {{
                text-align: center; padding: 40px 20px;
                height: 100vh; display: flex; flex-direction: column;
                align-items: center; justify-content: center; box-sizing: border-box;
            }}
            .senha-box {{
                margin: 20px auto; width: 240px; background: #2d2d2d;
                padding: 25px; border-radius: 20px; border: 3px solid #ffcc00;
                box-shadow: 0 0 30px rgba(255,204,0,0.15);
            }}
            .resumo-box {{
                max-width: 400px; width: 90%; background: #252525;
                padding: 20px; border-radius: 15px; text-align: left;
                border-left: 5px solid #ffcc00; margin-bottom: 30px;
            }}
            .btn-novo {{
                color: #1a1a1a; background: #ffcc00; text-decoration: none;
                font-weight: bold; padding: 20px 40px; border-radius: 40px;
                font-size: 1.2rem; transition: 0.3s;
            }}
        </style>
    </head>
    <body>
        <div class="main-container">
            <h1 style="color:#ffcc00; margin:0; font-size: 2rem;">✅ Pedido Confirmado!</h1>
            <p style="color:#aaa; font-size: 1.1rem;">Enviado para a cozinha.</p>
            
            <div class="senha-box">
                <span style="font-size:1.1rem; display:block; color:#888; letter-spacing:2px; margin-bottom:10px;">SUA SENHA</span>
                <span style="font-size:100px; font-weight:bold; color:#ffcc00; line-height:1;">{codigo}</span>
            </div>

            <div class="resumo-box">
                <h4 style="margin:0 0 10px 0; color:#888; font-size:0.9rem; text-transform:uppercase;">Resumo:</h4>
                <ul style="list-style:none; padding:0; margin:0; font-size:1.2rem;">
                    {lista_html}
                </ul>
            </div>

            <p style="color:#888; margin-bottom:30px;">Acompanhe sua senha no painel.</p>
            
            <a href="/pedido/" class="btn-novo">NOVO PEDIDO</a>
            
            <p style="margin-top:20px; color:#555; font-size:0.8rem;">
                Retornando em <span id="contagem">15</span>s...
            </p>
        </div>

        <script>
            // Bloqueia o "Puxar para recarregar" no tablet
            document.addEventListener('touchmove', function(e) {{ e.preventDefault(); }}, {{ passive: false }});

            // Contador regressivo visual
            let tempo = 10;
            setInterval(() => {{
                tempo--;
                if(document.getElementById('contagem'))
                    document.getElementById('contagem').innerText = tempo;
                if(tempo <= 0) window.location.href = "/pedido/";
            }}, 1000);

        </script>
    </body>
    </html>
    """