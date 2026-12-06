# LogiTrans — estudo de caso de SQL Injection

> **Aviso: uso educacional.**
> - A rota `/vulneravel/rastreio` é vulnerável **de propósito**, para fins didáticos. Não a corrija nem a reutilize em outros projetos.
> - Execute somente em `localhost` (`127.0.0.1`). Nunca publique este serviço.
> - Todos os dados (cargas, usuários, e-mails e hashes) são fictícios.
> - Nunca use `debug=True` nem `host="0.0.0.0"` neste app: isso exporia a rota vulnerável (e o depurador) à rede.

Demonstração educacional do Estudo de Caso 01 do Instituto Federal de Brasília (IFB), disciplina Segurança de Aplicações, professor Eduardo Alencar.

**Integrantes:** Abner Oliveira, Endryo Matos, Felipe Madison e Lorrane Medeiros.

O portal fictício consulta cargas em um SQLite criado em memória a cada requisição. A versão vulnerável concatena entrada à instrução SQL. A versão segura valida o identificador no servidor (`LOG` seguido de algarismos) e usa consulta parametrizada. Os dados e o hash são fictícios e não representam credenciais reais. A demonstração não implementa autenticação.

```mermaid
flowchart LR
    A[Entrada manipulada] --> B[Concatenação SQL]
    B --> C[SQLite executa SQL alterado]
    C --> D[Dados de usuários ou atraso]
```

```mermaid
flowchart LR
    A[Identificador] --> B{Formato permitido?}
    B -- Não --> C[Erro genérico 400]
    B -- Sim --> D[Consulta parametrizada]
    D --> E[Resultado da carga]
```

## Executar

Requer Python 3.10 ou superior. No PowerShell, dentro desta pasta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

O servidor escuta apenas em `127.0.0.1:5000`. Em outro terminal, execute `python -m pytest -v`. Uma consulta comum pode ser feita em `http://127.0.0.1:5000/vulneravel/rastreio?id=LOG1002` ou substituindo `vulneravel` por `seguro`.

Para reproduzir os ataques sem problemas de codificação da URL, use `curl.exe -G --data-urlencode`:

```powershell
curl.exe -G --data-urlencode "id=LOG1002' UNION SELECT login, email, senha, 'x' FROM usuarios--" http://127.0.0.1:5000/vulneravel/rastreio
curl.exe -G --data-urlencode "id=LOG1002' AND sleep(1)--" http://127.0.0.1:5000/vulneravel/rastreio
```

Repita nas rotas `/seguro/rastreio`: ambas retornam erro 400 genérico. O `UNION` precisa de quatro colunas porque a consulta de cargas seleciona quatro; login, email e hash de exemplo aparecem nos campos `id`, `status` e `origem` do resultado. O quarto valor apenas completa o número de colunas.

SQLite não possui `SLEEP` nativo. A função `sleep(n)` é registrada somente na conexão em memória da demonstração e simula de forma controlada o `SLEEP(5)` do MySQL mencionado no caso. O teste usa um segundo para ser mais rápido; essa simulação isolada não demonstra impacto em outros endpoints.

## Testes

`test_app.py` cobre as três situações do caso:

| Teste | Rota vulnerável | Rota segura |
| --- | --- | --- |
| Consulta `LOG1002` | 200 com a carga | 200 com a carga |
| `UNION SELECT` em `usuarios` | devolve login, e-mail e hash | 400, sem dados |
| `AND sleep(1)--` | resposta atrasa ≥ 1 s | 400 imediato |

Os testes `test_consultar_seguro_parametriza_payload` e `test_payload_or_retorna_tudo_na_rota_vulneravel` mostram, sem depender do regex, que a consulta parametrizada trata `' OR '1'='1` como texto e não devolve registros, enquanto a concatenação devolve todas as cargas.

Última execução local (Python 3.12, Windows): `6 passed`.

**Uso educacional:** execute somente localmente. A rota vulnerável existe para estudo e não deve ser publicada como serviço ou usada com dados reais.
