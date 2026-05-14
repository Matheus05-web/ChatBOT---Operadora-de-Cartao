import sqlite3

conexao = sqlite3.connect('operadora_cartao.db')
cursor = conexao.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT NOT NULL,
        numero_cartao TEXT NOT NULL,
        limite_total REAL NOT NULL,
        limite_disponivel REAL NOT NULL,
        fatura_atual REAL NOT NULL,
        vencimento_cartao TEXT NOT NULL,
        status_cartao TEXT NOT NULL
    )
""")

conexao.commit()
conexao.close()