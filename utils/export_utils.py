import os
import pandas as pd
from database import get_connection

def salvar_backup_excel():
    try:
        conn = get_connection()
        # Buscamos os itens para o detalhamento
        query = """
            SELECT p.id, p.codigo, p.status, i.nome, i.preco, p.total 
            FROM pedidos p 
            JOIN itens_pedido i ON i.pedido_id = p.id
        """
        df = pd.read_sql_query(query, conn)
        
        # Buscamos a soma real do faturamento (evitando duplicatas do JOIN)
        # Somamos apenas uma vez o 'total' de cada ID de pedido
        query_soma = "SELECT SUM(total) as faturamento FROM pedidos"
        total_geral = pd.read_sql_query(query_soma, conn)['faturamento'].iloc[0]
        
        conn.close()

        if not os.path.exists("backups"):
            os.makedirs("backups")

        if not df.empty:
            linha_vazia = pd.DataFrame([{col: "" for col in df.columns}])
            linha_total = pd.DataFrame([{
                'id': '',
                'codigo': 'FATURAMENTO',
                'status': 'TOTAL:',
                'nome': '',
                'preco': '',
                'total': total_geral
            }])

            df = pd.concat([df, linha_vazia, linha_total], ignore_index=True)

        caminho = "backups/consolidado_vendas.xlsx"
        df.to_excel(caminho, index=False)
        
        print(f"✅ Backup Excel atualizado. Total: R$ {total_geral:.2f}")
        
    except Exception as e:
        print(f"❌ Erro ao salvar backup: {e}")