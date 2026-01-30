import os
import pandas as pd
from database import get_connection

def salvar_backup_excel():
    try:
        conn = get_connection()
        query = """
            SELECT p.id, p.codigo, p.status, i.nome, i.preco, p.total 
            FROM pedidos p 
            JOIN itens_pedido i ON i.pedido_id = p.id
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        if not os.path.exists("backups"):
            os.makedirs("backups")

        # Salva sempre no mesmo arquivo para manter o "último estado"
        df.to_excel("backups/consolidado_vendas.xlsx", index=False)
        print("✅ Backup Excel atualizado com sucesso.")
    except Exception as e:
        print(f"❌ Erro ao salvar backup: {e}")