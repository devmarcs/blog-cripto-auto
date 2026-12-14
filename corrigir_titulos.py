"""
Tira o ano 2026 dos títulos dos posts já publicados (a URL de cada post não muda).

Uso:
  python corrigir_titulos.py            → só mostra o que mudaria
  python corrigir_titulos.py --aplicar  → edita os títulos no Blogger

Pode rodar de novo sem problema: posts já corrigidos não têm mais o ano e são ignorados.
"""
import os
import re
import sys
import time
from googleapiclient.discovery import build
from blogger_client import _obter_credenciais

ANO = "2026"


def limpar(titulo: str) -> str:
    t = re.sub(rf"\s+(?:em|para|de|no ano de)\s+{ANO}\b", "", titulo)
    t = re.sub(rf"\s*\b{ANO}\b\s*", " ", t)
    t = re.sub(r"\s+:", ":", t)
    return re.sub(r"\s{2,}", " ", t).strip(" :")


def main():
    aplicar = "--aplicar" in sys.argv
    blog_id = os.getenv("BLOGGER_BLOG_ID")
    service = build("blogger", "v3", credentials=_obter_credenciais())

    posts, token = [], None
    while True:
        resultado = service.posts().list(
            blogId=blog_id, maxResults=500, fetchBodies=False, status="LIVE", pageToken=token,
        ).execute()
        posts += resultado.get("items", [])
        token = resultado.get("nextPageToken")
        if not token:
            break

    mudar = [(p, limpar(p["title"])) for p in posts if ANO in p["title"]]
    print(f"{len(posts)} posts publicados, {len(mudar)} com {ANO} no título\n")

    for p, novo in mudar:
        print(f"{p['published'][:10]} | {p['title']}\n           -> {novo}")
        if aplicar:
            service.posts().patch(blogId=blog_id, postId=p["id"], body={"title": novo}).execute()
            time.sleep(1)

    print(f"\n{'Títulos editados' if aplicar else 'MODO TESTE: nada foi editado'}: {len(mudar)}")


if __name__ == "__main__":
    main()
