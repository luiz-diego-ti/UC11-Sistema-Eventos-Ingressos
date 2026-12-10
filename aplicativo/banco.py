"""Cria as conexões SQLite e a estrutura de tabelas utilizada pela aplicação.
Os valores enviados nas consultas são vinculados por parâmetros, separados dos comandos SQL."""

import sqlite3
from aplicativo.configuracao import CAMINHO_BANCO

def conectar():
    """Abre uma conexão com o arquivo SQLite e configura integridade referencial e acesso às linhas por nome."""
    # Cria o diretório do banco se necessário, sem falhar quando já existe.
    CAMINHO_BANCO.parent.mkdir(parents=True, exist_ok=True)
    # O timeout permite aguardar uma conexão ocupada; o FastAPI pode usar diferentes threads.
    conexao = sqlite3.connect(str(CAMINHO_BANCO), timeout=15, check_same_thread=False)
    # As colunas passam a ser acessíveis pelo nome, além da posição.
    conexao.row_factory = sqlite3.Row
    # Ativa a verificação de vínculos entre tabelas.
    conexao.execute("PRAGMA foreign_keys = ON")
    # WAL é um modo de registro de alterações que ajuda no acesso concorrente.
    conexao.execute("PRAGMA journal_mode = WAL")
    return conexao

def inicializar_banco():
    """Cria as tabelas e os índices caso ainda não existam, sem apagar registros anteriores."""
    # O contexto da conexão confirma a transação em caso de sucesso ou desfaz as alterações em caso de erro.
    with conectar() as conexao:
        # Executa o conjunto de instruções DDL de criação da estrutura.
        conexao.executescript(
            """
            -- Armazena dados do evento, quantidade vendida e preço em centavos.
            CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL, categoria TEXT NOT NULL, descricao TEXT DEFAULT '',
                data_evento TEXT NOT NULL, local TEXT NOT NULL, capacidade INTEGER NOT NULL,
                vendidos INTEGER NOT NULL DEFAULT 0, preco_unitario_centavos INTEGER NOT NULL,
                situacao TEXT NOT NULL DEFAULT 'RASCUNHO', criado_em TEXT NOT NULL
            );
            -- Cada participante possui um e-mail único.
            CREATE TABLE IF NOT EXISTS participantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, email TEXT NOT NULL UNIQUE, telefone TEXT DEFAULT '',
                criado_em TEXT NOT NULL
            );
            -- Registra regras e contadores de desconto.
            CREATE TABLE IF NOT EXISTS cupons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE, tipo_desconto TEXT NOT NULL, valor INTEGER NOT NULL,
                maximo_usos INTEGER NOT NULL, usos_realizados INTEGER NOT NULL DEFAULT 0,
                validade TEXT NOT NULL, ativo INTEGER NOT NULL DEFAULT 1, criado_em TEXT NOT NULL
            );
            -- Relaciona evento e participante; conserva os valores calculados na compra.
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_evento INTEGER NOT NULL REFERENCES eventos(id),
                id_participante INTEGER NOT NULL REFERENCES participantes(id),
                quantidade INTEGER NOT NULL, subtotal_centavos INTEGER NOT NULL,
                desconto_centavos INTEGER NOT NULL DEFAULT 0, total_centavos INTEGER NOT NULL,
                codigo_cupom TEXT, situacao TEXT NOT NULL DEFAULT 'CONFIRMADO',
                entrada_realizada INTEGER NOT NULL DEFAULT 0, entrada_em TEXT,
                criado_em TEXT NOT NULL, cancelado_em TEXT
            );
            -- Mantém o histórico de ações efetuadas no aplicativo.
            CREATE TABLE IF NOT EXISTS registros_auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                responsavel TEXT NOT NULL, perfil TEXT NOT NULL, acao TEXT NOT NULL,
                entidade TEXT NOT NULL, id_entidade INTEGER, detalhes TEXT DEFAULT '', criado_em TEXT NOT NULL
            );
            -- Índices apoiam consultas e filtros em colunas utilizadas com frequência.
            CREATE INDEX IF NOT EXISTS idx_eventos_situacao ON eventos(situacao);
            CREATE INDEX IF NOT EXISTS idx_eventos_categoria ON eventos(categoria);
            CREATE INDEX IF NOT EXISTS idx_pedidos_evento ON pedidos(id_evento);
            CREATE INDEX IF NOT EXISTS idx_pedidos_situacao ON pedidos(situacao);
            CREATE INDEX IF NOT EXISTS idx_auditoria_criacao ON registros_auditoria(criado_em);
            """
        )
