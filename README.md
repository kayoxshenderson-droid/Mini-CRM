# Mini-CRM de Leads

Um sistema simples de gerenciamento de leads via linha de comando feito em Python. O objetivo do projeto é servir como uma ferramenta direta e leve para cadastrar contatos comerciais, acompanhar a etapa de cada um no funil de vendas e exportar relatórios em CSV sem precisar de dependências externas ou configurações complexas.

---

## O que o sistema faz

- Cadastro de novos leads com nome, e-mail e etapa do funil.
- Gravação automática da data de cadastro.
- Validação para evitar campos vazios, e-mails inválidos ou registros duplicados.
- Visualização de toda a base em formato de tabela no terminal.
- Busca rápida por nome ou endereço de e-mail.
- Exportação da base de leads para arquivo CSV compatível com Excel e Google Sheets.
- Armazenamento local em SQLite (`sqlite3`, nativo do Python), sem servidor de banco de dados.
- E-mail único garantido pelo próprio banco (`UNIQUE COLLATE NOCASE`).
- Migração automática dos leads de um `leads.json` antigo na primeira execução.

---

## Estrutura do projeto

O código foi organizado seguindo a separação básica de responsabilidades (padrão MVC):

```text
Mini-CRM/
│
├── data/
│   ├── leads.db           # Banco SQLite (criado automaticamente)
│   ├── leads.json         # Base legada; importada uma vez e mantida como backup
│   └── leads.csv          # Arquivo gerado ao exportar
│
├── model.py               # Estrutura e padronização dos dados do lead
├── control.py             # Persistência em SQLite, leitura, busca e exportação
├── app.py                 # Menu interativo e interface no terminal
└── README.md              # Documentação do projeto
```

---

## Como rodar o projeto

### Requisitos
- Python 3.10 ou superior instalado.
- Apenas bibliotecas nativas do Python (`sqlite3`, `pathlib`, `json`, `csv`, `datetime`), sem necessidade de `pip install`.

### Executando

1. Clone o repositório ou baixe os arquivos:
   ```bash
   git clone https://github.com/kayoxshenderson-droid/Mini-CRM.git
   cd Mini-CRM
   ```

2. Execute o script principal:
   ```bash
   python app.py
   ```

---

## Banco de dados

O arquivo `data/leads.db` é criado automaticamente na primeira execução, com a tabela:

```sql
CREATE TABLE leads (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    email   TEXT NOT NULL UNIQUE COLLATE NOCASE,
    stage   TEXT NOT NULL DEFAULT 'Novo',
    created TEXT NOT NULL
);
```

Se existir um `data/leads.json` da versão anterior e o banco estiver vazio, os leads são importados automaticamente (duplicados por e-mail são ignorados). O JSON não é apagado.

Para inspecionar o banco: `sqlite3 data/leads.db "SELECT * FROM leads;"`

---

## Exemplo de uso

Ao rodar a aplicação, o seguinte menu é exibido:

```text
=== Mini CRM de Leads ===
[1] Adicionar lead
[2] Listar leads
[3] Buscar (nome/e-mail)
[4] Exportar para CSV
[0] Sair do programa

Escolha uma opção: 2

============================================================
## | Nome            | E-mail                 | Etapa
------------------------------------------------------------
01 | Carlos Silva    | carlos@empresa.com     | Proposta
02 | Mariana Souza   | mariana@startup.io     | Fechado
03 | Roberto Lima    | roberto@tech.com       | Contato
============================================================
```

---

## Ideias de melhorias futuras

- Implementar edição e exclusão de contatos direto pelo menu.
- Adicionar filtros por etapa do funil.
- Criar uma interface web básica com Flask ou Streamlit.

---

## Licença

Projeto sob a [Licença MIT](LICENSE). Sinta-se livre para usar e modificar.
