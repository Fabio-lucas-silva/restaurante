import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor
from flask import Flask, jsonify, request, render_template, redirect, url_for, send_from_directory
import os

app = Flask(__name__, static_folder='static')

def get_db_connection():
    conn = psycopg2.connect(
        dbname='restaurante',
        user='postgres',
        password='wcc@2023',   
        host='localhost',
        port='5433'
    )
    return conn
@app.route('/fornecedores', methods=['GET'])
def get_fornecedores():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM fornecedor;')
    fornecedores = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(fornecedores)

@app.route('/ingredientes', methods=['GET'])
def get_ingredientes():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM ingredientes;')
    ingredientes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(ingredientes)

@app.route('/movimentos', methods=['GET'])
def get_movimentos():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM movimento;')
    movimentos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(movimentos)

@app.route('/pratos', methods=['GET'])
def get_pratos():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM prato;')
    pratos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(pratos)

@app.route('/produtos', methods=['GET'])
def get_produtos():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM produto;')
    produtos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(produtos)

@app.route('/usuarios', methods=['GET'])
def get_usuarios():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM usuario;')
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(usuarios)

@app.route('/', methods=['GET'])
def login_page():
    return render_template('login.html')

@app.route('/cadastro', methods=['GET'])
def cadastro_page():
    return render_template('cadastro.html')

@app.route('/cadastro', methods=['POST'])
def cadastro():
    try:
        dados = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Verificar se o email já existe
        cursor.execute('SELECT id FROM usuario WHERE email = %s', (dados['email'],))
        if cursor.fetchone():
            return jsonify({"success": False, "message": "Este email já está cadastrado"}), 400

        # Inserir novo usuário
        cursor.execute('''
            INSERT INTO usuario (nome, email, senha, telefone, cargo)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
        ''', (dados['nome'], dados['email'], dados['senha'], dados['telefone'], dados['cargo']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"success": True, "message": "Cadastro realizado com sucesso!"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    senha = request.form.get('password')
    
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute('SELECT * FROM usuario WHERE email = %s AND senha = %s', (email, senha))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()

    if usuario:
        return jsonify({"success": True, "message": "Login realizado com sucesso!", "redirect": "/home"})
    else:
        return jsonify({"success": False, "message": "Email ou senha inválidos"}), 401

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/cadastro-produto')
def cadastro_produto():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # Buscar fornecedores para o select
    cursor.execute('SELECT id, nome FROM fornecedor')
    fornecedores = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('cdproduto.html', fornecedores=fornecedores)

@app.route('/cadastrar-produto', methods=['POST'])
def cadastrar_produto():
    try:
        dados = request.form
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO produto (nome, unidade_medida, id_fornecedor, lote, tipo_corte, 
                               condicao_armazenamento, data_validade, quantidade_minima, 
                               quantidade_atual)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        ''', (
            dados['nome'],
            dados['unidade_medida'],
            dados['fornecedor'],
            dados['lote'],
            dados['tipo_corte'],
            dados['condicao_armazenamento'],
            dados['data_validade'],
            dados['quantidade_minima'],
            dados['quantidade_inicial']
        ))
        
        produto_id = cursor.fetchone()[0]
        conn.commit()
        
        # Registrar entrada inicial no movimento
        if float(dados['quantidade_inicial']) > 0:
            cursor.execute('''
                INSERT INTO movimento (id_produto, tipo, quantidade, data_movimento)
                VALUES (%s, 'entrada', %s, CURRENT_TIMESTAMP)
            ''', (produto_id, dados['quantidade_inicial']))
            
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"success": True, "message": "Produto cadastrado com sucesso!"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)