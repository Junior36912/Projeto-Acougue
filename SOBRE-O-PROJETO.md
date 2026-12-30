# Açougue - Sistema de Gestão

Sistema de gestão de um açougue: estoque, vendas à vista e fiado, fornecedores, usuários e relatórios em PDF.

> Documento criado em 30/12/2026 a partir do código e da documentação existente. Senhas, tokens e arquivos `.env` não foram lidos para escrevê-lo. O que está marcado como não testado não foi executado.

## Ficha rápida

| | |
|---|---|
| Para abrir | `proj acougue` no terminal |
| Pasta | `Projetos/Clientes/Açougue - Sistema de Gestão` |
| Situação | Em desenvolvimento. Lote 4 de correções enviado em 30/12/2026. |
| Tamanho | 115 arquivos, 130 MB (sem dependências) |

## O que faz

- Produtos com foto, categoria, validade e estoque.
- Vendas à vista e a prazo, com contas a receber.
- Fornecedores (CNPJ validado), usuários gerente e funcionário.
- Dashboard, alertas e relatórios em PDF.
- Backup automático do banco e das fotos.

## Como instalar e abrir

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py                      # http://localhost:5000
```
O banco fica sempre nesta pasta, mesmo que o sistema seja aberto de outro lugar (item DB-01, corrigido).

## Dados

SQLite (`acougue.db`). O esquema migra sozinho, com cópia antes.

## Serviços e programas ligados a ele

- Nenhuma externa

## Organização da pasta

| Item | O que é |
|---|---|
| `backups/` | Cópias do banco (não vai ao Git) |
| `cypress/` | 0 itens |
| `instance/` | Dados locais |
| `static/` | Estilos, scripts e imagens |
| `templates/` | Páginas HTML |
| `tests/` | Testes automáticos |
| `.gitignore` | O que o Git ignora |
| `acougue.db` | Dado local ou sensível: **não enviar ao Git** |
| `app.py` |  |
| `app_logging.py` |  |
| `banco_dados.py` |  |
| `decorators.py` |  |
| `gerador_pdf.py` | gerador_pdf.py |
| `imagens.py` | Miniaturas das fotos de produto. |
| `Picsart_25-05-09_14-15-53-416.png` |  |
| `popular_banco.py` |  |
| `PROBLEMAS_E_MELHORIAS.md` | Revisão do Projeto Açougue — Problemas, Correções e Melhorias |
| `README.md` | Apresentação do projeto |
| `requirements-dev.txt` | Dependências de teste |
| `requirements.txt` | Dependências Python |
| `schema.sql` | Dado local ou sensível |
| `testdb` |  |

## Dependências principais

- `requirements.txt`: Flask, Werkzeug, Jinja2, Flask-WTF, WTForms, APScheduler, reportlab, pillow

## Configurações (só os nomes)

Os valores ficam no `.env` ou no painel do servidor. Nunca escreva os valores neste documento.

`DB_PATH`, `FLASK_DEBUG`, `FLASK_RUN_HOST`, `FLASK_RUN_PORT`, `SECRET_KEY`, `WERKZEUG_RUN_MAIN`

## Endereços do sistema (27)

<details><summary><code>app.py</code> (27)</summary>

| Método | Endereço | Função |
|---|---|---|
| GET | `/backup` | `download_backup` |
| GET | `/` | `index` |
| GET/POST | `/login` | `login` |
| GET/POST | `/conta/senha` | `trocar_senha` |
| GET | `/logout` | `logout` |
| GET | `/produtos` | `listar_produtos` |
| GET/POST | `/produtos/novo` | `novo_produto` |
| GET/POST | `/produtos/editar/<int:id>` | `editar_produto` |
| POST | `/produtos/excluir/<int:id>` | `excluir_produto_route` |
| GET | `/fornecedores` | `listar_fornecedores` |
| GET/POST | `/fornecedores/novo` | `novo_fornecedor` |
| GET/POST | `/fornecedores/editar/<int:id>` | `editar_fornecedor` |
| POST | `/fornecedores/excluir/<int:id>` | `excluir_fornecedor` |
| GET/POST | `/vendas/nova` | `nova_venda` |
| GET | `/relatorios` | `relatorios` |
| GET | `/relatorios/<report_type>` | `relatorios_unificados` |
| GET | `/relatorios/gerar_pdf` | `relatorio_pdf` |
| GET | `/admin/usuarios` | `admin_usuarios` |
| GET | `/admin/estoque` | `admin_estoque` |
| GET/POST | `/admin/usuarios/novo` | `novo_usuario` |
| POST | `/admin/usuarios/editar/<int:id>` | `editar_usuario` |
| POST | `/admin/usuarios/excluir/<int:id>` | `excluir_usuario` |
| GET | `/dashboard` | `dashboard` |
| GET | `/vendas/listar_vendas_prazo` | `listar_vendas_prazo` |
| POST | `/vendas/listar_vendas_prazo/pagar/<venda_id>` | `pagar_venda_prazo` |
| POST | `/vendas/listar_vendas_prazo/adicionar_observacao/<venda_id>` | `adicionar_observacao_venda_prazo` |
| GET | `/logs` | `visualizar_logs` |

</details>

## Testes

`pip install -r requirements-dev.txt` e `pytest tests/ -v` (não alteram o banco real).

## Publicação

Ainda sem configuração de produção (item INF-03).

## Cuidados

- **Repositório público no GitHub.** Não enviar `acougue.db`, `backups/` nem dados de clientes.

## Pendências

- `PROBLEMAS_E_MELHORIAS.md` tem a lista completa, com o plano de lotes.

## Situação no Git em 30/12/2026

- Repositório: [Junior36912/Projeto-Acougue](https://github.com/Junior36912/Projeto-Acougue)
- Branch atual: `main`
- Último commit: 2026-12-30 — Lote 4
- Mudanças não enviadas: nenhuma

## Outros documentos desta pasta

- [`PROBLEMAS_E_MELHORIAS.md`](<PROBLEMAS_E_MELHORIAS.md>) — Revisão do Projeto Açougue — Problemas, Correções e Melhorias
- [`README.md`](<README.md>) — 🥩 Sistema de Gestão para Açougue
