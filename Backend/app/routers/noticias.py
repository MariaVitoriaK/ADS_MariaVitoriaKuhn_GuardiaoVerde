"""Endpoints de consulta e interação com o feed de notícias."""

from pathlib import Path
from uuid import uuid4
from datetime import datetime
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.noticia import ComentarioCreate, NoticiaOut
from app.models.models import Comentario, Curtida, Foto, Noticia, Usuario
from app.core.security import get_current_active_user, get_current_admin_user

router = APIRouter(prefix="/noticias", tags=["Notícias"])
NOTICIA_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "noticias"
MAX_NOTICIA_IMAGE_SIZE = 10 * 1024 * 1024
NOTICIA_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

def serializar_noticia(noticia, total_curtidas, total_comentarios, curtida_pelo_usuario, comentarios=None):
    """Monta a representação pública da notícia e suas contagens sociais."""
    autor = noticia.autor
    return {
        "id_noticia": noticia.id_noticia,
        "id_usuario": noticia.id_usuario,
        "autor_nome": noticia.autor_nome or (autor.nome if autor else None),
        "autor_username": noticia.autor_username or (autor.username if autor else None),
        "titulo": noticia.titulo,
        "conteudo": noticia.conteudo,
        "imagem": noticia.imagem,
        "status": noticia.status,
        "data_publicacao": noticia.data_publicacao,
        "total_curtidas": total_curtidas,
        "total_comentarios": total_comentarios,
        "curtida_pelo_usuario": curtida_pelo_usuario,
        "comentarios": comentarios or [],
    }

@router.get("/", response_model=list[NoticiaOut])
def listar_noticias(
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    """Consulta o feed e calcula curtidas, comentários e interação do usuário."""
    curtidas = (
        db.query(Curtida.id_noticia, func.count(Curtida.id_curtida).label("total"))
        .group_by(Curtida.id_noticia)
        .subquery()
    )
    comentarios = (
        db.query(Comentario.id_noticia, func.count(Comentario.id_comentario).label("total"))
        .filter(or_(Comentario.status != "excluido", Comentario.status.is_(None)))
        .group_by(Comentario.id_noticia)
        .subquery()
    )
    noticias = (
        db.query(
            Noticia,
            func.coalesce(curtidas.c.total, 0),
            func.coalesce(comentarios.c.total, 0),
        )
        .outerjoin(curtidas, curtidas.c.id_noticia == Noticia.id_noticia)
        .outerjoin(comentarios, comentarios.c.id_noticia == Noticia.id_noticia)
        .filter(Noticia.status == "publicada")
        .order_by(Noticia.data_publicacao.desc())
        .all()
    )
    noticias_curtidas = {
        id_noticia
        for (id_noticia,) in db.query(Curtida.id_noticia)
        .filter(Curtida.id_usuario == user.id_usuario)
        .all()
    }
    return [
        serializar_noticia(
            noticia,
            total_curtidas,
            total_comentarios,
            noticia.id_noticia in noticias_curtidas,
        )
        for noticia, total_curtidas, total_comentarios in noticias
    ]

@router.get("/{id_noticia}", response_model=NoticiaOut)
def obter_noticia(
    id_noticia: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    """Busca uma notícia pelo ID e inclui todos os comentários visíveis."""
    noticia = db.query(Noticia).filter(
        Noticia.id_noticia == id_noticia,
        Noticia.status == "publicada",
    ).first()
    if noticia is None:
        raise HTTPException(status_code=404, detail="Notícia não encontrada.")

    comentarios = (
        db.query(Comentario, Usuario)
        .outerjoin(Usuario, Usuario.id_usuario == Comentario.id_usuario)
        .filter(
            Comentario.id_noticia == id_noticia,
            or_(Comentario.status != "excluido", Comentario.status.is_(None)),
        )
        .order_by(Comentario.data_comentario.asc())
        .all()
    )
    comentarios_serializados = [
        {
            "id_comentario": comentario.id_comentario,
            "id_usuario": comentario.id_usuario,
            "nome_usuario": comentario.nome_usuario_autor or (autor.nome if autor else "Usuário"),
            "username_usuario": comentario.username_usuario_autor or (autor.username if autor else "usuario-removido"),
            "foto_perfil": autor.foto_perfil if autor else None,
            "texto": comentario.texto,
            "data_comentario": comentario.data_comentario,
        }
        for comentario, autor in comentarios
    ]
    total_curtidas = db.query(Curtida).filter(Curtida.id_noticia == id_noticia).count()
    total_comentarios = len(comentarios_serializados)
    curtida_pelo_usuario = db.query(Curtida).filter_by(
        id_noticia=id_noticia,
        id_usuario=user.id_usuario,
    ).first() is not None
    return serializar_noticia(
        noticia,
        total_curtidas,
        total_comentarios,
        curtida_pelo_usuario,
        comentarios_serializados,
    )

@router.post("/", response_model=NoticiaOut)
async def criar_noticia(
    titulo: str = Form(...),
    conteudo: str = Form(...),
    status: str = Form("publicada"),
    imagem: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin_user),
):
    """Permite que um administrador publique notícia com imagem opcional."""
    titulo = titulo.strip()
    conteudo = conteudo.strip()
    if not titulo:
        raise HTTPException(status_code=422, detail="O título da notícia é obrigatório.")
    if not conteudo:
        raise HTTPException(status_code=422, detail="O conteúdo da notícia é obrigatório.")

    conteudo_imagem = None
    extensao = None
    if imagem is not None:
        extensao = NOTICIA_IMAGE_TYPES.get(imagem.content_type or "")
        if extensao is None:
            raise HTTPException(status_code=415, detail="Formato de imagem não suportado.")
        conteudo_imagem = await imagem.read(MAX_NOTICIA_IMAGE_SIZE + 1)
        if not conteudo_imagem:
            raise HTTPException(status_code=400, detail="O arquivo enviado está vazio.")
        if len(conteudo_imagem) > MAX_NOTICIA_IMAGE_SIZE:
            raise HTTPException(status_code=413, detail="A imagem deve ter no máximo 10 MB.")

    nova_noticia = Noticia(
        titulo=titulo,
        conteudo=conteudo,
        imagem=None,
        status=status,
        id_usuario=admin.id_usuario,
        autor_nome=admin.nome,
        autor_username=admin.username,
        data_publicacao=datetime.utcnow(),
    )
    db.add(nova_noticia)
    db.commit()
    db.refresh(nova_noticia)

    if conteudo_imagem is not None:
        NOTICIA_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        nome_arquivo = f"{uuid4().hex}{extensao}"
        caminho_arquivo = NOTICIA_UPLOAD_DIR / nome_arquivo
        caminho_arquivo.write_bytes(conteudo_imagem)

        url_imagem = f"/uploads/noticias/{nome_arquivo}"
        nova_noticia.imagem = url_imagem
        db.add(nova_noticia)
        db.add(Foto(
            id_noticia=nova_noticia.id_noticia,
            url_foto=url_imagem,
            data_upload=datetime.utcnow(),
            descricao=f"Imagem da notícia: {nova_noticia.titulo}",
        ))
        db.commit()
        db.refresh(nova_noticia)

    return serializar_noticia(nova_noticia, 0, 0, False)

@router.post("/{id_noticia}/curtir")
def curtir_noticia(
    id_noticia: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    """Alterna a curtida: adiciona se não existir e remove se já estiver presente."""
    noticia = db.query(Noticia).filter(
        Noticia.id_noticia == id_noticia,
        Noticia.status == "publicada",
    ).first()
    if noticia is None:
        raise HTTPException(status_code=404, detail="Notícia não encontrada.")

    curtida_existente = db.query(Curtida).filter_by(id_noticia=id_noticia, id_usuario=user.id_usuario).first()
    if curtida_existente:
        db.delete(curtida_existente)
        curtida_pelo_usuario = False
    else:
        nova_curtida = Curtida(
            id_noticia=id_noticia,
            id_usuario=user.id_usuario,
            data_curtida=datetime.utcnow(),
        )
        db.add(nova_curtida)
        curtida_pelo_usuario = True
    db.commit()
    total_curtidas = db.query(Curtida).filter(Curtida.id_noticia == id_noticia).count()
    return {
        "curtida_pelo_usuario": curtida_pelo_usuario,
        "total_curtidas": total_curtidas,
    }

@router.post("/{id_noticia}/comentarios", response_model=NoticiaOut)
def comentar_noticia(
    id_noticia: int,
    dados: ComentarioCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    """Valida a notícia, cria o comentário publicado pelo usuário e devolve a notícia atualizada."""
    noticia = db.query(Noticia).filter(
        Noticia.id_noticia == id_noticia,
        Noticia.status == "publicada",
    ).first()
    if noticia is None:
        raise HTTPException(status_code=404, detail="Notícia não encontrada.")

    texto = dados.texto.strip()
    if not texto:
        raise HTTPException(status_code=422, detail="O comentário não pode estar vazio.")

    comentario = Comentario(
        id_noticia=id_noticia,
        id_usuario=user.id_usuario,
        nome_usuario_autor=user.nome,
        username_usuario_autor=user.username,
        texto=texto,
        data_comentario=datetime.utcnow(),
        status="publicado",
    )
    db.add(comentario)
    db.commit()
    return obter_noticia(id_noticia, db, user)