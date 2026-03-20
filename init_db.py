import sqlite3
import os

def init_db():
    # Caminho do banco de dados
    db_path = 'database.db'
    
    # Opcional: Remove o banco antigo para garantir uma instalação limpa
    if os.path.exists(db_path):
        os.remove(db_path)
        print("🗑️ Banco de dados antigo removido.")

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    
    # Executa o script de criação de tabelas
    try:
        with open('schema.sql') as f:
            connection.executescript(f.read())
        print("📜 Tabelas criadas a partir do schema.sql.")
    except sqlite3.OperationalError as e:
        print(f"⚠️ Aviso no schema.sql: {e}")

    cur = connection.cursor()

    # 1. CRIANDO O USUÁRIO ADMINISTRADOR (Wellington ADM)
    # CPF: 000 | Senha: admin
    cur.execute('''
        INSERT INTO usuarios (nome, cpf, email, senha, is_admin) 
        VALUES (?, ?, ?, ?, ?)
    ''', ('Wellington Admin', '000', 'admin@sua.com', 'admin', 1))

    # 2. CRIANDO UM USUÁRIO PACIENTE COMUM PARA TESTES
    # CPF: 123 | Senha: 123
    cur.execute('''
        INSERT INTO usuarios (nome, cpf, email, senha, is_admin) 
        VALUES (?, ?, ?, ?, ?)
    ''', ('Paciente Teste', '123', 'paciente@teste.com', '123', 0))

    # 3. CRIANDO O ÍNDICE ÚNICO (Proteção contra duplicidade de horário)
    try:
        cur.execute("CREATE UNIQUE INDEX idx_horario_unico ON horarios (medico_id, data, hora)")
        print("🎯 Índice de unicidade criado com sucesso.")
    except sqlite3.OperationalError:
        print("ℹ️ O índice já existe, pulando criação.")

    # 4. INSERINDO MÉDICOS INICIAIS
    medicos = [
        ('Dr. Wellington Pontes', 'Clinico'),
        ('Dra. Ana Silva', 'Pediatria'),
        ('Dr. Roberto Santos', 'Gereatria'),
        ('Dra. Julia Costa', 'Dentista')
    ]
    cur.executemany("INSERT INTO medicos (nome, especialidade) VALUES (?, ?)", medicos)

    connection.commit()
    connection.close()
    print("\n✅ BANCO REINICIADO COM SUCESSO!")
    print("👤 Admin: CPF 000 / Senha: admin")
    print("👥 Paciente: CPF 123 / Senha: 123")

if __name__ == '__main__':
    init_db()