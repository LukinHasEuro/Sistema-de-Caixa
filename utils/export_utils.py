import os
import pandas as pd
from database import get_connection

def salvar_backup_excel():
    try:
        conn = get_connection()
        # 1. Adicionamos i.observacao na Query para registrar as exceções (lanches personalizados)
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
        
        # 2. Soma do faturamento real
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
        
        print(f"✅ Backup Excel atualizado com Observações. Total: R$ {total_geral:.2f}")
        
    except Exception as e:
        print(f"❌ Erro ao salvar backup: {e}")