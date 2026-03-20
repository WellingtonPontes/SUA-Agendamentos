-- 1. Limpeza do banco (Ordem inversa das chaves estrangeiras)
DROP TABLE IF EXISTS enderecos;
DROP TABLE IF EXISTS consultas;
DROP TABLE IF EXISTS horarios;
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS medicos;

-- 2. Tabela de Médicos
CREATE TABLE medicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    especialidade TEXT NOT NULL
);

-- 3. Tabela de Usuários (Pacientes e Admins)
CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf TEXT UNIQUE NOT NULL,
    email TEXT NOT NULL,
    senha TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0  -- 0 para paciente, 1 para admin
);

-- 4. Tabela de Horários (Agenda dos médicos)
CREATE TABLE horarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medico_id INTEGER,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    disponivel INTEGER DEFAULT 1, -- Usando INTEGER para Booleano (0 ou 1)
    FOREIGN KEY (medico_id) REFERENCES medicos (id)
);

-- 5. ÍNDICE ÚNICO (Agora sim, depois que a tabela horarios existe!)
CREATE UNIQUE INDEX IF NOT EXISTS idx_horario_unico ON horarios (medico_id, data, hora);

-- 6. Tabela de Consultas (Agendamentos realizados)
CREATE TABLE consultas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    medico_id INTEGER,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
    FOREIGN KEY (medico_id) REFERENCES medicos (id)
);

-- 7. Tabela de Endereços
CREATE TABLE enderecos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    rua TEXT NOT NULL,
    numero TEXT NOT NULL,
    cidade TEXT NOT NULL,
    estado TEXT NOT NULL,
    cep TEXT NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
);