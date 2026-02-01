import os
import pandas as pd
from database import get_connection
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

def salvar_backup_excel():
    try:
        conn = get_connection()
        query = """
            SELECT 
                p.id as 'ID Pedido', 
                p.codigo as 'Senha', 
                p.status as 'Status', 
                i.nome as 'Item', 
                i.observacao as 'Observações', 
                i.preco as 'Preço Unit.', 
                p.total as 'Total Pedido'
            FROM pedidos p 
            JOIN itens_pedido i ON i.pedido_id = p.id
        """
        df = pd.read_sql_query(query, conn)
        
        query_soma = "SELECT SUM(total) as faturamento FROM pedidos WHERE status != 'cancelado'"
        result_soma = pd.read_sql_query(query_soma, conn)
        total_geral = result_soma['faturamento'].iloc[0] if not result_soma['faturamento'].isnull().all() else 0
        conn.close()

        if not os.path.exists("backups"):
            os.makedirs("backups")

        if not df.empty:
            linha_vazia = pd.DataFrame([{col: "" for col in df.columns}])
            linha_total = pd.DataFrame([{
                'ID Pedido': '',
                'Senha': 'FATURAMENTO',
                'Status': 'TOTAL GERAL:',
                'Item': '',
                'Observações': '',
                'Preço Unit.': '',
                'Total Pedido': total_geral
            }])
            df = pd.concat([df, linha_vazia, linha_total], ignore_index=True)

        caminho = "backups/consolidado_vendas.xlsx"
        df.to_excel(caminho, index=False, engine='openpyxl')

        # --- AJUSTE DE FORMATAÇÃO ---
        wb = load_workbook(caminho)
        ws = wb.active

        # Configuração de larguras
        larguras = {
            'A': 10, 'B': 12, 'C': 15, 'D': 25, 
            'E': 45, # Coluna de Observações (onde o wrap_text brilha)
            'F': 12, 'G': 15
        }

        # Aplicando largura e quebra de linha em tudo
        for col_letter, largura in larguras.items():
            ws.column_dimensions[col_letter].width = largura
            for cell in ws[col_letter]:
                cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

        # Formatando o Cabeçalho (Linha 1)
        font_cabecalho = Font(bold=True, color="FFFFFF")
        fill_cabecalho = Alignment(horizontal='center', vertical='center') # Apenas alinhamento aqui
        
        # O openpyxl precisa de um PatternFill para cores, mas vamos focar no negrito
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        # Destacando a última linha (Total Geral)
        ultima_linha = ws.max_row
        ws.cell(row=ultima_linha, column=2).font = Font(bold=True)
        ws.cell(row=ultima_linha, column=3).font = Font(bold=True)
        ws.cell(row=ultima_linha, column=7).font = Font(bold=True, size=12)

        wb.save(caminho)
        print(f"✅ Backup Excel salvo e formatado corretamente. Total: R$ {total_geral:.2f}")
        
    except Exception as e:
        print(f"❌ Erro ao salvar backup: {e}")