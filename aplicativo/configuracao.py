"""Centraliza os caminhos, as variáveis de ambiente e a versão do aplicativo.
A configuração é lida quando o módulo é importado; reinicie o servidor para alterá-la."""

import os
from pathlib import Path

# A partir deste arquivo, localiza a pasta raiz do projeto, independentemente do diretório atual.
PASTA_BASE = Path(__file__).resolve().parent.parent
# Define um arquivo próprio para a versão em português, separado da versão anterior.
BANCO_PADRAO = PASTA_BASE / "dados" / "uc11_qa.db"
# Uma variável de ambiente permite usar outra base para testes ou homologação.
CAMINHO_BANCO = Path(os.getenv("UC11_CAMINHO_BANCO", str(BANCO_PADRAO))).expanduser()

def converter_para_booleano(valor: str) -> bool:
    """Interpreta os valores textuais de configuração que representam verdadeiro."""
    return valor.strip().lower() in {"1", "true", "yes", "sim", "on"}

# Lê a configuração do laboratório; o valor 1 ativa o perfil de desafios.
MODO_DESAFIO = converter_para_booleano(os.getenv("UC11_MODO_DESAFIO", "1"))
# Versão do contrato e do código-fonte entregue.
VERSAO_APLICATIVO = "1.1.0"
