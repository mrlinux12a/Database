"""Come si vede la pagina di un tipo: prodotti nell'ordine della pagina, con varianti e tendine."""
import json, sys, urllib.parse, urllib.request

fid = sys.argv[1]
filtri = sys.argv[2:]
p = [("famiglia", fid), ("unisci", "1"), ("ordine", "nome"), ("pagina", "1")] + [("f", f) for f in filtri]
u = "http://127.0.0.1:8001/api/articoli?" + urllib.parse.urlencode(p)
r = json.load(urllib.request.urlopen(u, timeout=60))
print("totale articoli", r.get("totale"), "prodotti", r.get("totale_p"))
righe = r["righe"]
for i, pr in enumerate(r.get("prodotti", [])[:40], 1):
    prima = righe[pr["righe"][0]]
    print(f"{i:2}. [{pr['n']:3} var] {prima.get('catalogo','')[:14]:14} | {pr.get('nome') or prima.get('nomev2')} | assi={pr.get('assi')}")
