# -*- coding: utf-8 -*-
"""Sustituye los huecos <mark class="hueco">…</mark> de nave/index.html por los textos de un JSON.

    python herramientas/rellenar_huecos.py <textos.json>

El JSON es un objeto {"h01": "…", …, "h18": "…"} en el ORDEN del documento (h01 es el primer hueco que aparece,
h18 el último). Se exige que el número de huecos del HTML coincida con el de claves del JSON. Antes de tocar nada
guarda una copia en .notas/nave-antes-textos.html. Los textos se escapan como HTML (sin etiquetas).
"""
import html, io, json, os, re, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGINA = os.path.join(RAIZ, "nave", "index.html")
PATRON = re.compile(r'<mark class="hueco">[^<]*</mark>')


def main():
    textos = json.load(io.open(sys.argv[1], encoding="utf-8"))
    claves = sorted(textos)
    s = io.open(PAGINA, encoding="utf-8").read()
    huecos = PATRON.findall(s)
    if len(huecos) != len(claves):
        raise SystemExit(f"El HTML tiene {len(huecos)} huecos y el JSON {len(claves)} textos: no se toca nada.")
    copia = os.path.join(RAIZ, ".notas", "nave-antes-textos.html")
    if not os.path.exists(copia):
        shutil.copy2(PAGINA, copia)
    it = iter(claves)

    def sustituir(m):
        k = next(it)
        t = textos[k].strip()
        if not t:
            raise SystemExit(f"El texto de {k} está vacío.")
        return html.escape(t, quote=False)

    s = PATRON.sub(sustituir, s)
    assert PATRON.search(s) is None, "quedan huecos"
    io.open(PAGINA, "w", encoding="utf-8", newline="\n").write(s)
    print(f"{len(claves)} huecos rellenados en nave/index.html; copia previa en {copia}")


if __name__ == "__main__":
    main()
