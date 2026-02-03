import sqlite3

# Conexão com o banco de dados
conexao = sqlite3.connect("banco.db")
cursor = conexao.cursor()

# Criando tabelas
cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    cpf TEXT PRIMARY KEY,
    nome TEXT,
    data_nascimento TEXT,
    endereco TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS contas (
    numero_conta INTEGER PRIMARY KEY AUTOINCREMENT,
    agencia TEXT,
    cpf TEXT,
    saldo REAL DEFAULT 0,
    numero_saques INTEGER DEFAULT 0,
    FOREIGN KEY (cpf) REFERENCES usuarios(cpf)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movimentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_conta INTEGER,
    tipo TEXT,
    valor REAL,
    data TEXT,
    FOREIGN KEY (numero_conta) REFERENCES contas(numero_conta)
)
""")
conexao.commit()

# Funções
def cadastrar_usuario():
    cpf = input("Informe o CPF (somente números): ")
    cursor.execute("SELECT * FROM usuarios WHERE cpf = ?", (cpf,))
    if cursor.fetchone():
        print("Já existe usuário com esse CPF!")
        return

    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    endereco = input("Informe o endereço (logradouro, nº - bairro - cidade): ")

    cursor.execute("INSERT INTO usuarios (cpf, nome, data_nascimento, endereco) VALUES (?, ?, ?, ?)",
                   (cpf, nome, data_nascimento, endereco))
    conexao.commit()
    print("Usuário cadastrado com sucesso!")

def criar_conta_corrente(agencia="0001"):
    cpf = input("Informe o CPF do usuário: ")
    cursor.execute("SELECT * FROM usuarios WHERE cpf = ?", (cpf,))
    usuario = cursor.fetchone()
    if not usuario:
        print("Usuário não encontrado. Crie o usuário primeiro.")
        return None

    cursor.execute("INSERT INTO contas (agencia, cpf, saldo, numero_saques) VALUES (?, ?, 0, 0)", (agencia, cpf))
    conexao.commit()
    numero_conta = cursor.lastrowid
    print(f"Conta criada com sucesso! Número da conta: {numero_conta}")
    return numero_conta

def selecionar_conta():
    cursor.execute("SELECT numero_conta, agencia, cpf, saldo FROM contas")
    contas = cursor.fetchall()
    if not contas:
        print("Nenhuma conta criada.")
        return None
    print("Contas disponíveis:")
    for conta in contas:
        print(f"Agência: {conta[1]} | Conta: {conta[0]} | CPF: {conta[2]} | Saldo: R$ {conta[3]:.2f}")
    numero = int(input("Digite o número da conta que deseja ativar: "))
    cursor.execute("SELECT * FROM contas WHERE numero_conta = ?", (numero,))
    if cursor.fetchone():
        print("Conta ativada com sucesso!")
        return numero
    print("Conta não encontrada.")
    return None

def depositar(numero_conta, valor):
    if valor > 0:
        cursor.execute("UPDATE contas SET saldo = saldo + ? WHERE numero_conta = ?", (valor, numero_conta))
        cursor.execute("INSERT INTO movimentacoes (numero_conta, tipo, valor, data) VALUES (?, 'Depósito', ?, datetime('now'))",
                       (numero_conta, valor))
        conexao.commit()
        print("Depósito realizado com sucesso!")
    else:
        print("Operação falhou! O valor informado é inválido.")

def sacar(numero_conta, valor, limite=500, LIMITE_SAQUES=3):
    cursor.execute("SELECT saldo, numero_saques FROM contas WHERE numero_conta = ?", (numero_conta,))
    conta = cursor.fetchone()
    saldo, numero_saques = conta

    excedeu_saldo = valor > saldo
    excedeu_limite = valor > limite
    excedeu_saques = numero_saques >= LIMITE_SAQUES

    if excedeu_saldo:
        print("Operação falhou! Você não tem saldo suficiente.")
    elif excedeu_limite:
        print("Operação falhou! O valor do saque excede o limite.")
    elif excedeu_saques:
        print("Operação falhou! Número máximo de saques excedido.")
    elif valor > 0:
        cursor.execute("UPDATE contas SET saldo = saldo - ?, numero_saques = numero_saques + 1 WHERE numero_conta = ?",
                       (valor, numero_conta))
        cursor.execute("INSERT INTO movimentacoes (numero_conta, tipo, valor, data) VALUES (?, 'Saque', ?, datetime('now'))",
                       (numero_conta, valor))
        conexao.commit()
        print("Saque realizado com sucesso!")
    else:
        print("Operação falhou! O valor informado é inválido.")

def mostrar_extrato(numero_conta):
    cursor.execute("SELECT tipo, valor, data FROM movimentacoes WHERE numero_conta = ?", (numero_conta,))
    movimentacoes = cursor.fetchall()
    print("========== EXTRATO =========")
    if not movimentacoes:
        print("Não foram realizadas movimentações.")
    else:
        for mov in movimentacoes:
            print(f"{mov[2]} - {mov[0]}: R$ {mov[1]:.2f}")
    cursor.execute("SELECT saldo FROM contas WHERE numero_conta = ?", (numero_conta,))
    saldo = cursor.fetchone()[0]
    print(f"\nSaldo: R$ {saldo:.2f}")
    print("============================")

# Menu principal
menu = """
[d] Depositar
[s] Sacar
[e] Extrato
[c] Criar Usuário 
[v] Criar Conta
[a] Ativar Conta
[q] Sair

=> """

conta_ativa = None

while True:
    opcao = input(menu)

    if opcao == "d":
        if conta_ativa:
            valor = float(input("Informe o valor do depósito: "))
            depositar(conta_ativa, valor)
        else:
            print("Nenhuma conta ativa. Crie ou ative uma conta primeiro.")

    elif opcao == "s":
        if conta_ativa:
            valor = float(input("Informe o valor do saque: "))
            sacar(conta_ativa, valor)
        else:
            print("Nenhuma conta ativa. Crie ou ative uma conta primeiro.")

    elif opcao == "e":
        if conta_ativa:
            mostrar_extrato(conta_ativa)
        else:
            print("Nenhuma conta ativa. Crie ou ative uma conta primeiro.")

    elif opcao == "c":
        cadastrar_usuario()

    elif opcao == "v":
        conta_ativa = criar_conta_corrente()

    elif opcao == "a":
        conta_ativa = selecionar_conta()

    elif opcao == "q":
        break

    else:
        print("Operação inválida, por favor selecione a operação desejada.")
