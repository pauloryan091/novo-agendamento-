import os, sqlite3
from flask import Flask, g, request, jsonify, send_from_directory
from flask_cors import CORS
BASE = os.path.dirname(__file__)
DATABASE = os.path.join(BASE, 'banco.db')
app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON;')
    return db
@app.teardown_appcontext
def close_db(exc):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()
def execute_db(query, args=()):
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    lid = cur.lastrowid
    cur.close()
    return lid
def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows
@app.route('/api/clientes', methods=['GET','POST'])
def api_clientes():
    if request.method == 'GET':
        rows = query_db('SELECT * FROM clientes ORDER BY created_at DESC')
        return jsonify([dict(r) for r in rows])
    data = request.get_json() or {}
    nome = data.get('nome')
    telefone = data.get('telefone')
    email = data.get('email')
    if not nome or not telefone:
        return jsonify({'error':'nome e telefone obrigatórios'}), 400
    cid = execute_db('INSERT INTO clientes (nome, telefone, email) VALUES (?,?,?)',(nome,telefone,email))
    return jsonify({'id': cid,'success': True})
@app.route('/api/servicos', methods=['GET','POST'])
def api_servicos():
    if request.method == 'GET':
        rows = query_db('SELECT * FROM servicos WHERE ativo=1 ORDER BY titulo')
        return jsonify([dict(r) for r in rows])
    data = request.get_json() or {}
    titulo = data.get('titulo')
    descricao = data.get('descricao')
    preco = data.get('preco',0)
    sid = execute_db('INSERT INTO servicos (titulo, descricao, preco) VALUES (?,?,?)',(titulo,descricao,preco))
    return jsonify({'id': sid})
@app.route('/api/agendamentos', methods=['GET','POST'])
def api_agendamentos():
    if request.method == 'GET':
        rows = query_db("""SELECT a.*, c.nome as cliente_nome, s.titulo as servico_titulo
                          FROM agendamentos a
                          JOIN clientes c ON a.cliente_id = c.id
                          JOIN servicos s ON a.servico_id = s.id
                          ORDER BY data_hora DESC""")
        return jsonify([dict(r) for r in rows])
    data = request.get_json() or {}
    cliente_id = data.get('cliente_id')
    servico_id = data.get('servico_id')
    data_hora = data.get('data_hora')
    if not cliente_id or not servico_id or not data_hora:
        return jsonify({'error':'cliente_id, servico_id e data_hora obrigatórios'}),400
    execute_db('INSERT INTO agendamentos (cliente_id, servico_id, data_hora, observacoes) VALUES (?,?,?,?)',
               (cliente_id, servico_id, data_hora, data.get('observacoes')))
    return jsonify({'success': True})
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def pages(path):
    if path == '' or path.endswith('.html'):
        candidate = path if path else 'index.html'
        tpl = os.path.join(BASE, 'templates', candidate)
        if os.path.exists(tpl):
            return send_from_directory(os.path.join(BASE,'templates'), candidate)
    return send_from_directory(os.path.join(BASE,'templates'), 'index.html')
if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        print('Banco não encontrado. Rode: python migracao.py')
    app.run(debug=True, host='0.0.0.0', port=5000)
