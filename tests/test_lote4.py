"""Testes de regressão do quarto lote de correções (PROBLEMAS_E_MELHORIAS.md).

Itens: DB-01, NEG-08, SEC-07. Cada teste cita o ID do item que protege.
"""
import io
import os
from datetime import date, timedelta

from PIL import Image

import banco_dados
from banco_dados import cpf_valido, get_db_connection, get_produto_by_id
from test_criticos import criar_gerente, criar_produto, formulario_produto, imagem_png, logar, vender

HOJE = date.today()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def produto_alcatra():
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM produtos WHERE nome = 'Alcatra'").fetchone()


# ---------------------------------------------------------------- DB-01

def test_db01_caminho_padrao_do_banco_e_absoluto_e_ancorado_no_projeto(monkeypatch):
    monkeypatch.delenv('DB_PATH', raising=False)
    caminho = banco_dados._caminho_banco()
    assert os.path.isabs(caminho)
    assert caminho == os.path.join(RAIZ, 'acougue.db')


def test_db01_caminho_padrao_independe_da_pasta_de_onde_o_processo_roda(tmp_path, monkeypatch):
    monkeypatch.delenv('DB_PATH', raising=False)
    monkeypatch.chdir(tmp_path)
    assert banco_dados._caminho_banco() == os.path.join(RAIZ, 'acougue.db')


# ---------------------------------------------------------------- NEG-08

def test_neg08_nome_do_cliente_e_obrigatorio_no_fiado(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}],
                       metodo_pagamento='pagamento_prazo',
                       data_vencimento=(HOJE + timedelta(days=10)).isoformat())
    assert resposta.status_code == 400
    assert 'nome' in resposta.get_json()['error'].lower()


def test_neg08_vencimento_e_comparado_com_a_data_da_venda_nao_com_hoje(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    data_venda = (HOJE - timedelta(days=5)).isoformat()
    # antes de hoje, mas depois da data da venda: deve ser aceito
    vencimento = (HOJE - timedelta(days=2)).isoformat()
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}],
                       metodo_pagamento='pagamento_prazo', nome_cliente='Zé',
                       data_venda=data_venda, data_vencimento=vencimento)
    assert resposta.status_code == 200, resposta.get_json()


def test_neg08_vencimento_antes_da_data_da_venda_e_recusado(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    data_venda = (HOJE - timedelta(days=2)).isoformat()
    vencimento_antes_da_venda = (HOJE - timedelta(days=5)).isoformat()
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}],
                       metodo_pagamento='pagamento_prazo', nome_cliente='Zé',
                       data_venda=data_venda, data_vencimento=vencimento_antes_da_venda)
    assert resposta.status_code == 400


def test_neg08_venda_retroativa_alem_do_limite_e_recusada(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}], data_venda='2020-01-01')
    assert resposta.status_code == 400


def test_neg08_venda_no_futuro_e_recusada(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    amanha = (HOJE + timedelta(days=1)).isoformat()
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}], data_venda=amanha)
    assert resposta.status_code == 400


def test_neg08_cpf_invalido_e_recusado_no_fiado(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}],
                       metodo_pagamento='pagamento_prazo', nome_cliente='Zé', cpf='111.111.111-11',
                       data_vencimento=(HOJE + timedelta(days=10)).isoformat())
    assert resposta.status_code == 400
    assert 'cpf' in resposta.get_json()['error'].lower()


def test_neg08_cpf_valido_e_aceito_no_fiado(client):
    logar(client, criar_gerente())
    produto_id = criar_produto(quantidade=10)
    resposta = vender(client, [{'id': produto_id, 'quantidade': 1}],
                       metodo_pagamento='pagamento_prazo', nome_cliente='Zé', cpf='111.444.777-35',
                       data_vencimento=(HOJE + timedelta(days=10)).isoformat())
    assert resposta.status_code == 200, resposta.get_json()


def test_neg08_algoritmo_do_digito_verificador_do_cpf():
    assert cpf_valido('111.444.777-35')
    assert not cpf_valido('111.444.777-34')  # dígito verificador errado
    assert not cpf_valido('111.111.111-11')  # todos os dígitos iguais
    assert not cpf_valido('123')
    assert not cpf_valido('')


# ---------------------------------------------------------------- SEC-07

def test_sec07_arquivo_que_nao_e_imagem_e_recusado_mesmo_com_extensao_permitida(client, app):
    logar(client, criar_gerente())
    conteudo = io.BytesIO(b'nao sou uma imagem, so tenho a extensao')
    dados = formulario_produto(foto=(conteudo, 'malware.jpg'))
    resposta = client.post('/produtos/novo', data=dados, content_type='multipart/form-data')
    assert resposta.status_code == 200  # formulário re-renderizado com erro, sem redirecionar
    assert 'não é uma imagem válida' in resposta.get_data(as_text=True)
    assert produto_alcatra() is None
    assert os.listdir(app.config['UPLOAD_FOLDER']) == []


def test_sec07_imagem_real_ainda_e_aceita_e_regravada_pelo_pillow(client, app):
    logar(client, criar_gerente())
    dados = formulario_produto(foto=(imagem_png(), 'boa.png'))
    resposta = client.post('/produtos/novo', data=dados, content_type='multipart/form-data')
    assert resposta.status_code == 302, resposta.get_data(as_text=True)
    caminho = os.path.join(app.config['UPLOAD_FOLDER'], produto_alcatra()['foto'])
    with Image.open(caminho) as imagem:
        assert imagem.format == 'PNG'


def test_sec07_bytes_anexados_depois_da_imagem_sao_descartados_ao_regravar(client, app):
    logar(client, criar_gerente())
    payload_malicioso = b'<?php system($_GET["c"]); ?>'
    conteudo = imagem_png().getvalue() + payload_malicioso
    dados = formulario_produto(foto=(io.BytesIO(conteudo), 'polyglot.png'))
    resposta = client.post('/produtos/novo', data=dados, content_type='multipart/form-data')
    assert resposta.status_code == 302, resposta.get_data(as_text=True)
    caminho = os.path.join(app.config['UPLOAD_FOLDER'], produto_alcatra()['foto'])
    with open(caminho, 'rb') as arquivo:
        salvo = arquivo.read()
    assert payload_malicioso not in salvo
