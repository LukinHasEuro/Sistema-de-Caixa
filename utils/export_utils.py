import os
import pandas as pd
from database import get_connection
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

def salvar_backup_excel():
    try:
        conn = get_connection()
        
        # Query
        query = """
            SELECT 
                p.criado_em as 'Data_Raw', 
                i.nome as 'Item',
                i.quantidade as 'Qtd',
                (i.preco * i.quantidade) as 'Valor (R$)',
                p.metodo_pagamento as 'Forma de Pagamento'
            FROM pedidos p 
            JOIN itens_pedido i ON i.pedido_id = p.id
            WHERE p.status != 'cancelado'
        """
        df_sql = pd.read_sql_query(query, conn)
        
        query_soma = "SELECT SUM(total) as faturamento FROM pedidos WHERE status != 'cancelado'"
        result_soma = pd.read_sql_query(query_soma, conn)
        total_geral = result_soma['faturamento'].iloc[0] if not result_soma['faturamento'].isnull().all() else 0
        conn.close()

        if not df_sql.empty:
            # --- CONSTRUÇÃO DO DATAFRAME ---
            df_final = pd.DataFrame()

            # 1. Data (Tratando a coluna criado_em)
            df_final['Data'] = pd.to_datetime(df_sql['Data_Raw']).dt.strftime('%d/%m/%Y')

            # 2. Tipo (Sempre 'Entrada')
            df_final['Tipo'] = 'Entrada'

            # 3. Descrição (Item + Quantidade)
            df_final['Descrição'] = "Venda de " + df_sql['Item'] + " (" + df_sql['Qtd'].astype(str) + " unidades)"

            # 4. Valor (R$)
            df_final['Valor (R$)'] = df_sql['Valor (R$)']

            # 5. Forma de Pagamento
            df_final['Forma de Pagamento'] = df_sql['Forma de Pagamento'].astype(str).str.upper()

            # 6. Comprovante (Lógica automática baseada na forma de pagamento)
            df_final['Comprovante'] = df_final['Forma de Pagamento'].apply(
                lambda x: "Comprovante PIX" if "PIX" in x else ("Relatório Maquininha" if "CARTAO" in x else "Recibo Interno")
            )

            # 7. Responsável (Sempre 'Equipe de Vendas')
            df_final['Responsável'] = 'Equipe de Vendas'

            # --- LINHA DE TOTALIZAÇÃO ---
            linha_vazia = pd.DataFrame([{col: "—" for col in df_final.columns}])
            linha_total = pd.DataFrame([{
                'Data': '—',
                'Tipo': '—',
                'Descrição': 'Total de Entradas',
                'Valor (R$)': total_geral,
                'Forma de Pagamento': '—',
                'Comprovante': '—',
                'Responsável': '—'
            }])
            
            df_export = pd.concat([df_final, linha_vazia, linha_total], ignore_index=True)

            # --- SALVAMENTO E FORMATAÇÃO ---
            if not os.path.exists("backups"):
                os.makedirs("backups")

            caminho = "backups/controle_entradas_financeiras.xlsx"
            df_export.to_excel(caminho, index=False, engine='openpyxl')

            wb = load_workbook(caminho)
            ws = wb.active

            # Ajuste de larguras (A: Data, B: Tipo, C: Descrição, D: Valor, E: Pagamento, F: Comprovante, G: Responsável)
            larguras = {'A': 12, 'B': 10, 'C': 45, 'D': 12, 'E': 25, 'F': 25, 'G': 20}

            for col, largura in larguras.items():
                ws.column_dimensions[col].width = largura
                for cell in ws[col]:
                    cell.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left')

            # Estilização do cabeçalho
            for cell in ws[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')

            # Destaque da linha de faturamento total
            ultima_linha = ws.max_row
            ws.cell(row=ultima_linha, column=3).font = Font(bold=True)
            ws.cell(row=ultima_linha, column=4).font = Font(bold=True, size=12)

            wb.save(caminho)
            print(f"✅ Planilha exportada com sucesso: {caminho}")

    except Exception as e:
        print(f"❌ Erro ao gerar planilha: {e}")