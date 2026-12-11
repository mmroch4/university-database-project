# Projeto

[Repositório](https://github.com/mmroch4/university-database-project)

## Como rodar

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Criar a base de dados (e, opcionalmente, inserir dados de teste)
flask --app src.app init-db
flask --app src.app seed-db

# 4. (Opcional) Testar o acesso à BD, listando o conteúdo de uma tabela
python3 test_db_connection.py NOME_DE_UMA_TABELA

# 5. Iniciar o servidor
python3 server.py
```

> Para gerar o arquivo `src/database/seed.sql`, insira na raíz do repositório um ficheiro `.xlsx` contendo o dataset válido.
> 
> Em seguida, execute o seguinte comando: `python3 scripts/convert-dataset-to-seed-file.py`

Os comandos devem ser executados na raiz do projeto (fora da pasta `src/`).

A aplicação fica disponível em http://127.0.0.1:9000 (ou http://localhost:9000). Cada SQL executado é mostrado no terminal.

A base de dados é o ficheiro `src/database/unesco.db` (configurado em `src/config.py`).

## Dependências

| Pacote | Versão | Utilização | Documentação |
|---|---|---|---|
| Flask | 3.1.3 | Servidor web e comandos `init-db` / `seed-db` | [flask.palletsprojects.com](https://flask.palletsprojects.com/en/stable/) |
| Jinja2 | 3.1.6 | Templates HTML | [jinja.palletsprojects.com](https://jinja.palletsprojects.com/en/stable/) |
| pandas | 3.1.1 | Leitura do `dataset.xlsx` no script de conversão e gestão do dataset | [pandas.pydata.org/docs](https://pandas.pydata.org/docs/) |
| openpyxl | 3.1.5 | Motor usado pelo pandas para ler arquivos `.xlsx` | [openpyxl.readthedocs.io](https://openpyxl.readthedocs.io/en/stable/) |
| PyPika | 0.51.1 | Geração dos `INSERT` do `seed.sql` | [pypika.readthedocs.io](https://pypika.readthedocs.io/en/latest/) |
| beautifulsoup4 | 4.15.0 | Remoção das tags HTML dos nomes dos sítios (`SanitizedName`) | [Beautiful Soup docs](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) |
| sqlite3 | (biblioteca padrão do Python) | Ligação à base de dados SQLite | [docs.python.org](https://docs.python.org/3/library/sqlite3.html) |

As restantes bibliotecas estão no `requirements.txt`.

## Ferramentas

- [draw.io](https://www.drawio.com/)
- [Google Sheets][https://docs.google.com/spreadsheets]
