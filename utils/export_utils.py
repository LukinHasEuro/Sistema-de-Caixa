import os
import pandas as pd
from database import get_connection
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

def salvar_backup_excel():
    try:
        conn = get_connection()
        
        # Query selecionando a senha (codigo) e os dados financeiros
        query = """
            SELECT 
                p.codigo as 'Senha',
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

            # 1. Senha (Coluna adicionada à esquerda)
            df_final['Senha'] = df_sql['Senha']

            # 2. Data
            df_final['Data'] = pd.to_datetime(df_sql['Data_Raw']).dt.strftime('%d/%m/%Y')

            # 3. Tipo
            df_final['Tipo'] = 'Entrada'

            # 4. Descrição
            df_final['Descrição'] = "Venda de " + df_sql['Item'] + " (" + df_sql['Qtd'].astype(str) + " unidades)"

            # 5. Valor (R$)
            df_final['Valor (R$)'] = df_sql['Valor (R$)']

            # 6. Forma de Pagamento (Ajustado para Capitalizar apenas a primeira letra)
            df_final['Forma de Pagamento'] = df_sql['Forma de Pagamento'].astype(str).str.title()

            # 7. Comprovante (Ajustado para reconhecer o texto novo)
            df_final['Comprovante'] = df_final['Forma de Pagamento'].apply(
            lambda x: "Comprovante PIX" if "Pix" in x else ("Relatório" if "Cartao" in x or "Maquininha" in x else "Recibo interno")
            )

            # 8. Responsável
            df_final['Responsável'] = 'Equipe de Vendas'

            # --- LINHA DE TOTALIZAÇÃO ---
            linha_vazia = pd.DataFrame([{col: "—" for col in df_final.columns}])
            linha_total = pd.DataFrame([{
                'Senha': '—',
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

            # Ajuste de larguras: A: Senha, B: Data, C: Tipo, D: Descrição, E: Valor, F: Pagamento, G: Comprovante, H: Responsável
            larguras = {
                'A': 10, 'B': 12, 'C': 10, 'D': 45, 
                'E': 12, 'F': 25, 'G': 25, 'H': 20
            }

            for col, largura in larguras.items():
                ws.column_dimensions[col].width = largura
                for cell in ws[col]:
                    cell.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left')

            # Estilização do cabeçalho (Linha 1)
            for cell in ws[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center', vertical='center')

            # Destaque da linha de faturamento total (Coluna D para a descrição e E para o valor)
            ultima_linha = ws.max_row
            ws.cell(row=ultima_linha, column=4).font = Font(bold=True) # Descrição "Total de Entradas"
            ws.cell(row=ultima_linha, column=5).font = Font(bold=True, size=12) # Valor da soma

            wb.save(caminho)
            print(f"✅ Planilha atualizada: {caminho}")

    except Exception as e:
        print(f"❌ Erro ao gerar planilha: {e}")