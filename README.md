# Projeto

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

# 4. Iniciar o servidor
flask --app src.app run --debug
```

> Para gerar o arquivo `src/database/seed.sql`, insira na raíz do repositório um ficheiro `.xlsx` contendo o dataset válido.
> 
> Em seguida, execute o seguinte comando: `python3 scripts/convert-dataset-to-seed-file.py`

Os comandos devem ser executados na raiz do projeto (fora da pasta `src/`).

A aplicação fica disponível em http://127.0.0.1:5000.

## Dependências

- o openpyxl serve para o script de conversão de .xlsx em seed.sql
- pypika para o script de conversão do .xlsx em seed.sql
- o pandas é utilizado para gestão de dados

## Ferramentas

- [DrawSQL](https://drawsql.app/draw)
