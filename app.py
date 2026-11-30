import re
import sqlite3
import time

from flask import Flask, jsonify, request

app = Flask(__name__)


def criar_banco():
    banco = sqlite3.connect(":memory:")
    banco.row_factory = sqlite3.Row
    banco.create_function("sleep", 1, lambda segundos: time.sleep(float(segundos)) or 1)
    banco.executescript("""
        CREATE TABLE cargas (id TEXT, status TEXT, origem TEXT, destino TEXT);
        CREATE TABLE usuarios (login TEXT, email TEXT, senha TEXT);
        INSERT INTO cargas VALUES ('LOG1001', 'Em trânsito', 'Brasília', 'Goiânia');
        INSERT INTO cargas VALUES ('LOG1002', 'Entregue', 'Brasília', 'São Paulo');
        INSERT INTO usuarios VALUES ('motorista.exemplo', 'motorista@example.test', 'hash-exemplo-nao-utilizavel');
        INSERT INTO usuarios VALUES ('motorista.ficticio', 'ficticio@example.test', 'hash-ficticio-nao-utilizavel');
    """)
    return banco


@app.get('/vulneravel/rastreio')
def vulneravel():
    identificador = request.args.get('id', '')
    with criar_banco() as banco:
        try:
            linhas = banco.execute("SELECT id, status, origem, destino FROM cargas WHERE id = '" + identificador + "'").fetchall()
        except sqlite3.Error:
            return jsonify(erro='Erro na consulta'), 400
    return jsonify([dict(linha) for linha in linhas])


@app.get('/seguro/rastreio')
def seguro():
    identificador = request.args.get('id', '')
    if not re.fullmatch(r'LOG[0-9]+', identificador):
        return jsonify(erro='Requisição inválida'), 400
    with criar_banco() as banco:
        linhas = banco.execute('SELECT id, status, origem, destino FROM cargas WHERE id = ?', (identificador,)).fetchall()
    return jsonify([dict(linha) for linha in linhas])


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
