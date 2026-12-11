import os
from datetime import date, datetime, time
from zoneinfo import ZoneInfo
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/blogger"]
TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"
# O runner do GitHub roda em UTC; o "dia" do blog é o de Brasília.
FUSO = ZoneInfo("America/Sao_Paulo")


def _obter_credenciais():
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(TOKEN_FILE, "w") as f:
                f.write(creds.to_json())
        else:
            raise RuntimeError(
                "Token inválido ou expirado. Execute auth_blogger.py primeiro."
            )

    return creds


def hoje_brasil() -> date:
    return datetime.now(FUSO).date()


def post_ja_publicado_hoje() -> bool:
    """Verifica se já existe um post publicado hoje no Blogger."""
    blog_id = os.getenv("BLOGGER_BLOG_ID")
    if not blog_id:
        raise ValueError("BLOGGER_BLOG_ID não definido no .env")

    creds = _obter_credenciais()
    service = build("blogger", "v3", credentials=creds)

    hoje = hoje_brasil()
    inicio = datetime.combine(hoje, time.min, FUSO).isoformat()
    fim = datetime.combine(hoje, time(23, 59, 59), FUSO).isoformat()

    resultado = service.posts().list(
        blogId=blog_id,
        startDate=inicio,
        endDate=fim,
        maxResults=1,
    ).execute()

    return len(resultado.get("items", [])) > 0


def buscar_posts_relacionados(termo: str, limite: int = 3) -> list:
    """Busca posts já publicados sobre o termo. Retorna lista de {"title", "url"}."""
    blog_id = os.getenv("BLOGGER_BLOG_ID")
    if not blog_id:
        raise ValueError("BLOGGER_BLOG_ID não definido no .env")

    creds = _obter_credenciais()
    service = build("blogger", "v3", credentials=creds)

    resultado = service.posts().search(
        blogId=blog_id,
        q=termo,
        fetchBodies=False,
        orderBy="PUBLISHED",
    ).execute()

    return [
        {"title": p["title"], "url": p["url"]}
        for p in resultado.get("items", [])[:limite]
        if p.get("title") and p.get("url")
    ]


def publicar_post(titulo: str, conteudo_html: str, labels: list = None) -> str:
    """Publica um post no Blogger e retorna a URL do post."""
    blog_id = os.getenv("BLOGGER_BLOG_ID")
    if not blog_id:
        raise ValueError("BLOGGER_BLOG_ID não definido no .env")

    creds = _obter_credenciais()
    service = build("blogger", "v3", credentials=creds)

    corpo = {
        "kind": "blogger#post",
        "title": titulo,
        "content": conteudo_html,
    }

    if labels:
        corpo["labels"] = labels

    post = service.posts().insert(blogId=blog_id, body=corpo, isDraft=False).execute()

    return post.get("url", "URL não disponível")


def listar_posts(limite: int = 5) -> list:
    """Lista os posts publicados mais recentes. Retorna lista de {"title", "url", "content", "labels"}."""
    blog_id = os.getenv("BLOGGER_BLOG_ID")
    if not blog_id:
        raise ValueError("BLOGGER_BLOG_ID não definido no .env")

    creds = _obter_credenciais()
    service = build("blogger", "v3", credentials=creds)

    resultado = service.posts().list(
        blogId=blog_id,
        maxResults=limite,
        orderBy="PUBLISHED",
        fetchBodies=True,
    ).execute()

    return [
        {
            "title": p["title"],
            "url": p.get("url", ""),
            "content": p.get("content", ""),
            "labels": p.get("labels", []),
        }
        for p in resultado.get("items", [])
    ]
