from pathlib import Path
from contextlib import closing
import sqlite3, json, csv

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "leads.db"
LEGACY_JSON_PATH = DATA_DIR / "leads.json"

FIELDS = ("id", "name", "email", "stage", "created")

# ==========================================
# CONEXAO E INICIALIZACAO DO BANCO
# ==========================================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    # permite acessar as colunas pelo nome: row["email"]
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Cria a tabela (se nao existir) e importa os leads do antigo leads.json
    na primeira execucao.
    """
    with closing(get_connection()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                name    TEXT NOT NULL,
                email   TEXT NOT NULL UNIQUE COLLATE NOCASE,
                stage   TEXT NOT NULL DEFAULT 'Novo',
                created TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_leads_name ON leads(name)")

        empty = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0] == 0
        if empty:
            _migrate_from_json(conn)

def _migrate_from_json(conn):
    # o arquivo JSON e mantido intacto, serve como backup
    if not LEGACY_JSON_PATH.exists():
        return 0
    try:
        leads = json.loads(LEGACY_JSON_PATH.read_text(encoding="utf-8") or "[]")
    except json.JSONDecodeError:
        return 0

    rows, seen = [], set()
    for l in leads:
        if not (l.get("name") and l.get("email") and l.get("created")):
            continue
        # pula e-mails duplicados que possam existir no JSON
        if l["email"].lower() in seen:
            continue
        seen.add(l["email"].lower())
        rows.append((l["name"], l["email"], l.get("stage") or "Novo", l["created"]))

    cur = conn.executemany(
        "INSERT OR IGNORE INTO leads (name, email, stage, created) VALUES (?, ?, ?, ?)",
        rows,
    )
    return cur.rowcount

# ==========================================
# CONTROLLER DE LEADS (CRIAR, LER E BUSCAR)
# ==========================================

# LER TODOS OS LEADS
def read_leads():
    with closing(get_connection()) as conn:
        rows = conn.execute("SELECT * FROM leads ORDER BY id").fetchall()
    return [dict(row) for row in rows]

# CHECAR SE O E-MAIL JA EXISTE (sem diferenciar maiusculas/minusculas)
def email_exists(email):
    with closing(get_connection()) as conn:
        row = conn.execute("SELECT 1 FROM leads WHERE email = ?", (email,)).fetchone()
    return row is not None

# SALVAR / CRIAR NOVO LEAD
def create_lead(lead_dict):
    """
    Insere o lead e retorna o id gerado.
    Retorna None se o e-mail ja estiver cadastrado.
    """
    try:
        with closing(get_connection()) as conn, conn:
            cur = conn.execute(
                "INSERT INTO leads (name, email, stage, created) VALUES (?, ?, ?, ?)",
                (lead_dict["name"], lead_dict["email"], lead_dict["stage"], lead_dict["created"]),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None

# BUSCAR LEADS (POR NOME OU EMAIL)
def read_leads_search(query):
    """
    Recebe o texto de busca e retorna os leads encontrados
    """
    # escapa os curingas do LIKE para buscar o texto literal
    escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"
    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT * FROM leads
            WHERE name LIKE ? ESCAPE '\\' OR email LIKE ? ESCAPE '\\'
            ORDER BY id
            """,
            (pattern, pattern),
        ).fetchall()
    return [dict(row) for row in rows]

# EXPORTAR PARA CSV
def export_csv():
    """
    Salva todos os leads em um arquivo .csv e retorna o caminho dele
    """
    leads = read_leads()

    # se nao tiver nenhum lead salvo, nao tem o que exportar
    if not leads:
        return None

    path_csv = DATA_DIR / "leads.csv"

    try:
        # utf-8-sig adiciona o BOM, assim o Excel reconhece os acentos
        with path_csv.open("w", newline="", encoding="utf-8-sig") as file_csv:
            writer = csv.DictWriter(file_csv, FIELDS)
            writer.writeheader()
            writer.writerows(leads)
        return path_csv
    except PermissionError:
        return None

# cria o banco assim que o modulo e importado
init_db()
