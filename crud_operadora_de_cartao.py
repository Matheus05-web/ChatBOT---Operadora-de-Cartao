import sqlite3

BANCO = 'operadora_cartao.db'


def conectar():
    return sqlite3.connect(BANCO)


#CADASTRA OS DADOS DOS CLIENTES
def criar_cliente():
    print("\n CADASTRAR NOVO CLIENTE ")
    nome              = input("Nome: ")
    cpf               = input("CPF: ")
    numero_cartao     = input("Número do cartão: ")
    limite_total      = float(input("Limite total (R$): "))
    vencimento_cartao = input("Vencimento do cartão (MM/AA): ")
    status_cartao     = input("Status (ativo/bloqueado) [padrão: ativo]: ").strip() or "ativo"

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO clientes
            (nome, cpf, numero_cartao, limite_total,
             limite_disponivel, fatura_atual, vencimento_cartao, status_cartao)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (nome, cpf, numero_cartao, limite_total,
          limite_total, 0.0, vencimento_cartao, status_cartao))

    conexao.commit()
    conexao.close()
    print(f"\n  Cliente '{nome}' cadastrado com sucesso!")


#INSERE OS DADOS DOS CLIENTES
def exibir_cliente(cliente):
    print(f"""
  ID               : {cliente[0]}
  Nome             : {cliente[1]}
  CPF              : {cliente[2]}
  Número do cartão : {cliente[3]}
  Limite total     : R$ {cliente[4]:.2f}
  Limite disponível: R$ {cliente[5]:.2f}
  Fatura atual     : R$ {cliente[6]:.2f}
  Vencimento       : {cliente[7]}
  Status           : {cliente[8]}""")

def buscar_todos_clientes():
    print("\n TODOS OS CLIENTES ")
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    conexao.close()

    if not clientes:
        print("  Nenhum cliente cadastrado.")
    else:
        for cliente in clientes:
            exibir_cliente(cliente)
            print("  " + "─" * 35)

def buscar_cliente_por_cpf():
    print("\n BUSCAR CLIENTE POR CPF ")
    cpf = input("CPF:  ")

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM clientes WHERE cpf = ?", (cpf,))
    cliente = cursor.fetchone()
    conexao.close()

    if cliente:
        exibir_cliente(cliente)
    else:
        print("Cliente não encontrado. ")

    return cliente

def buscar_cliente_por_id_interno(id_cliente):

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM clientes WHERE id = ?", (id_cliente,))
    cliente = cursor.fetchone()
    conexao.close()
    return cliente


#ATALIZA OS DADOS DOS CLIENTES
def atualizar_cliente():
    print("\n  ATUALIZAR CLIENTE ")
    id_cliente = int(input("Digite o ID do cliente a atualizar: "))

    cliente = buscar_cliente_por_id_interno(id_cliente)
    if not cliente:
        print(f"  Cliente com ID {id_cliente} não encontrado.")
        return

    print("  (Deixe em branco para manter o valor atual)\n")

    nome             = input(f"Nome [{cliente[1]}]: ").strip()             or cliente[1]
    numero_cartao    = input(f"Número do cartão [{cliente[3]}]: ").strip() or cliente[3]
    limite_total_str = input(f"Limite total [{cliente[4]:.2f}]: ").strip()
    limite_total     = float(limite_total_str) if limite_total_str else cliente[4]
    limite_disp_str  = input(f"Limite disponível [{cliente[5]:.2f}]: ").strip()
    limite_disp      = float(limite_disp_str) if limite_disp_str else cliente[5]
    fatura_str       = input(f"Fatura atual [{cliente[6]:.2f}]: ").strip()
    fatura_atual     = float(fatura_str) if fatura_str else cliente[6]
    vencimento       = input(f"Vencimento [{cliente[7]}]: ").strip()       or cliente[7]
    status           = input(f"Status [{cliente[8]}]: ").strip()           or cliente[8]

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        UPDATE clientes
        SET nome = ?, numero_cartao = ?, limite_total = ?,
            limite_disponivel = ?, fatura_atual = ?,
            vencimento_cartao = ?, status_cartao = ?
        WHERE id = ?
    """, (nome, numero_cartao, limite_total,
          limite_disp, fatura_atual,
          vencimento, status, id_cliente))

    conexao.commit()
    conexao.close()
    print(f"\n  Cliente ID {id_cliente} atualizado com sucesso!")


#DELETA OS DADOS DOS CLIENTES
def deletar_cliente():
    print("\n REMOVER CLIENTE ")
    id_cliente = int(input("  Digite o ID do cliente a remover: "))

    cliente = buscar_cliente_por_id_interno(id_cliente)
    if not cliente:
        print(f" Cliente com ID {id_cliente} não encontrado.")
        return

    confirmacao = input(f"Tem certeza que deseja remover '{cliente[1]}'? (s/n): ").strip().lower()
    if confirmacao == 's':
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))
        conexao.commit()
        conexao.close()
        print(f"\n  ✅ Cliente '{cliente[1]}' removido com sucesso!")
    else:
        print("  Operação cancelada.")


#MENU PRINCIPAL
def menu():
    opcoes = {
        "1": ("Cadastrar cliente",        criar_cliente),
        "2": ("Listar todos os clientes", buscar_todos_clientes),
        "3": ("Buscar cliente por CPF",   buscar_cliente_por_cpf),
        "4": ("Atualizar cliente",        atualizar_cliente),
        "5": ("Remover cliente",          deletar_cliente),
        "0": ("Sair",                     None),
    }

    while True:
        print("\n  OPERADORA DE CARTÃO   ")

        for chave, (descricao, _) in opcoes.items():
            print(f"║  [{chave}] {descricao:<33}║")

        escolha = input("  Escolha uma opção: ").strip()

        if escolha == "0":
            print("\n  Saindo... até logo!")
            break
        elif escolha in opcoes:
            _, funcao = opcoes[escolha]
            funcao()
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    menu()