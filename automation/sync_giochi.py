"""Sincronizza le categorie giochi: python automation\\sync_giochi.py
Legge _data/giochi_categorie.yml (+ le cat usate in _data/giochi.yml) e per ognuna:
  1) crea _pages/giochi-<slug>.md se manca (lista giochi della categoria)
  2) mantiene la tendina "Giochi" di _data/sottomenu.yml allineata (stesso ordine del file categorie)
Idempotente: se e' tutto a posto non cambia niente. Poi basta commit + push (publish.py).
"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent

def leggi(p): return (R / p).read_text(encoding="utf-8")

cats = []  # (slug, nome)
blocchi = re.split(r"(?m)^- ", re.sub(r"(?m)^#.*\n", "", leggi("_data/giochi_categorie.yml")))
for b in blocchi:
    s = re.search(r"slug:\s*(\S+)", b); n = re.search(r'nome:\s*"?([^"\n]+)"?', b)
    if s: cats.append((s.group(1), n.group(1).strip() if n else s.group(1).capitalize()))
noti = {s for s, _ in cats}
for c in re.findall(r"(?m)^\s+cat:\s*(\S+)", leggi("_data/giochi.yml")):
    if c not in noti: cats.append((c, c.capitalize())); noti.add(c)

for slug, nome in cats:
    p = R / f"_pages/giochi-{slug}.md"
    if not p.exists():
        p.write_text(f'---\nlayout: single\nclasses: wide neon\ntitle: "Giochi {nome}"\npermalink: /giochi/{slug}/\nauthor_profile: false\nseo_description: "Giochi {nome} online gratis nel browser."\n---\n\n{{% include giochi-lista.html cat="{slug}" %}}\n', encoding="utf-8", newline="\n")
        print("creata pagina", p.name)

sm = R / "_data/sottomenu.yml"
t = sm.read_text(encoding="utf-8")
voci = "".join(f'  - title: "{n}"\n    url: /giochi/{s}/\n    cat: {s}\n' for s, n in cats)  # "cat" = chiave che masthead.html usa per contare i giochi e mostrare il numero accanto alla voce
m = re.search(r"(?m)^Giochi:\n((?:[ \t]+.*\n?|\n)*)", t)
nuovo = "Giochi:\n" + voci
if m:
    if m.group(0).rstrip("\n") != nuovo.rstrip("\n"):
        t = t[:m.start()] + nuovo + t[m.end():]; sm.write_text(t, encoding="utf-8", newline="\n"); print("sottomenu Giochi aggiornato")
else:
    sm.write_text(t.rstrip("\n") + "\n\n" + nuovo, encoding="utf-8", newline="\n"); print("sottomenu Giochi aggiunto")
print("ok:", len(cats), "categorie")
