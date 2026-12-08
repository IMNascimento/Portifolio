#!/usr/bin/env python3
"""Atualiza os cards da seção Artigos do index.html a partir do RSS do Medium."""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://medium.com/feed/@igor-nascimento"
INDEX = Path(__file__).resolve().parent.parent / "index.html"
INICIO, FIM = "<!-- medium:inicio -->", "<!-- medium:fim -->"
QUANTOS = 6
CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()


def card(item):
    titulo = html.escape(item.findtext("title").strip())
    link = html.escape(item.findtext("link").split("?")[0])
    corpo = item.findtext(CONTENT) or ""
    data = parsedate_to_datetime(item.findtext("pubDate"))
    capa = re.search(r'<img[^>]+src="(https://cdn-images[^"]+)"', corpo)
    resumo = re.search(r"<p>(.*?)</p>", corpo, re.S)
    resumo = html.unescape(re.sub(r"<[^>]+>", "", resumo.group(1))).strip() if resumo else ""
    tags = [c.text for c in item.findall("category")][:2]

    linhas = [f'<a class="post" href="{link}" target="_blank" rel="noopener" lang="en">']
    if capa:
        linhas.append(f'    <img src="{html.escape(capa.group(1))}" alt="" loading="lazy">')
    linhas += [
        '    <div class="post__body">',
        f'        <time datetime="{data:%Y-%m-%d}" lang="pt-BR">{data.day:02d} {MESES[data.month - 1]} {data.year}</time>',
        f"        <h3>{titulo}</h3>",
        f"        <p>{html.escape(resumo)}</p>",
        '        <ul class="post__tags">' + "".join(f"<li>{html.escape(t)}</li>" for t in tags) + "</ul>",
        "    </div>",
        "</a>",
    ]
    return "\n".join(" " * 16 + linha for linha in linhas)


def main():
    if len(sys.argv) > 1:  # permite testar com um feed salvo em disco
        xml = Path(sys.argv[1]).read_bytes()
    else:
        pedido = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            xml = resposta.read()

    itens = ET.fromstring(xml).findall("channel/item")[:QUANTOS]
    if not itens:
        sys.exit("Feed sem artigos: index.html mantido como está.")

    pagina = INDEX.read_text(encoding="utf-8")
    antes, resto = pagina.split(INICIO)
    depois = resto.split(FIM)[1]
    cards = "\n".join(card(i) for i in itens)
    INDEX.write_text(f"{antes}{INICIO}\n{cards}\n{' ' * 16}{FIM}{depois}", encoding="utf-8")
    print(f"{len(itens)} artigos escritos em {INDEX.name}")


if __name__ == "__main__":
    main()
