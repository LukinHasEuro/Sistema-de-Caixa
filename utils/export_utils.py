import os
import pandas as pd
from database import get_connection
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

def salvar_backup_excel():
    try:
        conn = get_connection()
        # Query atualizada com i.quantidade e cálculo de subtotal
        query = """
            SELECT 
                p.id as 'ID Pedido', 
                p.codigo as 'Senha', 
                p.status as 'Status', 
                p.metodo_pagamento as 'Pagamento',
                i.quantidade as 'Quantidade',
                i.nome as 'Item', 
                i.observacao as 'Observações', 
                i.preco as 'Preço Unit.',
                (i.preco * i.quantidade) as 'Subtotal',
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
            df['Pagamento'] = df['Pagamento'].astype(str).str.capitalize()
            
            linha_vazia = pd.DataFrame([{col: "" for col in df.columns}])
            linha_total = pd.DataFrame([{
                'ID Pedido': '',
                'Senha': 'FATURAMENTO',
                'Status': 'TOTAL GERAL:',
                'Pagamento': '',
                'Quantidade': '',
                'Item': '',
                'Observações': '',
                'Preço Unit.': '',
                'Subtotal': '',
                'Total Pedido': total_geral
            }])
            df = pd.concat([df, linha_vazia, linha_total], ignore_index=True)

        caminho = "backups/consolidado_vendas.xlsx"
        df.to_excel(caminho, index=False, engine='openpyxl')

        wb = load_workbook(caminho)
        ws = wb.active

        # Ajuste de larguras para as novas colunas
        # A: ID, B: Senha, C: Status, D: Pagamento, E: Quantidade, F: Item, G: Obs, H: Unit, I: Sub, J: Total
        larguras = {
            'A': 10, 'B': 16, 'C': 12, 'D': 12, 'E': 25,
            'F': 25, 'G': 40, 'H': 12, 'I': 12, 'J': 15
        }

        for col_letter, largura in larguras.items():
            ws.column_dimensions[col_letter].width = largura
            for cell in ws[col_letter]:
                cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')

        ultima_linha = ws.max_row
        if ultima_linha > 1:
            ws.cell(row=ultima_linha, column=2).font = Font(bold=True)
            ws.cell(row=ultima_linha, column=3).font = Font(bold=True)
            ws.cell(row=ultima_linha, column=10).font = Font(bold=True, size=12) # Coluna J (Total)

        wb.save(caminho)
        print(f"✅ Backup Excel atualizado. Total: R$ {total_geral:.2f}")
        
    except Exception as e:
        print(f"❌ Erro ao salvar backup: {e}")