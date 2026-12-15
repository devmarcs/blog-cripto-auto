"""
Uso:
  python main.py           → gera e publica um post
  python main.py --dry-run → apenas mostra o post, sem publicar
"""
import sys
from datetime import datetime
from blog_agent import gerar_conteudo_post
from blogger_client import FUSO, publicar_post, post_ja_publicado_hoje, buscar_posts_relacionados

# O schedule do GitHub atrasa horas e já chegou a rodar de madrugada, publicando
# o post do dia antes das 06h. Antes desse horário nada é publicado.
HORA_MINIMA = 6


def main():
    dry_run = "--dry-run" in sys.argv

    try:
        if not dry_run:
            agora = datetime.now(FUSO)
            if agora.hour < HORA_MINIMA:
                print(f"São {agora:%H:%M} em Brasília; o post do dia só sai a partir das {HORA_MINIMA}h. Encerrando.")
                return
            try:
                if post_ja_publicado_hoje():
                    print("Post de hoje já foi publicado. Encerrando sem criar duplicata.")
                    return
            except Exception as check_err:
                print(f"Aviso: falha ao verificar posts do dia ({check_err}). Prosseguindo com publicação.")

        post = gerar_conteudo_post(buscar_posts_relacionados)

        titulo = post["title"]
        conteudo = post["content"]
        labels = post.get("labels", [])

        print(f"\nTítulo: {titulo}")
        print(f"Tags: {', '.join(labels)}")
        print(f"Tamanho do conteúdo: {len(conteudo)} caracteres")

        if dry_run:
            print("\n--- MODO DRY-RUN: post não publicado ---")
            print("\nPRÉVIA DO CONTEÚDO:")
            print(conteudo[:500] + "...")
            print("\nRODAPÉ (fim do conteúdo):")
            print(conteudo[-1500:])
            return

        print("\nPublicando no Blogger...")
        url = publicar_post(titulo, conteudo, labels)
        print(f"Post publicado com sucesso!\nURL: {url}")

    except Exception as e:
        print(f"ERRO: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
