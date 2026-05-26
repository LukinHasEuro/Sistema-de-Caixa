import os
import time
import textwrap
import unicodedata
from fpdf import FPDF

# ==========================================
# CONFIGURAÇÃO DE IMPRESSÃO (MPT-II 58mm)
# ==========================================
LARGURA_MAX_CARACTERES = 32
# ==========================================

def remover_acentos(texto):
    """Remove acentos e caracteres especiais para evitar erros na MPT-II"""
    return "".join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

def enviar_para_spooler(conteudo):
    """Envia o texto bruto para a impressora padrão do Windows"""
    try:
        import win32print
        nome_impressora = win32print.GetDefaultPrinter()
        hPrinter = win32print.OpenPrinter(nome_impressora)
        try:
            hJob = win32print.StartDocPrinter(hPrinter, 1, ("Ticket Pedido", None, "RAW"))
            win32print.StartPagePrinter(hPrinter)
            
            # Comando ESC/POS para inicializar a impressora antes do texto limpo
            comando_inicializacao = "\x1B\x40"
            conteudo_limpo = comando_inicializacao + remover_acentos(conteudo)
            
            win32print.WritePrinter(hPrinter, conteudo_limpo.encode('cp850', errors='replace'))
            win32print.EndPagePrinter(hPrinter)
            win32print.EndDocPrinter(hPrinter)
        finally:
            win32print.ClosePrinter(hPrinter)
        return True
    except Exception as e:
        print(f"ERRO FÍSICO NA IMPRESSORA: {e}")
        return False

def salvar_em_pdf(conteudo, sufixo, codigo):
    """Gera um backup em PDF mantendo a formatação original do cupom"""
    try:
        if not os.path.exists("impressoes_teste"):
            os.makedirs("impressoes_teste")

        pdf = FPDF(format=(80, 200))
        pdf.add_page()
        pdf.set_font("Courier", size=9)

        for linha in conteudo.split('\n'):
            pdf.cell(0, 5, txt=linha, ln=True, align='L')

        nome_arquivo = f"impressoes_teste/pedido_{codigo}_{sufixo}.pdf"
        pdf.output(nome_arquivo)
    except Exception as e:
        print(f"ERRO AO GERAR PDF: {e}")

def _extrair_campos_item(item):
    """
    Extrai (nome, quantidade, preco_uni, obs) de um item do pedido.

    Suporta sqlite3.Row e tuplas. A tabela itens_pedido tem as colunas:
        id, pedido_id, nome, quantidade, preco, observacao
    """
    # --- Tentativa 1: acesso por nome de coluna (sqlite3.Row) ---
    try:
        nome       = item['nome']
        quantidade = int(item['quantidade'])
        preco_uni  = float(item['preco'])          # coluna real na tabela
        obs        = item['observacao'] or ""
        return nome, quantidade, preco_uni, obs
    except (KeyError, TypeError, IndexError):
        pass

    # --- Tentativa 2: fallback posicional para tuplas ---
    # Ordem esperada pela query de impressão:
    #   0: nome  |  1: observacao  |  2: quantidade  |  3: preco
    try:
        nome       = item[0]
        obs        = item[1] if len(item) > 1 and item[1] is not None else ""
        quantidade = int(item[2]) if len(item) > 2 else 1
        preco_uni  = float(item[3]) if len(item) > 3 else 0.0
        return nome, quantidade, preco_uni, obs
    except Exception:
        pass

    # --- Fallback final: evita crash, mas loga aviso ---
    print("AVISO: não foi possível ler campos do item. Verifique a query de impressão.")
    return "Item Desconhecido", 1, 0.0, ""


def imprimir_codigo(codigo, itens_pedido, nome_cliente=""):
    hora_atual = time.strftime('%H:%M:%S')
    data_atual = time.strftime('%d/%m/%Y')
    
    total_geral = 0.0
    linhas_itens_cliente = ""
    linhas_itens_cozinha = ""

    for item in itens_pedido:
        nome, quantidade, preco_uni, obs = _extrair_campos_item(item)

        # Preço total do item (Quantidade x Preço Unitário)
        subtotal = quantidade * preco_uni
        total_geral += subtotal

        # --- Montagem da Linha para a Via do Cliente (Qtd, Nome e Preço Total) ---
        txt_qtd_nome  = f"{quantidade}x {nome}"
        txt_preco_total = f"R${subtotal:.2f}"
        
        # Alinha o preço total à direita baseado no limite de 32 caracteres
        espacos_necessarios = LARGURA_MAX_CARACTERES - len(txt_qtd_nome) - len(txt_preco_total)
        if espacos_necessarios < 1:
            corte = len(txt_qtd_nome) + espacos_necessarios - 2
            txt_qtd_nome = txt_qtd_nome[:corte] + ".."
            espacos_necessarios = 1
            
        linhas_itens_cliente += f"{txt_qtd_nome}{' ' * espacos_necessarios}{txt_preco_total}\n"

        # --- Montagem da Linha para a Cozinha ---
        linhas_itens_cozinha += f"{quantidade}x {nome}\n"

        # Adiciona observações (ex: >>> SEM: CEBOLA)
        if obs and obs.strip():
            obs_limpa = obs.upper().replace("SEM:", "").strip()
            texto_obs = f">>> SEM: {obs_limpa}"
            linhas_wrap = textwrap.wrap(texto_obs, width=LARGURA_MAX_CARACTERES - 2)
            for linha in linhas_wrap:
                linhas_itens_cliente += f"  {linha}\n"
                linhas_itens_cozinha += f"  {linha}\n"

    # --- MONTAGEM FINAL: VIA DO CLIENTE ---
    via_cliente  = "================================\n"
    via_cliente += "        VIA DO CLIENTE          \n"
    via_cliente += "================================\n\n"
    via_cliente += f"     SENHA:    {codigo}    \n"
    if nome_cliente:
        nome_fmt = nome_cliente.upper()[:22].center(24)
        via_cliente += f" Nome: {nome_fmt} \n"
    via_cliente += "\n"
    via_cliente += "--------------------------------\n"
    via_cliente += f"Data: {data_atual}   Hora: {hora_atual}\n"
    via_cliente += "--------------------------------\n"
    via_cliente += "ITENS DO PEDIDO:\n"
    via_cliente += linhas_itens_cliente
    via_cliente += "--------------------------------\n"
    
    # Linha do Total Geral do Pedido
    txt_total_label = "TOTAL DO PEDIDO:"
    txt_total_valor = f"R${total_geral:.2f}"
    espacos_total = LARGURA_MAX_CARACTERES - len(txt_total_label) - len(txt_total_valor)
    via_cliente += f"{txt_total_label}{' ' * espacos_total}{txt_total_valor}\n"
    via_cliente += "================================\n"

    # --- MONTAGEM FINAL: VIA DA COZINHA ---
    via_cozinha  = "================================\n"
    via_cozinha += "         VIA DA COZINHA         \n"
    via_cozinha += "================================\n\n"
    via_cozinha += f"     PEDIDO:   {codigo}    \n"
    if nome_cliente:
        via_cozinha += f"  Cliente: {nome_cliente.upper()}\n"
    via_cozinha += "\n"
    via_cozinha += "DETALHES DA PRODUÇÃO:\n"
    via_cozinha += "--------------------------------\n"
    via_cozinha += linhas_itens_cozinha
    via_cozinha += "--------------------------------\n"
    via_cozinha += f" Hora: {hora_atual}\n"
    via_cozinha += "================================\n"

    # 1. SALVA EM PDF
    salvar_em_pdf(via_cliente, "CLIENTE", codigo)
    salvar_em_pdf(via_cozinha, "COZINHA", codigo)
    
    # 2. ENVIA PARA A IMPRESSORA FÍSICA (Com margem para avanço de papel)
    avanco_papel = "\n\n\n\n\n"
    
    enviar_para_spooler(via_cliente + avanco_papel)
    time.sleep(1.2)
    enviar_para_spooler(via_cozinha + avanco_papel)
