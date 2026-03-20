DROP TABLE IF EXISTS medicos;
DROP TABLE IF EXISTS horarios;

CREATE TABLE medicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    especialidade TEXT NOT NULL
);

CREATE TABLE horarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medico_id INTEGER,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    disponivel BOOLEAN DEFAULT 1,
    FOREIGN KEY (medico_id) REFERENCES medicos (id)
);

CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    senha TEXT NOT NULL
);
CREATE TABLE consultas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    medico_id INTEGER,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
    FOREIGN KEY (medico_id) REFERENCES medicos (id)
);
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