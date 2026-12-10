"""Reúne funções de regras de negócio que podem ser avaliadas isoladamente com pytest.
As funções recebem os dados por argumentos e devolvem valores sem acessar o banco.
O parâmetro modo_desafio permite executar as variações usadas no laboratório."""

def preco_valido(valor, modo_desafio=False):
    """Verifica o tipo do preço em centavos e aplica a validação do intervalo conforme o modo informado."""
    # Avalia o tipo exato e o limite inferior. Um booleano não é aceito como inteiro.
    if type(valor) is not int or valor < 1000:
        return False
    # A configuração determina o tratamento deste valor de fronteira.
    if modo_desafio and valor == 50000:
        return False
    # Retorna o resultado da comparação com a fronteira superior.
    return valor <= 50000

def quantidade_valida(valor, modo_desafio=False):
    """Valida o tipo inteiro e o intervalo de quantidade segundo o modo de execução."""
    # Verifica se a entrada possui o tipo e o mínimo previstos.
    if type(valor) is not int or valor < 1:
        return False
    # O modo seleciona o comportamento adotado para essa entrada.
    if modo_desafio and valor == 8:
        return False
    # Compara a quantidade com o limite superior.
    return valor <= 8

def excede_capacidade(vendidos, quantidade, capacidade, modo_desafio=False):
    """Compara a soma de ingressos vendidos e solicitados com a capacidade do evento."""
    # A expressão condicional seleciona o operador de comparação conforme o modo.
    return vendidos + quantidade >= capacidade if modo_desafio else vendidos + quantidade > capacidade

def calcular_desconto(subtotal_centavos, tipo_desconto, valor, modo_desafio=False):
    """Calcula o desconto em centavos de acordo com o tipo de cupom e o modo de execução."""
    # A divisão inteira mantém o cálculo em centavos e evita números de ponto flutuante.
    desconto = subtotal_centavos * valor // 100 if tipo_desconto == "PERCENTUAL" else valor
    # Seleciona o desconto calculado ou limitado ao subtotal.
    return desconto if modo_desafio else min(desconto, subtotal_centavos)

def deve_incrementar_uso_cupom(modo_desafio=False):
    """Informa se o fluxo de venda deve atualizar o contador do cupom."""
    return not modo_desafio

def deve_liberar_vagas(modo_desafio=False):
    """Informa se o cancelamento deve atualizar as vagas disponíveis."""
    return not modo_desafio

def permite_entrada_repetida(modo_desafio=False):
    """Retorna a configuração usada para avaliar uma nova entrada de um pedido já utilizado."""
    return modo_desafio

def inclui_cancelados_na_receita(modo_desafio=False):
    """Seleciona o conjunto de pedidos utilizado no cálculo da receita."""
    return modo_desafio

def permite_evento_passado(modo_desafio=False):
    """Retorna a configuração usada na verificação da data do evento."""
    return modo_desafio
