#!/usr/bin/env python3
"""Verifica que todos os textos t('...') da página têm tradução e que os {marcadores} coincidem.
Uso: python3 tools/check_i18n.py   (sai com código 1 se faltar algo)"""
import json, re, sys
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
html = (raiz / "web" / "index.html").read_text(encoding="utf-8")
en = json.loads(re.search(r"window\.KF_EN = (\{.*\});", (raiz / "web" / "i18n.js").read_text(encoding="utf-8"), re.S).group(1))
chaves = [m.group(1).replace("\\'", "'") for m in re.finditer(r"\bt\('((?:[^'\\]|\\.)*)'", html)]
chaves += re.findall(r'data-t="([^"]+)"', html)
falta = sorted({k for k in chaves if k not in en})
marc = sorted({k for k in chaves if k in en and set(re.findall(r"\{(\w+)\}", k)) != set(re.findall(r"\{(\w+)\}", en[k]))})
print(f"{len(set(chaves))} textos dinâmicos/passos verificados, {len(en)} entradas no dicionário")
for k in falta: print("SEM TRADUÇÃO:", k)
for k in marc: print("MARCADORES DIFERENTES:", k)
sys.exit(1 if falta or marc else 0)
