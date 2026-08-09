from flask import Blueprint, render_template, redirect
from database import get_connection
from utils.codigo import gerar_codigo
# from utils.qr import gerar_qr
from utils.print import imprimir_codigo
from utils.export_utils import salvar_backup_excel
import time

pagamento_bp = Blueprint("pagamento", __name__, url_prefix="/pagamento")

@pagamento_bp.route("/pix/<int:pedido_id>")
def pix(pedido_id):
    conn = get_connection()
    pedido = conn.execute("SELECT total FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    conn.close()

    valor_total = pedido[0] if pedido else 0
#    qr = gerar_qr(f"PIX_FAKE_PEDIDO_{pedido_id}", pedido_id)

    return render_template("pagamento/pix.html",
                           pedido_id=pedido_id,
#                           qr=qr,
                           valor=valor_total)

@pagamento_bp.route("/dinheiro/<int:pedido_id>")
def dinheiro(pedido_id):
    conn = get_connection()
    pedido = conn.execute("SELECT total FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    conn.close()
    valor = pedido[0] if pedido else 0
    return render_template("pagamento/dinheiro.html", pedido_id=pedido_id, valor=valor)

@pagamento_bp.route("/cartao/<int:pedido_id>")
def cartao(pedido_id):
    conn = get_connection()
    pedido = conn.execute("SELECT total FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    conn.close()
    valor = pedido[0] if pedido else 0
    return render_template("pagamento/cartao.html", pedido_id=pedido_id, valor=valor)

@pagamento_bp.route("/confirmar/<int:pedido_id>")
def confirmar(pedido_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT codigo, status, nome_cliente FROM pedidos WHERE id = ?", (pedido_id,))
    pedido = cur.fetchone()

    if not pedido:
        conn.close()
        return "Pedido não encontrado", 404

    codigo_row    = pedido['codigo']
    nome_cliente  = pedido['nome_cliente'] or ''

    cur.execute("SELECT nome, observacao, quantidade, preco FROM itens_pedido WHERE pedido_id = ?", (pedido_id,))
    itens_para_cozinha = cur.fetchall()

    if not codigo_row or codigo_row == '---':
        codigo = gerar_codigo()
        cur.execute(
            "UPDATE pedidos SET status = 'em_preparo', codigo = ? WHERE id = ?",
            (codigo, pedido_id)
        )
        conn.commit()

        try:
            imprimir_codigo(codigo, itens_para_cozinha, nome_cliente)
        except Exception as e:
            print(f"Erro ao imprimir: {e}")

        salvar_backup_excel()
    else:
        codigo = codigo_row

    conn.close()

    # Monta lista visual para o cliente
    lista_html = ""
    for item in itens_para_cozinha:
        nome = item['nome']
        obs  = item['observacao']
        qtd  = item['quantidade']

        lista_html += f"<li style='margin-bottom:10px;'>{qtd}x <strong>{nome}</strong>"
        if obs and obs.strip():
            lista_html += f" <br><span style='color:#ff4444; font-size:0.9rem;'>({obs})</span>"
        lista_html += "</li>"

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <meta name="mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="theme-color" content="#140001">
        <title>Big Big Lanches — Pedido Confirmado</title>
        <style>
            @font-face {{
                font-family: 'Bangers';
                src: url('/static/fonts/Bangers-Regular.ttf') format('truetype');
                font-weight: 400;
                font-display: swap;
            }}
            @font-face {{
                font-family: 'Nunito';
                src: url('/static/fonts/Nunito-Bold.ttf') format('truetype');
                font-weight: 700;
                font-display: swap;
            }}
            @font-face {{
                font-family: 'Nunito';
                src: url('/static/fonts/Nunito-ExtraBold.ttf') format('truetype');
                font-weight: 800;
                font-display: swap;
            }}
            @font-face {{
                font-family: 'Nunito';
                src: url('/static/fonts/Nunito-Black.ttf') format('truetype');
                font-weight: 900;
                font-display: swap;
            }}

            :root {{
                --red: #c8000a;
                --red-dark: #8c0007;
                --yellow: #FFD000;
                --yellow-dark: #e6a800;
                --dark: #140001;
                --card-bg: #1e0203;
                --green: #00e676;
                --green-dark: #00b85a;
            }}

            *, *::before, *::after {{ margin: 0; padding: 0; box-sizing: border-box; }}

            html, body {{
                width: 100%;
                min-height: 100vh;
                background: var(--dark); color: white;
                font-family: 'Nunito', 'Arial Black', sans-serif;
                overscroll-behavior-y: none;
                background-image:
                    radial-gradient(ellipse at top left, rgba(200,0,10,0.15) 0%, transparent 55%),
                    radial-gradient(ellipse at bottom right, rgba(255,208,0,0.06) 0%, transparent 55%);
            }}

            /* ── Faixa topo ── */
            .top-stripe {{
                position: fixed;
                top: 0; left: 0; right: 0;
                height: 5px;
                background: linear-gradient(90deg, var(--red-dark), var(--yellow), var(--red), var(--yellow), var(--red-dark));
                background-size: 300% 100%;
                animation: stripeMove 4s linear infinite;
                z-index: 10;
            }}
            @keyframes stripeMove {{
                0% {{ background-position: 0% 0%; }}
                100% {{ background-position: 300% 0%; }}
            }}

            /* ── Layout ── */
            .main-container {{
                text-align: center;
                padding: 32px 20px 40px;
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                gap: 0;
            }}

            /* ── Brand ── */
            .brand {{
                font-family: 'Bangers', 'Impact', sans-serif;
                font-size: 1.3rem;
                letter-spacing: 3px;
                color: var(--yellow);
                text-shadow: 2px 2px 0 var(--red-dark);
                opacity: 0.7;
                margin-bottom: 16px;
            }}

            /* ── Título ── */
            .titulo-confirmado {{
                font-family: 'Bangers', 'Impact', sans-serif;
                font-size: clamp(2rem, 7vw, 3rem);
                letter-spacing: 3px;
                color: var(--green);
                text-shadow: 2px 2px 0 var(--green-dark);
                line-height: 1;
                margin-bottom: 6px;
                animation: popIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) both;
            }}
            @keyframes popIn {{
                from {{ transform: scale(0.6); opacity: 0; }}
                to {{ transform: scale(1); opacity: 1; }}
            }}

            .subtitulo {{
                color: rgba(255,255,255,0.4);
                font-size: 0.85rem;
                font-weight: 700;
                letter-spacing: 3px;
                text-transform: uppercase;
                margin-bottom: 20px;
            }}

            /* ── Senha Box ── */
            .senha-box {{
                margin: 0 auto 18px;
                width: clamp(200px, 60vw, 260px);
                background: var(--card-bg);
                padding: 20px 24px;
                border-radius: 22px;
                border: 2px solid var(--yellow);
                box-shadow:
                    0 0 40px rgba(255,208,0,0.15),
                    0 10px 30px rgba(0,0,0,0.5),
                    inset 0 1px 0 rgba(255,208,0,0.08);
                animation: popIn 0.6s 0.1s cubic-bezier(0.34, 1.56, 0.64, 1) both;
            }}

            .senha-label {{
                font-size: 0.65rem;
                font-weight: 900;
                letter-spacing: 5px;
                text-transform: uppercase;
                color: rgba(255,255,255,0.3);
                display: block;
                margin-bottom: 6px;
            }}

            .senha-numero {{
                font-family: 'Bangers', 'Impact', sans-serif;
                font-size: clamp(72px, 18vw, 100px);
                color: var(--yellow);
                text-shadow: 4px 4px 0 var(--red-dark), 0 0 40px rgba(255,208,0,0.3);
                line-height: 1;
                display: block;
                letter-spacing: 4px;
            }}

            /* ── Resumo ── */
            .resumo-box {{
                max-width: 400px;
                width: 92%;
                background: var(--card-bg);
                padding: 16px 18px;
                border-radius: 16px;
                text-align: left;
                border: 1px solid rgba(200,0,10,0.25);
                border-left: 4px solid var(--red);
                margin-bottom: 18px;
                animation: popIn 0.6s 0.2s cubic-bezier(0.34, 1.56, 0.64, 1) both;
            }}

            .resumo-titulo {{
                font-size: 0.65rem;
                font-weight: 900;
                letter-spacing: 4px;
                text-transform: uppercase;
                color: rgba(255,255,255,0.3);
                margin-bottom: 10px;
                display: block;
            }}

            .resumo-box ul {{
                list-style: none;
                padding: 0;
                margin: 0;
                font-size: 1rem;
                font-weight: 700;
                display: flex;
                flex-direction: column;
                gap: 4px;
            }}

            .resumo-box ul li {{
                color: rgba(255,255,255,0.85);
                display: flex;
                align-items: baseline;
                gap: 8px;
            }}

            .resumo-box ul li::before {{
                content: '•';
                color: var(--yellow);
                font-size: 1.2rem;
                line-height: 1;
            }}

            /* ── Acompanhe ── */
            .acompanhe {{
                color: rgba(255,255,255,0.3);
                font-size: 0.78rem;
                font-weight: 700;
                letter-spacing: 2px;
                text-transform: uppercase;
                margin-bottom: 18px;
            }}

            /* ── Botão Novo Pedido ── */
            .btn-novo {{
                font-family: 'Bangers', 'Impact', sans-serif;
                color: var(--dark);
                background: linear-gradient(135deg, var(--yellow), var(--yellow-dark));
                text-decoration: none;
                font-size: 1.3rem;
                letter-spacing: 4px;
                padding: 16px 44px;
                border-radius: 50px;
                box-shadow: 0 6px 0 var(--yellow-dark), 0 10px 25px rgba(255,208,0,0.25);
                transition: all 0.15s ease;
                display: inline-block;
                animation: popIn 0.6s 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) both;
            }}
            .btn-novo:active {{
                transform: translateY(5px);
                box-shadow: 0 1px 0 var(--yellow-dark), 0 4px 12px rgba(255,208,0,0.2);
            }}

            /* ── Timer ── */
            .timer-wrap {{
                margin-top: 16px;
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 6px;
            }}

            .timer-texto {{
                color: rgba(255,255,255,0.25);
                font-size: 0.75rem;
                font-weight: 700;
                letter-spacing: 2px;
            }}

            .timer-texto span {{
                color: var(--yellow);
                font-weight: 900;
            }}

            .timer-bar {{
                width: 140px;
                height: 3px;
                background: rgba(255,255,255,0.07);
                border-radius: 2px;
                overflow: hidden;
            }}

            .timer-fill {{
                height: 100%;
                width: 100%;
                background: linear-gradient(90deg, var(--red), var(--yellow));
                border-radius: 2px;
                transform-origin: left;
                animation: timerShrink 10s linear forwards;
            }}

            @keyframes timerShrink {{
                from {{ transform: scaleX(1); }}
                to {{ transform: scaleX(0); }}
            }}
        </style>
    </head>
    <body>
        <div class="top-stripe"></div>

        <div class="main-container">

            <div class="brand">Big Big Lanches</div>

            <div class="titulo-confirmado">✅ Pedido Confirmado!</div>
            <div class="subtitulo">Enviado para a cozinha</div>

            <div class="senha-box">
                <span class="senha-label">Sua Senha</span>
                <span class="senha-numero">{codigo}</span>
            </div>

            <div class="resumo-box">
                <span class="resumo-titulo">Resumo do Pedido</span>
                <ul>{lista_html}</ul>
            </div>

            <p class="acompanhe">📺 Acompanhe sua senha no painel</p>

            <a href="/pedido/" class="btn-novo">NOVO PEDIDO</a>

            <div class="timer-wrap">
                <div class="timer-texto">Retornando em <span id="contagem">10</span>s...</div>
                <div class="timer-bar"><div class="timer-fill"></div></div>
            </div>

        </div>

        <script>
            document.addEventListener('touchmove', function(e) {{ e.preventDefault(); }}, {{ passive: false }});
            document.addEventListener('contextmenu', e => e.preventDefault());

            // Libera a chave de idempotência agora que este pedido já foi
            // criado e confirmado — o próximo pedido nesse tablet precisa
            // gerar uma chave nova, senão seria tratado como reenvio deste.
            localStorage.removeItem('bigbig_idempotency_key');

            let tempo = 10;
            const el = document.getElementById('contagem');
            const interval = setInterval(() => {{
                tempo--;
                if (el) el.innerText = tempo;
                if (tempo <= 0) {{
                    clearInterval(interval);
                    window.location.href = "/pedido/";
                }}
            }}, 1000);
        </script>
    </body>
    </html>
    """