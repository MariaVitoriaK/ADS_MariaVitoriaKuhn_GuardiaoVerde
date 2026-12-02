"""Endpoints do ciclo de vida das denúncias e de suas mudanças de status."""

import base64
import binascii
import hashlib
import re
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_active_user, get_current_admin_user
from app.database import get_db
from app.models.models import Denuncia, Foto, HistoricoDenuncia, Usuario
from app.services.email_service import send_email_verification_email, send_report_status_email

router = APIRouter(prefix="/denuncias", tags=["Denúncias"])
DENUNCIA_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "denuncias"
MAX_FOTOS_DENUNCIA = 5
MAX_TAMANHO_FOTO = 5 * 1024 * 1024
MAX_TAMANHO_FOTOS = 15 * 1024 * 1024
FORMATOS_FOTO = {
    "image/jpeg": (".jpg", lambda conteudo: conteudo.startswith(b"\xff\xd8\xff")),
    "image/png": (".png", lambda conteudo: conteudo.startswith(b"\x89PNG\r\n\x1a\n")),
    "image/webp": (".webp", lambda conteudo: conteudo.startswith(b"RIFF") and conteudo[8:12] == b"WEBP"),
    "image/gif": (".gif", lambda conteudo: conteudo.startswith((b"GIF87a", b"GIF89a"))),
}


def decodificar_fotos(fotos: object) -> list[tuple[bytes, str]]:
    """Valida Data URLs e decodifica imagens dentro dos limites aceitos."""
    if fotos is None:
        return []
    if not isinstance(fotos, list) or len(fotos) > MAX_FOTOS_DENUNCIA:
        raise HTTPException(status_code=422, detail="Envie no máximo cinco fotos por denúncia.")

    decodificadas = []
    tamanho_total = 0
    for foto in fotos:
        if not isinstance(foto, str):
            raise HTTPException(status_code=422, detail="Uma das fotos enviadas é inválida.")
        correspondencia = re.fullmatch(
            r"data:(image/(?:jpeg|png|webp|gif));base64,([A-Za-z0-9+/]+={0,2})",
            foto,
        )
        if correspondencia is None:
            raise HTTPException(status_code=422, detail="Formato de foto não suportado.")
        tipo_mime, dados_base64 = correspondencia.groups()
        try:
            conteudo = base64.b64decode(dados_base64, validate=True)
        except (binascii.Error, ValueError) as error:
            raise HTTPException(status_code=422, detail="Uma das fotos está corrompida.") from error

        extensao, validar_assinatura = FORMATOS_FOTO[tipo_mime]
        if not conteudo or len(conteudo) > MAX_TAMANHO_FOTO or not validar_assinatura(conteudo):
            raise HTTPException(status_code=422, detail="Uma das fotos é inválida ou excede 5 MB.")
        tamanho_total += len(conteudo)
        if tamanho_total > MAX_TAMANHO_FOTOS:
            raise HTTPException(status_code=422, detail="O tamanho total das fotos excede 15 MB.")
        decodificadas.append((conteudo, extensao))
    return decodificadas


def salvar_fotos_denuncia(
    db: Session,
    denuncia: Denuncia,
    fotos: list[tuple[bytes, str]],
) -> list[Path]:
    """Grava imagens novas e cria seus registros sem repetir o mesmo conteúdo."""
    checksums_existentes = {foto.checksum for foto in denuncia.fotos if foto.checksum}
    arquivos_criados = []
    for conteudo, extensao in fotos:
        checksum = hashlib.sha256(conteudo).hexdigest()
        if checksum in checksums_existentes:
            continue

        DENUNCIA_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        nome_arquivo = f"{uuid4().hex}{extensao}"
        caminho_arquivo = DENUNCIA_UPLOAD_DIR / nome_arquivo
        caminho_arquivo.write_bytes(conteudo)
        arquivos_criados.append(caminho_arquivo)
        db.add(Foto(
            id_denuncia=denuncia.id_denuncia,
            url_foto=f"/uploads/denuncias/{nome_arquivo}",
            checksum=checksum,
            data_upload=datetime.utcnow(),
            descricao=f"Foto da denúncia: {denuncia.titulo}",
        ))
        checksums_existentes.add(checksum)
    return arquivos_criados


def validar_status_denuncia(status: str) -> str:
    """Normaliza e valida os status permitidos pela regra de negócio."""
    status_normalizado = (status or "").strip().lower()
    valores_validos = {"pendente", "aceita", "em_andamento", "resolvida", "recusada"}
    if status_normalizado not in valores_validos:
        raise HTTPException(status_code=400, detail="Status da denúncia inválido.")
    return status_normalizado


def serializar_historico(historico: HistoricoDenuncia) -> dict:
    """Converte o histórico SQLAlchemy em um objeto JSON da API."""
    return {
        "id_historico": historico.id_historico,
        "id_denuncia": historico.id_denuncia,
        "id_usuario": historico.id_usuario,
        "status_anterior": historico.status_anterior,
        "novo_status": historico.novo_status,
        "observacao": historico.observacao,
        "nome_admin": historico.nome_admin,
        "username_admin": historico.username_admin,
        "data_alteracao": historico.data_alteracao,
    }


def serializar_denuncia(denuncia: Denuncia) -> dict:
    """Converte a denúncia em JSON e inclui o histórico completo de decisões."""
    historico = (
        list(
            map(
                serializar_historico,
                denuncia.historico if hasattr(denuncia, "historico") else [],
            )
        )
        if hasattr(denuncia, "historico")
        else []
    )
    return {
        "id_denuncia": denuncia.id_denuncia,
        "id_usuario": denuncia.id_usuario,
        "id_cliente": denuncia.id_cliente,
        "titulo": denuncia.titulo,
        "descricao": denuncia.descricao,
        "categoria": denuncia.categoria,
        "localizacao": denuncia.localizacao,
        "cidade": denuncia.cidade,
        "estado": denuncia.estado,
        "latitude": str(denuncia.latitude) if denuncia.latitude is not None else "",
        "longitude": str(denuncia.longitude) if denuncia.longitude is not None else "",
        "data_ocorrencia": denuncia.data_ocorrencia.isoformat() if denuncia.data_ocorrencia else None,
        "gravidade": denuncia.gravidade,
        "status": (denuncia.status or "pendente").strip().lower(),
        "data_registro": denuncia.data_registro,
        "historico": historico,
        "fotos": [foto.url_foto for foto in denuncia.fotos],
    }


@router.get("/", status_code=status.HTTP_200_OK)
def listar_denuncias(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_user),
):
    """Lista pública das denúncias existentes para consulta comunitária."""
    denuncias = db.query(Denuncia).order_by(Denuncia.data_registro.desc()).all()
    return [serializar_denuncia(denuncia) for denuncia in denuncias]


@router.get("/me", status_code=status.HTTP_200_OK)
def listar_minhas_denuncias(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_user),
):
    """Restringe a consulta às denúncias pertencentes ao usuário autenticado."""
    denuncias = (
        db.query(Denuncia)
        .filter(Denuncia.id_usuario == current_user.id_usuario)
        .order_by(Denuncia.data_registro.desc())
        .all()
    )
    return [serializar_denuncia(denuncia) for denuncia in denuncias]


@router.post("/", status_code=status.HTTP_201_CREATED)
def criar_denuncia(
    dados: dict,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_user),
):
    """Persiste os dados da denúncia e inicia o primeiro registro no histórico."""
    titulo = (dados.get("titulo") or "").strip()
    descricao = (dados.get("descricao") or "").strip()
    categoria = (dados.get("categoria") or "Outros").strip() or "Outros"
    cidade = (dados.get("cidade") or "").strip()
    estado = (dados.get("estado") or "").strip()
    gravidade = (dados.get("gravidade") or "media").strip().lower()
    data_ocorrencia = dados.get("data_ocorrencia") or datetime.utcnow().date().isoformat()
    id_cliente = dados.get("id_cliente")

    if id_cliente is not None and (
        not isinstance(id_cliente, str)
        or re.fullmatch(r"[A-Za-z0-9_-]{1,64}", id_cliente) is None
    ):
        raise HTTPException(status_code=422, detail="Identificador da denúncia inválido.")

    if id_cliente:
        existente = db.query(Denuncia).filter_by(
            id_usuario=current_user.id_usuario,
            id_cliente=id_cliente,
        ).first()
        if existente:
            return serializar_denuncia(existente)

    if not titulo:
        raise HTTPException(status_code=400, detail="O título da denúncia é obrigatório.")
    if not descricao:
        raise HTTPException(status_code=400, detail="A descrição da denúncia é obrigatória.")

    fotos_decodificadas = decodificar_fotos(dados.get("fotos"))
    data_ocorrencia_normalizada = (
        datetime.fromisoformat(str(data_ocorrencia)).date()
        if isinstance(data_ocorrencia, str)
        else data_ocorrencia
    )

    # Registros gravados pelo frontend antigo não tinham chave de idempotência.
    # Usa os campos da denúncia para anexar fotos/migrar chave sem criar outra linha.
    if id_cliente and id_cliente.startswith("legado-"):
        denuncia_legada = (
            db.query(Denuncia)
            .filter(
                Denuncia.id_usuario == current_user.id_usuario,
                Denuncia.titulo == titulo,
                Denuncia.descricao == descricao,
                Denuncia.categoria == categoria,
                Denuncia.localizacao == (dados.get("localizacao") or "Local não informado"),
                Denuncia.cidade == (cidade or "Cidade não informada"),
                Denuncia.estado == (estado or "SP"),
                Denuncia.data_ocorrencia == data_ocorrencia_normalizada,
            )
            .order_by(Denuncia.id_denuncia.desc())
            .first()
        )
        if denuncia_legada and denuncia_legada.id_cliente in (None, id_cliente):
            arquivos_criados = []
            if denuncia_legada.id_cliente is None:
                denuncia_legada.id_cliente = id_cliente
            try:
                arquivos_criados = salvar_fotos_denuncia(db, denuncia_legada, fotos_decodificadas)
                db.commit()
            except IntegrityError:
                db.rollback()
                for caminho_arquivo in arquivos_criados:
                    caminho_arquivo.unlink(missing_ok=True)
                existente = db.query(Denuncia).filter_by(
                    id_usuario=current_user.id_usuario,
                    id_cliente=id_cliente,
                ).first()
                if existente:
                    return serializar_denuncia(existente)
                raise
            except Exception:
                db.rollback()
                for caminho_arquivo in arquivos_criados:
                    caminho_arquivo.unlink(missing_ok=True)
                raise
            db.refresh(denuncia_legada)
            return serializar_denuncia(denuncia_legada)

    nova_denuncia = Denuncia(
        id_usuario=current_user.id_usuario,
        id_cliente=id_cliente,
        titulo=titulo,
        descricao=descricao,
        categoria=categoria,
        localizacao=dados.get("localizacao") or "Local não informado",
        cidade=cidade or "Cidade não informada",
        estado=estado or "SP",
        latitude=dados.get("latitude"),
        longitude=dados.get("longitude"),
        data_ocorrencia=data_ocorrencia_normalizada,
        gravidade=gravidade,
        status="pendente",
        data_registro=datetime.utcnow(),
    )
    db.add(nova_denuncia)
    arquivos_criados: list[Path] = []
    try:
        db.flush()
        arquivos_criados = salvar_fotos_denuncia(db, nova_denuncia, fotos_decodificadas)

        db.add(HistoricoDenuncia(
            id_denuncia=nova_denuncia.id_denuncia,
            id_usuario=current_user.id_usuario,
            status_anterior="pendente",
            novo_status="pendente",
            observacao="Denúncia registrada e encaminhada para o administrador.",
            data_alteracao=datetime.utcnow(),
        ))
        db.commit()
    except IntegrityError:
        db.rollback()
        for caminho_arquivo in arquivos_criados:
            caminho_arquivo.unlink(missing_ok=True)
        if id_cliente:
            existente = db.query(Denuncia).filter_by(
                id_usuario=current_user.id_usuario,
                id_cliente=id_cliente,
            ).first()
            if existente:
                return serializar_denuncia(existente)
        raise
    except Exception:
        db.rollback()
        for caminho_arquivo in arquivos_criados:
            caminho_arquivo.unlink(missing_ok=True)
        raise

    db.refresh(nova_denuncia)
    return serializar_denuncia(nova_denuncia)


@router.post("/{id_denuncia}/status", status_code=status.HTTP_200_OK)
def alterar_status_denuncia(
    id_denuncia: int,
    novo_status: str = Query(..., alias="novo_status"),
    observacao: str = Query(default="Status atualizado pelo administrador.", alias="observacao"),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_admin_user),
):
    """Atualiza o status, registra auditoria e envia notificação ao denunciante."""
    denuncia = db.query(Denuncia).filter(Denuncia.id_denuncia == id_denuncia).first()
    if not denuncia:
        raise HTTPException(status_code=404, detail="Denúncia não encontrada.")

    status_anterior = (denuncia.status or "pendente").strip().lower()
    status_alterado = validar_status_denuncia(novo_status)

    historico = HistoricoDenuncia(
        id_denuncia=denuncia.id_denuncia,
        id_usuario=denuncia.id_usuario,
        status_anterior=status_anterior,
        novo_status=status_alterado,
        observacao=observacao or "Status atualizado pelo administrador.",
        data_alteracao=datetime.utcnow(),
        nome_admin=current_user.nome,
        username_admin=current_user.username,
    )
    db.add(historico)

    denuncia.status = status_alterado
    db.commit()
    db.refresh(denuncia)

    if background_tasks is not None and denuncia.id_usuario is not None:
        usuario = db.query(Usuario).filter(Usuario.id_usuario == denuncia.id_usuario).first()
        if usuario and usuario.email and usuario.email_verificado:
            background_tasks.add_task(
                send_report_status_email,
                usuario.email,
                denuncia.titulo or "Denúncia",
                status_alterado,
                observacao or "Status atualizado pelo administrador.",
            )
            print(f"[EMAIL] Tarefa agendada para {usuario.email} -> status da denúncia {id_denuncia} atualizado para {status_alterado}")

    return {"message": "Status atualizado com sucesso.", "status": status_alterado}


@router.post("/me/verificar-email", status_code=status.HTTP_200_OK)
def solicitar_verificacao_email(
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_user),
):
    """Gera um token temporário e agenda o e-mail de confirmação do usuário."""
    email = (current_user.email or "").strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Usuário sem e-mail cadastrado.")

    token = secrets.token_urlsafe(24)
    current_user.email_verificacao_token = token
    current_user.email_verificacao_expira_em = datetime.utcnow() + timedelta(hours=24)
    current_user.email_verificado = False
    db.commit()

    if background_tasks is not None:
        verification_link = f"http://localhost:5173/perfil?token={token}&email={email}"
        background_tasks.add_task(
            send_email_verification_email,
            email,
            verification_link,
            current_user.nome,
        )

    return {"message": "Verificação enviada com sucesso. Confira seu e-mail para confirmar."}


@router.get("/verificar-email/{token}", status_code=status.HTTP_200_OK)
def confirmar_verificacao_email(token: str, db: Session = Depends(get_db)):
    """Localiza o token, verifica sua validade e marca o e-mail como confirmado."""
    usuario = db.query(Usuario).filter(Usuario.email_verificacao_token == token).first()
    if not usuario:
        raise HTTPException(status_code=400, detail="Token inválido ou expirado.")

    if usuario.email_verificacao_expira_em and datetime.utcnow() > usuario.email_verificacao_expira_em:
        raise HTTPException(status_code=400, detail="Token expirado. Solicite uma nova verificação.")

    usuario.email_verificado = True
    usuario.email_verificacao_token = None
    usuario.email_verificacao_expira_em = None
    db.commit()
    return {"message": "E-mail verificado com sucesso.", "email_verificado": True}
