"""Exemplos introdutórios de testes unitários com pytest.
As funções de regras são chamadas sem acessar o servidor ou o banco.
Os exemplos usam o modo de referência (modo_desafio=False, valor padrão);
para investigar a aplicação no perfil de desafios, passe esse modo explicitamente."""

# Importa o framework que descobre e executa as funções com prefixo test_.
import pytest
from aplicativo.regras import preco_valido, quantidade_valida

def test_preco_comum_e_valido():
    """Verifica um preço que pertence à classe de valores aceitos no modo de referência."""
    # Compara o resultado retornado pela função com o comportamento esperado.
    assert preco_valido(5000) is True

def test_preco_zero_e_invalido():
    """Verifica a rejeição de uma entrada fora do intervalo de preços."""
    # Compara o resultado retornado pela função com o comportamento esperado.
    assert preco_valido(0) is False

# Cada tupla fornece uma entrada e o resultado esperado para uma execução independente.
@pytest.mark.parametrize(
    "entrada, esperado",
    [(1, True), (4, True), (8, True), (0, False), (9, False), (-1, False)],
)
def test_quantidade_basica(entrada, esperado):
    """Executa a mesma verificação para várias entradas e respectivos resultados esperados."""
    # Compara o resultado retornado pela função com o comportamento esperado.
    assert quantidade_valida(entrada) is esperado
