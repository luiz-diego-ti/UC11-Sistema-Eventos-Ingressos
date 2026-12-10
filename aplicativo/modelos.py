"""Define os modelos Pydantic usados para validar os corpos JSON recebidos pela API.
Os nomes dos campos correspondem ao contrato publicado no Swagger."""

from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

# Literal restringe o campo aos valores definidos neste conjunto.
SituacaoEvento = Literal["RASCUNHO", "PUBLICADO", "CANCELADO"]

class CriacaoEvento(BaseModel):
    """Campos e restrições de formato para cadastrar um evento."""
    # Remove espaços externos de campos de texto antes de validá-los.
    model_config = ConfigDict(str_strip_whitespace=True)
    titulo: str = Field(min_length=3, max_length=100)
    categoria: str = Field(min_length=2, max_length=50)
    descricao: str = Field(default="", max_length=500)
    data_evento: date
    local: str = Field(min_length=2, max_length=120)
    capacidade: int = Field(ge=1, le=5000)
    # O modelo verifica tipo e faixa estrutural; as regras de preço são aplicadas em regras.py.
    preco_unitario_centavos: int = Field(ge=0, le=1000000)
    situacao: SituacaoEvento = "RASCUNHO"

class AtualizacaoEvento(BaseModel):
    """Campos opcionais utilizados para a atualização parcial de um evento via PATCH."""
    # Remove espaços externos de campos de texto antes de validá-los.
    model_config = ConfigDict(str_strip_whitespace=True)
    titulo: str | None = Field(default=None, min_length=3, max_length=100)
    categoria: str | None = Field(default=None, min_length=2, max_length=50)
    descricao: str | None = Field(default=None, max_length=500)
    data_evento: date | None = None
    local: str | None = Field(default=None, min_length=2, max_length=120)
    capacidade: int | None = Field(default=None, ge=1, le=5000)
    preco_unitario_centavos: int | None = Field(default=None, ge=0, le=1000000)
    situacao: SituacaoEvento | None = None

class CriacaoParticipante(BaseModel):
    """Dados de identificação e contato exigidos no cadastro de participantes."""
    # Remove espaços externos de campos de texto antes de validá-los.
    model_config = ConfigDict(str_strip_whitespace=True)
    nome: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=6, max_length=150)
    telefone: str = Field(default="", max_length=30)

class CriacaoCupom(BaseModel):
    """Dados necessários para cadastrar cupons percentuais ou de valor fixo."""
    # Remove espaços externos de campos de texto antes de validá-los.
    model_config = ConfigDict(str_strip_whitespace=True)
    codigo: str = Field(min_length=3, max_length=30)
    tipo_desconto: Literal["PERCENTUAL", "FIXO"]
    valor: int = Field(gt=0)
    maximo_usos: int = Field(ge=1, le=10000)
    validade: date
    ativo: bool = True

class CriacaoPedido(BaseModel):
    """Identifica o evento, o participante, a quantidade solicitada e o cupom opcional."""
    id_evento: int = Field(gt=0)
    id_participante: int = Field(gt=0)
    # ge e le representam limites inclusivos no modelo Pydantic.
    quantidade: int = Field(ge=1, le=8)
    # O cupom é opcional; None representa a ausência desse dado.
    codigo_cupom: str | None = Field(default=None, max_length=30)
