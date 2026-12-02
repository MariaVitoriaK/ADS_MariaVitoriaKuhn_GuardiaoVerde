"""Modelos SQLAlchemy e enums que representam as entidades persistidas."""

from sqlalchemy import Boolean, Column, Index, Integer, String, Text, DateTime, Date, Numeric, ForeignKey, Enum, UniqueConstraint, func
from sqlalchemy.orm import relationship
import enum
from app.database import Base

# Enums baseados no seu diagrama (para a tabela USUARIO)
class TipoUsuario(enum.Enum):
    """Define os níveis de acesso disponíveis no sistema."""
    usuario = "usuario"
    administrador = "administrador"

class StatusUsuario(enum.Enum):
    """Representa se a conta pode acessar o sistema ou está bloqueada/inativa."""
    ativo = "ativo"
    inativo = "inativo"
    banido = "banido"

class Usuario(Base):
    """Conta do usuário, incluindo identidade, perfil e estado de segurança."""
    __tablename__ = "usuario"
    id_usuario = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    username = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    senha_hash = Column(String, nullable=False)
    foto_perfil = Column(String)
    tipo_usuario = Column(Enum(TipoUsuario), default=TipoUsuario.usuario)
    administrador_principal = Column(Boolean, default=False, nullable=False)
    status = Column(Enum(StatusUsuario), default=StatusUsuario.ativo)
    bloqueado_ate = Column(DateTime, nullable=True)
    email_verificado = Column(Boolean, default=False, nullable=False)
    email_verificacao_token = Column(String, nullable=True)
    email_verificacao_expira_em = Column(DateTime, nullable=True)
    data_cadastro = Column(DateTime)


Index("uq_usuario_username_lower", func.lower(Usuario.username), unique=True)


class Denuncia(Base):
    """Registro ambiental enviado pela comunidade com dados de localização."""
    __tablename__ = "denuncia"
    __table_args__ = (
        UniqueConstraint("id_usuario", "id_cliente", name="uq_denuncia_user_client"),
    )
    id_denuncia = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"))
    id_cliente = Column(String(64), nullable=True)
    titulo = Column(String)
    descricao = Column(Text)
    categoria = Column(String)
    localizacao = Column(String)
    cidade = Column(String)
    estado = Column(String)
    latitude = Column(Numeric)
    longitude = Column(Numeric)
    data_ocorrencia = Column(Date)
    gravidade = Column(String)
    status = Column(String)
    data_registro = Column(DateTime)
    historico = relationship(
        "HistoricoDenuncia",
        back_populates="denuncia",
        order_by="HistoricoDenuncia.data_alteracao",
    )
    fotos = relationship(
        "Foto",
        foreign_keys="Foto.id_denuncia",
        back_populates="denuncia",
        order_by="Foto.id_foto",
    )

class HistoricoDenuncia(Base):
    """Audita todas as mudanças de status realizadas em uma denúncia."""
    __tablename__ = "historico_denuncia"
    id_historico = Column(Integer, primary_key=True, index=True)
    id_denuncia = Column(Integer, ForeignKey("denuncia.id_denuncia"))
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"))
    status_anterior = Column(String)
    novo_status = Column(String)
    observacao = Column(Text)
    nome_admin = Column(String)
    username_admin = Column(String)
    data_alteracao = Column(DateTime)
    denuncia = relationship("Denuncia", back_populates="historico")

class Foto(Base):
    """Armazena metadados das imagens associadas a denúncias ou notícias."""
    __tablename__ = "foto"
    __table_args__ = (
        UniqueConstraint("id_denuncia", "checksum", name="uq_foto_report_checksum"),
    )
    id_foto = Column(Integer, primary_key=True, index=True)
    id_denuncia = Column(Integer, ForeignKey("denuncia.id_denuncia"), nullable=True)
    id_noticia = Column(Integer, ForeignKey("noticia.id_noticia"), nullable=True)
    url_foto = Column(String)
    checksum = Column(String(64), nullable=True)
    data_upload = Column(DateTime)
    descricao = Column(String)
    denuncia = relationship("Denuncia", foreign_keys=[id_denuncia], back_populates="fotos")

class Noticia(Base):
    """Publicação do feed, com autor, conteúdo e imagem opcional."""
    __tablename__ = "noticia"
    id_noticia = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"))
    autor_nome = Column(String)
    autor_username = Column(String)
    titulo = Column(String)
    conteudo = Column(Text)
    imagem = Column(String)
    data_publicacao = Column(DateTime)
    status = Column(String)
    autor = relationship("Usuario", foreign_keys=[id_usuario])

class Comentario(Base):
    """Comentário feito por um usuário em uma notícia."""
    __tablename__ = "comentario"
    id_comentario = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"))
    nome_usuario_autor = Column(String)
    username_usuario_autor = Column(String)
    id_noticia = Column(Integer, ForeignKey("noticia.id_noticia"))
    texto = Column(Text)
    data_comentario = Column(DateTime)
    status = Column(String)
    autor = relationship("Usuario", foreign_keys=[id_usuario])

class Curtida(Base):
    """Relaciona um usuário a uma notícia que ele curtiu."""
    __tablename__ = "curtida"
    id_curtida = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"))
    id_noticia = Column(Integer, ForeignKey("noticia.id_noticia"))
    data_curtida = Column(DateTime)

class ONG(Base):
    """Cadastro de organizações com área de atuação e canais de contato."""
    __tablename__ = "ong"
    id_ong = Column(Integer, primary_key=True, index=True)
    id_usuario_cadastro = Column(Integer, ForeignKey("usuario.id_usuario"))
    nome = Column(String)
    descricao = Column(Text)
    area_atuacao = Column(String)
    site = Column(String)
    link_doacao = Column(String)
    redes_sociais = Column(String)
    status = Column(String)
    data_cadastro = Column(DateTime)