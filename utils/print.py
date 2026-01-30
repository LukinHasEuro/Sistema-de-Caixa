import os
import time
from fpdf import FPDF

# ==========================================
# CONFIGURAÇÃO DE IMPRESSÃO
# ==========================================
MODO_TESTE = True  # True: Salva PDF (Teste) | False: Envia para a Impressora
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
            win32print.WritePrinter(hPrinter, conteudo.encode('utf-8'))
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
        
        pdf = FPDF(format=(80, 150))
        pdf.add_page()
        pdf.set_font("Courier", size=10)
        
        for linha in conteudo.split('\n'):
            pdf.cell(0, 5, txt=linha, ln=True, align='L')
            
        nome_arquivo = f"impressoes_teste/pedido_{codigo}_{sufixo}.pdf"
        pdf.output(nome_arquivo)
    except Exception as e:
        print(f"ERRO AO GERAR PDF: {e}")

def imprimir_codigo(codigo):
    # Log de registro temporal
    hora_atual = time.strftime('%H:%M:%S')
    with open("log_impressoes.txt", "a") as f:
        f.write(f"[{hora_atual}] Pedido: {codigo} (Teste: {MODO_TESTE})\n")

    # --- MONTAGEM DAS VIAS ---
    via_cliente =  "==========================\n"
    via_cliente += "      VIA DO CLIENTE      \n"
    via_cliente += "==========================\n\n"
    via_cliente += f"    SENHA:    {codigo}    \n\n"
    via_cliente += "--------------------------\n"
    via_cliente += f" Hora: {hora_atual}\n"
    via_cliente += "--------------------------\n\n\n\n"

    via_cozinha =  "==========================\n"
    via_cozinha += "     VIA DA COZINHA       \n"
    via_cozinha += "==========================\n\n"
    via_cozinha += f"    PEDIDO:   {codigo}    \n\n"
    via_cozinha += "--------------------------\n"
    via_cozinha += "  Verifique o pagamento   \n"
    via_cozinha += "==========================\n\n\n\n"

    if MODO_TESTE:
        print(f"MODO_TESTE: Gerando PDFs para a senha {codigo}...")
        salvar_em_pdf(via_cliente, "CLIENTE", codigo)
        salvar_em_pdf(via_cozinha, "COZINHA", codigo)
    else:
        print(f"IMPRESSORA REAL: Enviando vias do pedido {codigo}...")
        enviar_para_spooler(via_cliente)
        time.sleep(0.5) # Pausa para evitar conflito no buffer
        enviar_para_spooler(via_cozinha)