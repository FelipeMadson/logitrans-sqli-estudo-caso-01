import time

import pytest

from app import app, consultar_seguro, criar_banco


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


def test_consultar_seguro_parametriza_payload():
    banco = criar_banco()
    try:
        assert consultar_seguro(banco, "' OR '1'='1") == []
        assert consultar_seguro(banco, "LOG1002' OR '1'='1") == []
        assert [linha['id'] for linha in consultar_seguro(banco, 'LOG1001')] == ['LOG1001']
    finally:
        banco.close()


def test_payload_or_retorna_tudo_na_rota_vulneravel(cliente):
    resposta = cliente.get('/vulneravel/rastreio', query_string={'id': "' OR '1'='1"})
    assert resposta.status_code == 200
    assert len(resposta.get_json()) == 2
