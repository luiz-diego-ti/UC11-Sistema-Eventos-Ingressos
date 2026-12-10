"""Ponto de entrada da API FastAPI.
Recebe requisições HTTP, valida dados e perfis, executa regras de negócio e persiste informações no SQLite.
A interface web utiliza as mesmas rotas que os estudantes podem consultar no Swagger."""

import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Depends, Header, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from aplicativo.configuracao import VERSAO_APLICATIVO, MODO_DESAFIO
from aplicativo.banco import conectar, inicializar_banco
from aplicativo.modelos import CriacaoEvento, AtualizacaoEvento, CriacaoParticipante, CriacaoCupom, CriacaoPedido
from aplicativo.regras import (
    preco_valido, quantidade_valida, excede_capacidade,
    calcular_desconto, deve_incrementar_uso_cupom, deve_liberar_vagas,
    permite_entrada_repetida, inclui_cancelados_na_receita, permite_evento_passado
)

# Localiza os arquivos estáticos em relação à pasta do módulo.
PASTA_ESTATICOS = Path(__file__).resolve().parent / "estaticos"
# Cria a instância que reúne as rotas e gera automaticamente a documentação OpenAPI.
aplicativo = FastAPI(
    title="Sistema de Gestão de Eventos e Ingressos - Laboratório UC 11",
    description="Aplicação didática para testes manuais, automatizados, integração, homologação e documentação.",
    version=VERSAO_APLICATIVO
)
# Disponibiliza os arquivos HTML, CSS e JavaScript na URL de recursos estáticos.
aplicativo.mount("/estaticos", StaticFiles(directory=str(PASTA_ESTATICOS)), name="estaticos")

def agora_iso():
    """Gera uma data e hora em UTC, em formato padronizado para armazenamento e auditoria."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def linha_para_dicionario(linha):
    """Converte uma linha do SQLite em dicionário serializável como JSON; preserva None quando não há linha."""
    return dict(linha) if linha is not None else None

def registrar_auditoria(conexao, responsavel, perfil, acao, entidade, id_entidade=None, detalhes=""):
    """Insere um registro da operação usando a mesma conexão da transação que a originou."""
    conexao.execute(
        """INSERT INTO registros_auditoria (responsavel,perfil,acao,entidade,id_entidade,detalhes,criado_em)
        VALUES (?,?,?,?,?,?,?)""",
        (responsavel, perfil, acao, entidade, id_entidade, detalhes, agora_iso())
    )

def exigir_perfis(*permitidos):
    """Cria uma dependência do FastAPI que aceita somente os perfis indicados para uma rota."""
    def dependencia(x_perfil: str = Header(default=""), x_usuario: str = Header(default="aluno")):
        """Lê os cabeçalhos X-Perfil e X-Usuario e verifica a permissão simulada. Não autentica pessoas reais."""
        # Normaliza o perfil antes de compará-lo à lista de permissões.
        perfil = x_perfil.strip().lower()
        # HTTP 403 indica que o perfil informado não tem autorização para a operação.
        if perfil not in permitidos:
            raise HTTPException(status_code=403, detail="Perfil sem permissão para esta operação.")
        return {"perfil": perfil, "usuario": x_usuario.strip() or "aluno"}
    return dependencia

def validar_regras_evento(dados):
    """Aplica verificações de preço, data e capacidade além da validação de formato do Pydantic."""
    # A validação de negócio recebe o modo definido na configuração do laboratório.
    if not preco_valido(dados["preco_unitario_centavos"], MODO_DESAFIO):
        raise HTTPException(status_code=422, detail="Preço do evento fora da regra permitida.")
    # Converte o texto em objeto date para comparar as datas.
    data_evento = date.fromisoformat(str(dados["data_evento"]))
    if data_evento < date.today() and not permite_evento_passado(MODO_DESAFIO):
        raise HTTPException(status_code=422, detail="A data do evento deve ser futura.")
    if dados["capacidade"] < 1:
        raise HTTPException(status_code=422, detail="A capacidade deve ser positiva.")

@aplicativo.on_event("startup")
def inicializar():
    """Prepara a estrutura do banco quando o servidor FastAPI é iniciado."""
    inicializar_banco()

@aplicativo.get("/", include_in_schema=False)
def pagina_inicial():
    """Entrega o arquivo HTML da interface ao navegador."""
    return FileResponse(PASTA_ESTATICOS / "index.html")

@aplicativo.get("/saude", tags=["Sistema"])
def saude():
    """Retorna a situação do servidor e a versão para verificações iniciais de disponibilidade."""
    return {"situacao": "ok", "aplicacao": "Sistema de Gestão de Eventos e Ingressos", "versao": VERSAO_APLICATIVO}

@aplicativo.get("/api/eventos", tags=["Eventos"])
def listar_eventos(pesquisa: Optional[str] = None, situacao: Optional[str] = None, categoria: Optional[str] = None):
    """Consulta eventos e aplica filtros opcionais por texto, situação e categoria."""
    # WHERE 1=1 facilita acrescentar condições opcionais de pesquisa.
    sql = "SELECT * FROM eventos WHERE 1=1"
    # Armazena os valores separadamente da consulta para que sejam vinculados aos marcadores ?.
    parametros = []
    # Aplica pesquisa textual apenas quando foi informada pelo usuário.
    if pesquisa:
        sql += " AND (LOWER(titulo) LIKE ? OR LOWER(descricao) LIKE ?)"
        termo = f"%{pesquisa.lower()}%"
        parametros.extend([termo, termo])
    # Inclui um filtro pela situação do registro, quando solicitado.
    if situacao:
        sql += " AND situacao = ?"
        parametros.append(situacao.upper())
    # Inclui um filtro pela categoria do evento, quando solicitado.
    if categoria:
        sql += " AND LOWER(categoria) = ?"
        parametros.append(categoria.lower())
    sql += " ORDER BY data_evento, id"
    with conectar() as conexao:
        resultado = []
        for linha in conexao.execute(sql, parametros).fetchall():
            item = linha_para_dicionario(linha)
            # Calcula as vagas disponíveis com base na capacidade e nas vendas registradas.
            item["disponiveis"] = item["capacidade"] - item["vendidos"]
            resultado.append(item)
        return resultado

@aplicativo.get("/api/eventos/{id_evento}", tags=["Eventos"])
def consultar_evento(id_evento: int):
    """Recupera um evento pelo identificador ou devolve HTTP 404 caso não exista."""
    with conectar() as conexao:
        linha = conexao.execute("SELECT * FROM eventos WHERE id=?", (id_evento,)).fetchone()
        if not linha:
            raise HTTPException(status_code=404, detail="Evento não encontrado.")
        item = linha_para_dicionario(linha)
        # Calcula as vagas disponíveis com base na capacidade e nas vendas registradas.
        item["disponiveis"] = item["capacidade"] - item["vendidos"]
        return item

@aplicativo.post("/api/eventos", tags=["Eventos"])
def cadastrar_evento(requisicao: CriacaoEvento, responsavel=Depends(exigir_perfis("administrador"))):
    """Valida e grava um novo evento, registra a auditoria e retorna os dados inseridos."""
    # Converte o modelo Pydantic em dicionário após a validação estrutural.
    dados = requisicao.model_dump()
    # Aplica as regras de negócio antes de inserir o registro.
    validar_regras_evento(dados)
    with conectar() as conexao:
        cursor = conexao.execute(
            """INSERT INTO eventos
            (titulo,categoria,descricao,data_evento,local,capacidade,vendidos,preco_unitario_centavos,situacao,criado_em)
            VALUES (?,?,?,?,?,?,0,?,?,?)""",
            (dados["titulo"],dados["categoria"],dados["descricao"],dados["data_evento"].isoformat(),
             dados["local"],dados["capacidade"],dados["preco_unitario_centavos"],dados["situacao"],agora_iso())
        )
        # Obtém o identificador atribuído pelo SQLite à linha recém-inserida.
        id_evento = cursor.lastrowid
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CADASTRAR","evento",id_evento,dados["titulo"])
        return linha_para_dicionario(conexao.execute("SELECT * FROM eventos WHERE id=?",(id_evento,)).fetchone())

@aplicativo.patch("/api/eventos/{id_evento}", tags=["Eventos"])
def atualizar_evento(id_evento: int, requisicao: AtualizacaoEvento, responsavel=Depends(exigir_perfis("administrador"))):
    """Atualiza apenas os campos enviados, validando o estado completo que será persistido."""
    # Considera somente campos efetivamente enviados na requisição PATCH.
    alteracoes = requisicao.model_dump(exclude_unset=True)
    if not alteracoes:
        raise HTTPException(status_code=400, detail="Nenhum campo foi informado para atualização.")
    with conectar() as conexao:
        atual = conexao.execute("SELECT * FROM eventos WHERE id=?",(id_evento,)).fetchone()
        if not atual:
            raise HTTPException(status_code=404, detail="Evento não encontrado.")
        # Combina o registro atual e os novos valores para validar o estado final.
        dados_completos = dict(atual)
        for chave,valor in alteracoes.items():
            dados_completos[chave] = valor.isoformat() if hasattr(valor,"isoformat") else valor
        validar_regras_evento(dados_completos)
        if dados_completos["capacidade"] < dados_completos["vendidos"]:
            raise HTTPException(status_code=409, detail="A capacidade não pode ser menor que a quantidade já vendida.")
        # Monta a lista de colunas a atualizar a partir dos campos definidos no modelo. Os valores permanecem parametrizados.
        atribuicoes = ", ".join(f"{chave}=?" for chave in alteracoes)
        valores = [dados_completos[chave] for chave in alteracoes]
        conexao.execute(f"UPDATE eventos SET {atribuicoes} WHERE id=?",(*valores,id_evento))
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"ATUALIZAR","evento",id_evento,json.dumps(alteracoes,default=str,ensure_ascii=False))
        return linha_para_dicionario(conexao.execute("SELECT * FROM eventos WHERE id=?",(id_evento,)).fetchone())

@aplicativo.delete("/api/eventos/{id_evento}", tags=["Eventos"])
def cancelar_evento(id_evento: int, responsavel=Depends(exigir_perfis("administrador"))):
    """Realiza o cancelamento lógico: altera a situação sem excluir a linha do banco."""
    with conectar() as conexao:
        linha = conexao.execute("SELECT * FROM eventos WHERE id=?",(id_evento,)).fetchone()
        if not linha:
            raise HTTPException(status_code=404, detail="Evento não encontrado.")
        conexao.execute("UPDATE eventos SET situacao='CANCELADO' WHERE id=?",(id_evento,))
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CANCELAR","evento",id_evento,"Cancelamento lógico do evento.")
        return {"mensagem":"Evento cancelado.","id_evento":id_evento}

@aplicativo.get("/api/participantes", tags=["Participantes"])
def listar_participantes(pesquisa: Optional[str]=None, responsavel=Depends(exigir_perfis("administrador","operador"))):
    """Lista participantes por nome ou e-mail, com pesquisa opcional."""
    with conectar() as conexao:
        # Aplica pesquisa textual apenas quando foi informada pelo usuário.
        if pesquisa:
            termo=f"%{pesquisa.lower()}%"
            linhas=conexao.execute("SELECT * FROM participantes WHERE LOWER(nome) LIKE ? OR LOWER(email) LIKE ? ORDER BY nome",(termo,termo)).fetchall()
        else:
            linhas=conexao.execute("SELECT * FROM participantes ORDER BY nome").fetchall()
        return [linha_para_dicionario(linha) for linha in linhas]

@aplicativo.post("/api/participantes", tags=["Participantes"])
def cadastrar_participante(requisicao: CriacaoParticipante, responsavel=Depends(exigir_perfis("administrador","operador"))):
    """Verifica o formato e a duplicidade do e-mail antes de gravar o participante."""
    # Converte o modelo Pydantic em dicionário após a validação estrutural.
    dados=requisicao.model_dump()
    # Usa uma expressão regular simples para verificar a estrutura do endereço de e-mail.
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",dados["email"]):
        raise HTTPException(status_code=422,detail="E-mail em formato inválido.")
    with conectar() as conexao:
        # Consulta a existência do e-mail, independentemente de maiúsculas/minúsculas.
        existente=conexao.execute("SELECT id FROM participantes WHERE LOWER(email)=LOWER(?)",(dados["email"],)).fetchone()
        if existente:
            raise HTTPException(status_code=409,detail="Já existe participante com este e-mail.")
        cursor=conexao.execute("INSERT INTO participantes (nome,email,telefone,criado_em) VALUES (?,?,?,?)",
                         (dados["nome"],dados["email"].lower(),dados["telefone"],agora_iso()))
        id_participante=cursor.lastrowid
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CADASTRAR","participante",id_participante,dados["email"])
        return linha_para_dicionario(conexao.execute("SELECT * FROM participantes WHERE id=?",(id_participante,)).fetchone())

@aplicativo.get("/api/cupons", tags=["Cupons"])
def listar_cupons(responsavel=Depends(exigir_perfis("administrador"))):
    """Retorna os cupons de desconto ordenados pelo código."""
    with conectar() as conexao:
        return [linha_para_dicionario(linha) for linha in conexao.execute("SELECT * FROM cupons ORDER BY codigo").fetchall()]

@aplicativo.post("/api/cupons", tags=["Cupons"])
def cadastrar_cupom(requisicao: CriacaoCupom, responsavel=Depends(exigir_perfis("administrador"))):
    """Valida o código e os dados do desconto antes de cadastrar um cupom."""
    # Converte o modelo Pydantic em dicionário após a validação estrutural.
    dados=requisicao.model_dump()
    # Padroniza o código do cupom em letras maiúsculas.
    dados["codigo"]=dados["codigo"].upper()
    # Verifica a restrição específica dos cupons percentuais.
    if dados["tipo_desconto"]=="PERCENTUAL" and dados["valor"]>90:
        raise HTTPException(status_code=422,detail="O percentual máximo permitido é 90.")
    with conectar() as conexao:
        if conexao.execute("SELECT id FROM cupons WHERE codigo=?",(dados["codigo"],)).fetchone():
            raise HTTPException(status_code=409,detail="Código de cupom já cadastrado.")
        cursor=conexao.execute("""INSERT INTO cupons
            (codigo,tipo_desconto,valor,maximo_usos,usos_realizados,validade,ativo,criado_em)
            VALUES (?,?,?,?,0,?,?,?)""",
            (dados["codigo"],dados["tipo_desconto"],dados["valor"],dados["maximo_usos"],
             dados["validade"].isoformat(),int(dados["ativo"]),agora_iso()))
        id_cupom=cursor.lastrowid
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CADASTRAR","cupom",id_cupom,dados["codigo"])
        return linha_para_dicionario(conexao.execute("SELECT * FROM cupons WHERE id=?",(id_cupom,)).fetchone())

@aplicativo.get("/api/pedidos", tags=["Pedidos"])
def listar_pedidos(situacao: Optional[str]=None,id_evento: Optional[int]=None,
                responsavel=Depends(exigir_perfis("administrador","operador","auditor"))):
    """Consulta pedidos, incluindo o nome do evento e do participante por meio de junções SQL."""
    # A junção relaciona os pedidos com seus eventos e participantes pelas chaves estrangeiras.
    sql="""SELECT p.*,e.titulo AS titulo_evento,pa.nome AS nome_participante,pa.email AS email_participante
           FROM pedidos p JOIN eventos e ON e.id=p.id_evento JOIN participantes pa ON pa.id=p.id_participante WHERE 1=1"""
    # Armazena os valores separadamente da consulta para que sejam vinculados aos marcadores ?.
    parametros=[]
    # Inclui um filtro pela situação do registro, quando solicitado.
    if situacao:
        sql+=" AND p.situacao=?"
        parametros.append(situacao.upper())
    # Restringe o resultado aos pedidos vinculados ao evento informado.
    if id_evento:
        sql+=" AND p.id_evento=?"
        parametros.append(id_evento)
    sql+=" ORDER BY p.id DESC"
    with conectar() as conexao:
        return [linha_para_dicionario(linha) for linha in conexao.execute(sql,parametros).fetchall()]

@aplicativo.get("/api/pedidos/{id_pedido}", tags=["Pedidos"])
def consultar_pedido(id_pedido: int, responsavel=Depends(exigir_perfis("administrador","operador","auditor"))):
    """Recupera um pedido individual com as informações relacionadas."""
    with conectar() as conexao:
        linha=conexao.execute("""SELECT p.*,e.titulo AS titulo_evento,pa.nome AS nome_participante,pa.email AS email_participante
            FROM pedidos p JOIN eventos e ON e.id=p.id_evento JOIN participantes pa ON pa.id=p.id_participante
            WHERE p.id=?""",(id_pedido,)).fetchone()
        if not linha:
            raise HTTPException(status_code=404,detail="Pedido não encontrado.")
        return linha_para_dicionario(linha)

@aplicativo.post("/api/pedidos", tags=["Pedidos"])
def registrar_pedido(requisicao: CriacaoPedido, responsavel=Depends(exigir_perfis("administrador","operador"))):
    """Coordena validações, desconto, registro do pedido, atualização de vagas e auditoria."""
    # Converte o modelo Pydantic em dicionário após a validação estrutural.
    dados=requisicao.model_dump()
    # Aplica a regra da quantidade antes de iniciar a gravação.
    if not quantidade_valida(dados["quantidade"],MODO_DESAFIO):
        raise HTTPException(status_code=422,detail="Quantidade fora da regra permitida.")
    with conectar() as conexao:
        # Inicia uma transação de escrita antes de consultar e modificar os registros relacionados.
        conexao.execute("BEGIN IMMEDIATE")
        # Consulta o evento que receberá a venda e confirma se está cadastrado.
        evento=conexao.execute("SELECT * FROM eventos WHERE id=?",(dados["id_evento"],)).fetchone()
        if not evento:
            raise HTTPException(status_code=404,detail="Evento não encontrado.")
        # Confirma a existência do participante associado ao pedido.
        participante=conexao.execute("SELECT * FROM participantes WHERE id=?",(dados["id_participante"],)).fetchone()
        if not participante:
            raise HTTPException(status_code=404,detail="Participante não encontrado.")
        # Verifica a disponibilidade do evento para venda de ingressos.
        if evento["situacao"]!="PUBLICADO":
            raise HTTPException(status_code=409,detail="O evento não está disponível para venda.")
        # A validação de negócio recebe o modo definido na configuração do laboratório.
        if not preco_valido(evento["preco_unitario_centavos"],MODO_DESAFIO):
            raise HTTPException(status_code=422,detail="Preço do evento fora da regra permitida.")
        # Compara a quantidade solicitada com a capacidade e as vendas do evento.
        if excede_capacidade(evento["vendidos"],dados["quantidade"],evento["capacidade"],MODO_DESAFIO):
            raise HTTPException(status_code=409,detail="Capacidade disponível insuficiente.")
        # Multiplica preço unitário e quantidade; o cálculo é feito em centavos.
        subtotal=evento["preco_unitario_centavos"]*dados["quantidade"]
        desconto=0
        codigo_cupom=None
        # Somente pedidos com cupom passam pelas verificações de desconto.
        if dados.get("codigo_cupom"):
            codigo_cupom=dados["codigo_cupom"].strip().upper()
            # Localiza o cupom pelo código normalizado.
            cupom=conexao.execute("SELECT * FROM cupons WHERE codigo=?",(codigo_cupom,)).fetchone()
            if not cupom:
                raise HTTPException(status_code=404,detail="Cupom não encontrado.")
            # Confere se o cupom está ativo.
            if not cupom["ativo"]:
                raise HTTPException(status_code=409,detail="Cupom inativo.")
            # Compara a validade do cupom com a data atual.
            if date.fromisoformat(cupom["validade"])<date.today():
                raise HTTPException(status_code=409,detail="Cupom expirado.")
            # Verifica o número de utilizações registradas em relação ao máximo.
            if cupom["usos_realizados"]>=cupom["maximo_usos"]:
                raise HTTPException(status_code=409,detail="Limite de utilizações do cupom atingido.")
            # Delega o cálculo para a função isolada de regras.
            desconto=calcular_desconto(subtotal,cupom["tipo_desconto"],cupom["valor"],MODO_DESAFIO)
        # Calcula o total a pagar com base no subtotal e no desconto aplicado.
        total=subtotal-desconto
        # Persiste o pedido e os valores monetários calculados, mantendo o histórico da operação.
        cursor=conexao.execute("""INSERT INTO pedidos
            (id_evento,id_participante,quantidade,subtotal_centavos,desconto_centavos,total_centavos,codigo_cupom,
             situacao,entrada_realizada,criado_em)
            VALUES (?,?,?,?,?,?,?,'CONFIRMADO',0,?)""",
            (dados["id_evento"],dados["id_participante"],dados["quantidade"],subtotal,desconto,total,codigo_cupom,agora_iso()))
        id_pedido=cursor.lastrowid
        # Atualiza o contador de ingressos vendidos após o registro do pedido.
        conexao.execute("UPDATE eventos SET vendidos=vendidos+? WHERE id=?",(dados["quantidade"],dados["id_evento"]))
        # Consulta a regra do modo antes de atualizar o contador de utilizações.
        if codigo_cupom and deve_incrementar_uso_cupom(MODO_DESAFIO):
            conexao.execute("UPDATE cupons SET usos_realizados=usos_realizados+1 WHERE codigo=?",(codigo_cupom,))
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CADASTRAR","pedido",id_pedido,
              f"Evento {dados['id_evento']}; participante {dados['id_participante']}; quantidade {dados['quantidade']}.")
        return linha_para_dicionario(conexao.execute("SELECT * FROM pedidos WHERE id=?",(id_pedido,)).fetchone())

@aplicativo.post("/api/pedidos/{id_pedido}/cancelar", tags=["Pedidos"])
def cancelar_pedido(id_pedido: int, responsavel=Depends(exigir_perfis("administrador","operador"))):
    """Verifica se o pedido pode ser cancelado e executa a transição de estado."""
    with conectar() as conexao:
        # Inicia uma transação de escrita antes de consultar e modificar os registros relacionados.
        conexao.execute("BEGIN IMMEDIATE")
        # Consulta o pedido para verificar seu estado antes da operação.
        pedido=conexao.execute("SELECT * FROM pedidos WHERE id=?",(id_pedido,)).fetchone()
        if not pedido:
            raise HTTPException(status_code=404,detail="Pedido não encontrado.")
        # Confere se o estado atual do pedido permite a operação solicitada.
        if pedido["situacao"]!="CONFIRMADO":
            raise HTTPException(status_code=409,detail="Somente pedidos confirmados podem ser cancelados.")
        # Examina a informação de entrada já registrada para decidir como prosseguir.
        if pedido["entrada_realizada"]:
            raise HTTPException(status_code=409,detail="Não é possível cancelar pedido já utilizado no check-in.")
        # Registra a mudança de situação e o horário do cancelamento.
        conexao.execute("UPDATE pedidos SET situacao='CANCELADO',cancelado_em=? WHERE id=?",(agora_iso(),id_pedido))
        # Consulta a regra de liberação de vagas antes de alterar o contador do evento.
        if deve_liberar_vagas(MODO_DESAFIO):
            conexao.execute("UPDATE eventos SET vendidos=MAX(0,vendidos-?) WHERE id=?",(pedido["quantidade"],pedido["id_evento"]))
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"CANCELAR","pedido",id_pedido,"Cancelamento do pedido.")
        return {"mensagem":"Pedido cancelado.","id_pedido":id_pedido}

@aplicativo.post("/api/pedidos/{id_pedido}/entrada", tags=["Check-in"])
def registrar_entrada(id_pedido: int, responsavel=Depends(exigir_perfis("administrador","operador"))):
    """Registra o check-in de um pedido de acordo com seu estado e a configuração vigente."""
    with conectar() as conexao:
        # Consulta o pedido para verificar seu estado antes da operação.
        pedido=conexao.execute("SELECT * FROM pedidos WHERE id=?",(id_pedido,)).fetchone()
        if not pedido:
            raise HTTPException(status_code=404,detail="Pedido não encontrado.")
        # Confere se o estado atual do pedido permite a operação solicitada.
        if pedido["situacao"]!="CONFIRMADO":
            raise HTTPException(status_code=409,detail="Somente pedidos confirmados podem realizar check-in.")
        # Examina a informação de entrada já registrada para decidir como prosseguir.
        if pedido["entrada_realizada"] and not permite_entrada_repetida(MODO_DESAFIO):
            raise HTTPException(status_code=409,detail="Check-in já realizado para este pedido.")
        # Atualiza a marcação de entrada e a data e hora do check-in.
        conexao.execute("UPDATE pedidos SET entrada_realizada=1,entrada_em=? WHERE id=?",(agora_iso(),id_pedido))
        registrar_auditoria(conexao,responsavel["usuario"],responsavel["perfil"],"ENTRADA","pedido",id_pedido,"Check-in registrado.")
        return {"mensagem":"Check-in registrado.","id_pedido":id_pedido,"entrada_realizada":True}

@aplicativo.get("/api/relatorios/resumo", tags=["Relatórios"])
def resumo_relatorio(responsavel=Depends(exigir_perfis("administrador","auditor"))):
    """Agrega os registros do banco para apresentar indicadores de vendas e ocupação."""
    with conectar() as conexao:
        # Conta os eventos e separa os pedidos por situação.
        eventos=conexao.execute("SELECT COUNT(*) AS n FROM eventos").fetchone()["n"]
        confirmados=conexao.execute("SELECT COUNT(*) AS n FROM pedidos WHERE situacao='CONFIRMADO'").fetchone()["n"]
        cancelados=conexao.execute("SELECT COUNT(*) AS n FROM pedidos WHERE situacao='CANCELADO'").fetchone()["n"]
        # Seleciona quais pedidos entram na soma da receita de acordo com a configuração.
        if inclui_cancelados_na_receita(MODO_DESAFIO):
            receita=conexao.execute("SELECT COALESCE(SUM(total_centavos),0) AS n FROM pedidos").fetchone()["n"]
        else:
            receita=conexao.execute("SELECT COALESCE(SUM(total_centavos),0) AS n FROM pedidos WHERE situacao='CONFIRMADO'").fetchone()["n"]
        # Soma ingressos vendidos e capacidade dos eventos publicados.
        vendidos=conexao.execute("SELECT COALESCE(SUM(vendidos),0) AS n FROM eventos WHERE situacao='PUBLICADO'").fetchone()["n"]
        capacidade=conexao.execute("SELECT COALESCE(SUM(capacidade),0) AS n FROM eventos WHERE situacao='PUBLICADO'").fetchone()["n"]
        # Organiza os indicadores em JSON; evita divisão por zero quando não há capacidade publicada.
        return {"total_eventos":eventos,"pedidos_confirmados":confirmados,"pedidos_cancelados":cancelados,
                "receita_centavos":receita,"ingressos_vendidos":vendidos,"capacidade_publicada":capacidade,
                "percentual_ocupacao":round((vendidos/capacidade)*100,2) if capacidade else 0}

@aplicativo.get("/api/auditoria", tags=["Auditoria"])
def listar_auditoria(limite: int=Query(default=100,ge=1,le=500),responsavel=Depends(exigir_perfis("administrador","auditor"))):
    """Consulta as operações mais recentes, respeitando o limite solicitado."""
    with conectar() as conexao:
        # Ordena os registros do mais recente para o mais antigo e limita a quantidade retornada.
        linhas=conexao.execute("SELECT * FROM registros_auditoria ORDER BY id DESC LIMIT ?",(limite,)).fetchall()
        return [linha_para_dicionario(linha) for linha in linhas]
