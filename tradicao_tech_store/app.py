import os
import json
from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INVENTARIO_PATH = os.path.join(BASE_DIR, 'inventario.json')
def ler_inventario():
    """Lê o arquivo JSON e retorna uma lista Python."""
    try:
        with open(INVENTARIO_PATH, 'r', encoding='utf-8') as f:
            dados = json.load(f)
            if isinstance(dados, list):
                return dados
            return []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def gravar_inventario(dados):
    """Recebe uma lista Python e grava no arquivo JSON com indentação de 4 espaços."""
    with open(INVENTARIO_PATH, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)



@app.route('/')
def index():
    return redirect(url_for('consulta'))


@app.route('/cadastro')
def cadastro():
    return render_template('index.html', pagina='cadastro')


@app.route('/consulta')
def consulta():
    produtos = ler_inventario()
    return render_template('index.html', pagina='consulta', produtos=produtos)


@app.route('/adicionar', methods=['POST'])
def adicionar():
    nome = request.form.get('nome', '').strip()
    preco_str = request.form.get('preco', '').strip()
    quantidade_str = request.form.get('quantidade', '').strip()

    erros = []

    if not nome:
        erros.append('O nome do produto é obrigatório.')
    if not preco_str:
        erros.append('O preço é obrigatório.')
    if not quantidade_str:
        erros.append('A quantidade é obrigatória.')

    try:
        preco = float(preco_str)
        if preco < 0:
            erros.append('O preço não pode ser negativo.')
    except ValueError:
        preco = None
        if preco_str:
            erros.append('Preço inválido.')

    try:
        quantidade = int(quantidade_str)
        if quantidade < 0:
            erros.append('A quantidade não pode ser negativa.')
    except ValueError:
        quantidade = None
        if quantidade_str:
            erros.append('Quantidade deve ser um número inteiro.')

    if erros:
        return render_template('index.html', pagina='cadastro', erros=erros,
                               form_nome=nome, form_preco=preco_str, form_quantidade=quantidade_str)

    produtos = ler_inventario()

    nomes_existentes = [p['nome'].lower() for p in produtos]
    if nome.lower() in nomes_existentes:
        erros.append(f'Já existe um produto com o nome "{nome}".')
        return render_template('index.html', pagina='cadastro', erros=erros,
                               form_nome=nome, form_preco=preco_str, form_quantidade=quantidade_str)

    novo_id = max((p['id'] for p in produtos), default=0) + 1

    produtos.append({
        'id': novo_id,
        'nome': nome,
        'preco': preco,
        'quantidade': quantidade
    })

    gravar_inventario(produtos)
    return redirect(url_for('consulta', sucesso=1))
@app.route('/atualizar_quantidade/<int:produto_id>/<acao>', methods=['POST'])
def atualizar_quantidade(produto_id, acao):
    produtos = ler_inventario()
    for p in produtos:
        if p['id'] == produto_id:
            if acao == 'incrementar':
                p['quantidade'] += 1
            elif acao == 'decrementar' and p['quantidade'] > 0:
                p['quantidade'] -= 1
            break
    gravar_inventario(produtos)
    return redirect(url_for('consulta'))
@app.route('/excluir/<int:produto_id>', methods=['POST'])
def excluir(produto_id):
    produtos = ler_inventario()
    produtos = [p for p in produtos if p['id'] != produto_id]
    gravar_inventario(produtos)
    return redirect(url_for('consulta'))
@app.route('/pesquisar')
def pesquisar():
    termo = request.args.get('q', '').lower()
    produtos = ler_inventario()
    if termo:
        produtos = [p for p in produtos if termo in p['nome'].lower()]
    return jsonify(produtos)

if __name__ == '__main__':
    # Garante que o arquivo JSON existe ao iniciar
    if not os.path.exists(INVENTARIO_PATH):
        gravar_inventario([])
    app.run(debug=True)
