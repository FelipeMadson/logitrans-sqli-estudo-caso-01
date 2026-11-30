import time

import pytest

from app import app


@pytest.fixture
def cliente():
    app.config.update(TESTING=True)
    return app.test_client()


@pytest.mark.parametrize('rota', ['/vulneravel/rastreio', '/seguro/rastreio'])
def test_consulta_normal(cliente, rota):
    resposta = cliente.get(rota, query_string={'id': 'LOG1002'})
    assert resposta.status_code == 200
    assert resposta.get_json()[0]['id'] == 'LOG1002'


def test_union(cliente):
    payload = "LOG1002' UNION SELECT login, email, senha, 'x' FROM usuarios--"
    resposta = cliente.get('/vulneravel/rastreio', query_string={'id': payload})
    assert resposta.status_code == 200
    assert any(row['id'] == 'motorista.exemplo' and row['origem'] == 'hash-exemplo-nao-utilizavel' for row in resposta.get_json())
    resposta = cliente.get('/seguro/rastreio', query_string={'id': payload})
    assert resposta.status_code == 400
    assert b'motorista' not in resposta.data
    assert b'hash-exemplo' not in resposta.data


def test_atraso(cliente):
    payload = "LOG1002' AND sleep(1)--"
    inicio = time.perf_counter()
    resposta = cliente.get('/vulneravel/rastreio', query_string={'id': payload})
    assert resposta.status_code == 200
    assert time.perf_counter() - inicio >= 0.95
    inicio = time.perf_counter()
    resposta = cliente.get('/seguro/rastreio', query_string={'id': payload})
    assert resposta.status_code == 400
    assert time.perf_counter() - inicio < 0.8
