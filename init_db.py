import sqlite3
from datetime import datetime, timedelta

def init_db():
    connection = sqlite3.connect('database.db')

    with open('schema.sql') as f:
        connection.executescript(f.read())

    cur = connection.cursor()

    # 1. Inserindo Médicos (Atenção ao nome da especialidade: Sem acento para o JS bater)
    medicos_data = [
        ('Dr. Wellington Pontes', 'Clinico'),
        ('Dra. Ana Silva', 'Pediatria'),
        ('Dr. Roberto Santos', 'Dentista'),
        ('Dra. Julia Costa', 'Gereatria'),
        ('Dr. Marcos Oliveira', 'Clinico')
    ]
    cur.executemany("INSERT INTO medicos (nome, especialidade) VALUES (?, ?)", medicos_data)

    # 2. Inserindo Usuário de Teste (Agora com CPF para o seu novo Login)
    # CPF: 12345678901 | Senha: 123
    cur.execute('''
        INSERT INTO usuarios (nome, cpf, email, senha) 
        VALUES (?, ?, ?, ?)
    ''', ('Wellington Francisco', '12345678901', 'wellington@teste.com', '123'))

    # 3. Inserindo Endereço para o Usuário 1 (Para a página Minhas Informações)
    cur.execute('''
        INSERT INTO enderecos (usuario_id, rua, numero, cidade, estado, cep)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (1, 'Av. Ana Costa', '100', 'Santos', 'SP', '11060-001'))

    # 4. Gerando Horários de teste para HOJE e AMANHÃ
    hoje = datetime.now().strftime('%Y-%m-%d')
    amanha = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')

    # Horários para o Dr. Wellington (ID 1)
    horarios_data = [
        (1, hoje, '08:00', 1),
        (1, hoje, '09:00', 1),
        (1, hoje, '10:00', 1),
        (1, amanha, '14:00', 1),
        (1, amanha, '15:00', 1),
        # Horários para a Dra. Ana (ID 2)
        (2, hoje, '11:00', 1),
        (2, hoje, '13:00', 1)
    ]
    cur.executemany("INSERT INTO horarios (medico_id, data, hora, disponivel) VALUES (?, ?, ?, ?)", horarios_data)

    # 5. Criando um agendamento já realizado (Para testar a página Meus Agendamentos)
    # O usuário 1 já tem uma consulta com o médico 1 hoje às 08:00
    cur.execute('''
        INSERT INTO consultas (usuario_id, medico_id, data, hora)
        VALUES (?, ?, ?, ?)
    ''', (1, 1, hoje, '08:00'))
    cur.execute("ALTER TABLE usuarios ADD COLUMN is_admin INTEGER DEFAULT 0;")
    # Marcar esse horário como indisponível no sistema
    cur.execute("UPDATE horarios SET disponivel = 0 WHERE medico_id = 1 AND data = ? AND hora = '08:00'", (hoje,))

    connection.commit()
    connection.close()
    print("✅ Banco de dados reiniciado e populado com sucesso!")

if __name__ == '__main__':
    init_db()