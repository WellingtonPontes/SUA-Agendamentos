from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'sua_chave_muito_segura' 

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- ROTAS DE NAVEGAÇÃO ---

@app.route('/')
def index():
    # SE NÃO TIVER ISSO, ELE NÃO PARA NO LOGIN:
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    
    conn = get_db_connection()
    medicos = conn.execute('SELECT * FROM medicos').fetchall()
    conn.close()
    return render_template('index.html', nome=session['usuario_nome'], horarios=[])

@app.route('/minhas_informacoes')
def minhas_informacoes():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    id_logado = session['usuario_id']
    
    conn = get_db_connection()
    usuario = conn.execute('''
        SELECT u.nome, u.email, u.cpf, e.rua, e.numero, e.cidade, e.estado, e.cep 
        FROM usuarios u
        LEFT JOIN enderecos e ON u.id = e.usuario_id
        WHERE u.id = ?
    ''', (id_logado,)).fetchone()
    conn.close()

    return render_template('minhas_informacoes.html', usuario=usuario)

@app.route('/meus_agendamentos')
def meus_agendamentos():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    id_logado = session['usuario_id']
    hoje = datetime.now().strftime('%Y-%m-%d')

    conn = get_db_connection()
    consultas = conn.execute('''
        SELECT c.id, c.data, c.hora, m.nome as medico_nome, m.especialidade
        FROM consultas c
        JOIN medicos m ON c.medico_id = m.id
        WHERE c.usuario_id = ?
        ORDER BY c.data ASC, c.hora ASC
    ''', (id_logado,)).fetchall()
    conn.close()

    return render_template('meus_agendamentos.html', consultas=consultas, hoje=hoje)

# --- SISTEMA DE LOGIN ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        cpf = request.form.get('cpf')
        senha = request.form.get('senha')

        conn = get_db_connection()
        usuario = conn.execute('SELECT * FROM usuarios WHERE cpf = ?', (cpf,)).fetchone()
        conn.close()

        if usuario and usuario['senha'] == senha:
            session['usuario_id'] = usuario['id']
            session['usuario_nome'] = usuario['nome']
            session['is_admin'] = usuario['is_admin'] # Salva o nível de acesso

            # Redirecionamento baseado no cargo
            if usuario['is_admin'] == 1:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('home'))
        
        return "Erro no login", 401
    return render_template('login.html')

@app.route('/sair')
def sair():
    session.clear() 
    return redirect(url_for('login'))

# --- ROTAS DA API (PARA O JAVASCRIPT) ---

@app.route('/get_medicos/<especialidade>')
def get_medicos(especialidade):
    conn = get_db_connection()
    medicos = conn.execute('SELECT id, nome FROM medicos WHERE especialidade = ?', (especialidade,)).fetchall()
    conn.close()
    
    lista_medicos = []
    for m in medicos:
        lista_medicos.append({'id': m['id'], 'nome': m['nome']})
    
    return {"medicos": lista_medicos}

@app.route('/get_horarios/<int:medico_id>/<data>')
def get_horarios(medico_id, data):
    conn = get_db_connection()
    query = 'SELECT id, hora FROM horarios WHERE medico_id = ? AND data = ? AND disponivel = 1'
    horarios = conn.execute(query, (medico_id, data)).fetchall()
    conn.close()
    return {"horarios": [dict(h) for h in horarios]}

# --- AÇÃO DE AGENDAR ---

@app.route('/confirmar_agendamento', methods=['POST'])
def confirmar_agendamento():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    id_horario = request.form.get('id_horario')
    id_logado = session['usuario_id']

    conn = get_db_connection()
    h = conn.execute('SELECT * FROM horarios WHERE id = ?', (id_horario,)).fetchone()

    if h:
        conn.execute('''
            INSERT INTO consultas (usuario_id, medico_id, data, hora)
            VALUES (?, ?, ?, ?)
        ''', (id_logado, h['medico_id'], h['data'], h['hora']))

        conn.execute('UPDATE horarios SET disponivel = 0 WHERE id = ?', (id_horario,))
        conn.commit()
    
    conn.close()
    return redirect(url_for('meus_agendamentos'))

@app.route('/cancelar_agendamento', methods=['POST'])
def cancelar_agendamento():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    id_consulta = request.form.get('id_agendamento')

    conn = get_db_connection()
    # 1. Busca os dados da consulta antes de deletar para saber qual horário liberar
    consulta = conn.execute('SELECT * FROM consultas WHERE id = ?', (id_consulta,)).fetchone()

    if consulta:
        # 2. Deleta a consulta do paciente
        conn.execute('DELETE FROM consultas WHERE id = ?', (id_consulta,))
        
        # 3. Importante: Volta o horário do médico para 'disponivel = 1'
        conn.execute('''
            UPDATE horarios 
            SET disponivel = 1 
            WHERE medico_id = ? AND data = ? AND hora = ?
        ''', (consulta['medico_id'], consulta['data'], consulta['hora']))
        
        conn.commit()
    
    conn.close()
    # 4. Recarrega a página para o card sumir
    return redirect(url_for('meus_agendamentos'))

@app.route('/admin')
def admin_dashboard():
    if 'usuario_id' not in session or session.get('is_admin') != 1:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    # Aqui o ADM pode ver todas as consultas do sistema
    consultas = conn.execute('''
        SELECT c.id, u.nome as paciente, m.nome as medico, c.data, c.hora 
        FROM consultas c
        JOIN usuarios u ON c.usuario_id = u.id
        JOIN medicos m ON c.medico_id = m.id
    ''').fetchall()
    conn.close()
    
    return render_template('admin_dashboard.html', consultas=consultas)


# --- INICIALIZAÇÃO DO SERVIDOR (SEMPRE NO FINAL) ---

if __name__ == '__main__':

    app.run(host='0.0.0.0', port=5000, debug=True)