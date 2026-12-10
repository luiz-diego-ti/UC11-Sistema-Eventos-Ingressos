"""Cria os registros fictícios iniciais. Execute com python -m aplicativo.carga_inicial.
A carga não é repetida quando já existem eventos na base."""

from datetime import datetime, timezone
from aplicativo.banco import conectar, inicializar_banco

def agora():
    """Gera uma data e hora em UTC no formato ISO 8601 para os registros iniciais."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def carga_inicial():
    """Preenche as tabelas com registros relacionados para uso nos testes do laboratório."""
    # Garante que todas as tabelas estejam disponíveis antes da inserção.
    inicializar_banco()
    with conectar() as conexao:
        # Verifica se a base já está preenchida para evitar duplicação na carga inicial.
        if conexao.execute("SELECT COUNT(*) AS n FROM eventos").fetchone()["n"]:
            print("A base já possui dados. Nenhuma alteração foi realizada.")
            return
        # Cria eventos em situações diferentes, com capacidades e preços variados.
        eventos = [
            ("Festival de Tecnologia 2027","Conferência","Palestras e demonstrações de tecnologia.","2027-05-20","Centro de Convenções",100,5,5000,"PUBLICADO"),
            ("Oficina Python para Iniciantes","Oficina","Atividade prática de programação.","2027-02-10","Laboratório 2",12,4,2500,"PUBLICADO"),
            ("Mostra de Projetos","Exposição","Apresentação de projetos dos estudantes.","2027-03-15","Auditório",10,6,12000,"PUBLICADO"),
            ("Encontro de Desenvolvedores","Encontro","Discussão sobre desenvolvimento de aplicações.","2027-06-12","Sala Multiuso",80,0,15000,"RASCUNHO"),
            ("Seminário de Redes","Seminário","Atividade de redes e infraestrutura.","2027-07-03","Auditório B",50,0,8000,"CANCELADO"),
            ("Workshop de Segurança","Oficina","Práticas de segurança em aplicações.","2027-08-18","Laboratório 1",8,0,50000,"PUBLICADO"),
        ]
        # Percorre os registros da lista e insere cada linha com parâmetros SQL.
        for item in eventos:
            conexao.execute("""INSERT INTO eventos
                (titulo,categoria,descricao,data_evento,local,capacidade,vendidos,preco_unitario_centavos,situacao,criado_em)
                VALUES (?,?,?,?,?,?,?,?,?,?)""", (*item, agora()))
        # Utiliza dados fictícios; o domínio example.test é destinado a exemplos.
        participantes = [
            ("Ana Lima","ana.lima@example.test","(38) 90000-0001"),
            ("Bruno Costa","bruno.costa@example.test","(38) 90000-0002"),
            ("Carla Souza","carla.souza@example.test","(38) 90000-0003"),
            ("Diego Alves","diego.alves@example.test","(38) 90000-0004"),
            ("Elisa Martins","elisa.martins@example.test","(38) 90000-0005"),
            ("Felipe Rocha","felipe.rocha@example.test","(38) 90000-0006"),
            ("Gabriela Nunes","gabriela.nunes@example.test","(38) 90000-0007"),
        ]
        # Percorre os registros da lista e insere cada linha com parâmetros SQL.
        for item in participantes:
            conexao.execute("INSERT INTO participantes (nome,email,telefone,criado_em) VALUES (?,?,?,?)", (*item,agora()))
        # Prepara diferentes condições de validade, tipo e utilização de desconto.
        cupons = [
            ("BEMVINDO10","PERCENTUAL",10,100,2,"2027-12-31",1),
            ("FIXO15","FIXO",1500,20,0,"2027-12-31",1),
            ("LIMITADO20","PERCENTUAL",20,1,1,"2027-12-31",1),
            ("FIXO200","FIXO",20000,5,0,"2027-12-31",1),
            ("INATIVO10","PERCENTUAL",10,10,0,"2027-12-31",0),
            ("VENCIDO10","PERCENTUAL",10,10,0,"2025-12-31",1),
        ]
        # Percorre os registros da lista e insere cada linha com parâmetros SQL.
        for item in cupons:
            conexao.execute("""INSERT INTO cupons
                (codigo,tipo_desconto,valor,maximo_usos,usos_realizados,validade,ativo,criado_em)
                VALUES (?,?,?,?,?,?,?,?)""", (*item,agora()))
        # Os IDs referenciam os eventos e participantes cadastrados acima. Os valores monetários são centavos.
        pedidos = [
            (1,1,2,10000,1000,9000,"BEMVINDO10","CONFIRMADO",0,None),
            (1,2,3,15000,0,15000,None,"CONFIRMADO",1,agora()),
            (1,3,1,5000,0,5000,None,"CANCELADO",0,None),
            (2,4,4,10000,0,10000,None,"CONFIRMADO",0,None),
            (3,5,2,24000,4800,19200,"BEMVINDO10","CONFIRMADO",0,None),
            (3,6,4,48000,0,48000,None,"CONFIRMADO",0,None),
        ]
        # Percorre os registros da lista e insere cada linha com parâmetros SQL.
        for item in pedidos:
            conexao.execute("""INSERT INTO pedidos
                (id_evento,id_participante,quantidade,subtotal_centavos,desconto_centavos,total_centavos,
                 codigo_cupom,situacao,entrada_realizada,entrada_em,criado_em)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""", (*item[:9],item[9],agora()))
        # Registra a carga inicial no histórico de operações.
        conexao.execute("""INSERT INTO registros_auditoria
            (responsavel,perfil,acao,entidade,id_entidade,detalhes,criado_em)
            VALUES (?,?,?,?,?,?,?)""",
            ("sistema","sistema","CARGA_INICIAL","banco_de_dados",None,"Carga inicial de dados fictícios.",agora()))
    print("Base de treinamento criada com sucesso.")

# Executa a função apenas quando o módulo é iniciado diretamente pelo comando indicado.
if __name__ == "__main__":
    carga_inicial()
