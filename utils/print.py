import os
import time
import textwrap
from fpdf import FPDF

# ==========================================
# CONFIGURAÇÃO DE IMPRESSÃO
# ==========================================
MODO_TESTE = True  # True: Salva PDF (Teste) | False: Envia para a Impressora
LARGURA_MAX_CARACTERES = 32 #
# ==========================================

def enviar_para_spooler(conteudo):
    """Envia o texto bruto para a impressora padrão do Windows"""
    try:
        import win32print
        nome_impressora = win32print.GetDefaultPrinter()
        hPrinter = win32print.OpenPrinter(nome_impressora)
        try:
            hJob = win32print.StartDocPrinter(hPrinter, 1, ("Ticket Pedido", None, "RAW"))
            win32print.StartPagePrinter(hPrinter)
            
            win32print.WritePrinter(hPrinter, conteudo.encode('cp850', errors='replace'))
            win32print.EndPagePrinter(hPrinter)
            win32print.EndDocPrinter(hPrinter)
        finally:
            win32print.ClosePrinter(hPrinter)
        return True
    except Exception as e:
        print(f"ERRO FÍSICO NA IMPRESSORA: {e}")
        return False

def salvar_em_pdf(conteudo, sufixo, codigo):
    """Simula a impressão gerando um PDF"""
    try:
        if not os.path.exists("impressoes_teste"):
            os.makedirs("impressoes_teste")
        
        # Aumentamos um pouco a altura para suportar textos longos
        pdf = FPDF(format=(80, 200)) 
        pdf.add_page()
        pdf.set_font("Courier", size=9) # Fonte levemente menor para garantir encaixe
        
        for linha in conteudo.split('\n'):
            pdf.cell(0, 5, txt=linha, ln=True, align='L')
            
        nome_arquivo = f"impressoes_teste/pedido_{codigo}_{sufixo}.pdf"
        pdf.output(nome_arquivo)
    except Exception as e:
        print(f"ERRO AO GERAR PDF: {e}")

def imprimir_codigo(codigo, itens_pedido):
    hora_atual = time.strftime('%H:%M:%S')
    
    # --- VIA DO CLIENTE (Mantida igual) ---
    via_cliente =  "==========================\n"
    via_cliente += "      VIA DO CLIENTE      \n"
    via_cliente += "==========================\n\n"
    via_cliente += f"    SENHA:    {codigo}    \n\n"
    via_cliente += "--------------------------\n"
    via_cliente += f" Hora: {hora_atual}\n"
    via_cliente += "--------------------------\n\n\n\n"

    # --- VIA DA COZINHA ---
    via_cozinha =  "==========================\n"
    via_cozinha += "     VIA DA COZINHA       \n"
    via_cozinha += "==========================\n\n"
    via_cozinha += f"    PEDIDO:   {codigo}    \n\n"
    via_cozinha += "DETALHES DO PEDIDO:\n"
    via_cozinha += "--------------------------\n"
    
    for item in itens_pedido:
        # Tratamento robusto para sqlite3.Row, dict ou tuple
        try:
            # Tenta acessar como dicionário/Row
            nome = item['nome']
            obs = item['observacao']
            # Se a coluna 'quantidade' não existir no Row, o KeyError cai no except
            quantidade = item['quantidade']
        except (KeyError, TypeError, IndexError):
            # Fallback para tupla ou se a coluna quantidade faltar
            try:
                nome = item[0]
                obs = item[1]
                quantidade = item[2] if len(item) > 2 else 1
            except Exception:
                nome = "Item Desconhecido"
                obs = ""
                quantidade = 1
            
        via_cozinha += f"{quantidade}x {nome}\n"
        
        if obs and obs.strip():
            # Limpeza da observação para o ticket
            obs_limpa = obs.upper().replace("SEM:", "").strip()
            texto_obs = f">>> SEM: {obs_limpa}"
            # Quebra de linha automática para não cortar no papel da impressora
            linhas_wrap = textwrap.wrap(texto_obs, width=LARGURA_MAX_CARACTERES - 2)
            for linha in linhas_wrap:
                via_cozinha += f"  {linha}\n"
    
    via_cozinha += "--------------------------\n"
    via_cozinha += f" Hora: {hora_atual}\n"
    via_cozinha += "==========================\n\n\n\n"

    if MODO_TESTE:
        salvar_em_pdf(via_cliente, "CLIENTE", codigo)
        salvar_em_pdf(via_cozinha, "COZINHA", codigo)
    else:
        enviar_para_spooler(via_cliente)
        time.sleep(0.5) 
        enviar_para_spooler(via_cozinha)