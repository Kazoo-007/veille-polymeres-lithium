"""Génère syntheses/DATE.html depuis DATE.md et insère/remplace l'entrée RSS.
Usage : python3 -I outils/build.py <racine_depot> AAAA-MM-JJ "titre de l'entrée" "pubDate RFC822"
"""
import sys, re, os, html as h, xml.dom.minidom, markdown
root,date,title,pub=sys.argv[1:5]
B="https://kazoo-007.github.io/veille-polymeres-lithium"
md=open(f"{root}/syntheses/{date}.md",encoding="utf-8").read()
body=markdown.markdown(md,extensions=["tables"])
css="body{font-family:system-ui,sans-serif;max-width:820px;margin:1.5rem auto;padding:0 1rem;line-height:1.55;color:#222}a{color:#0b5cad;word-break:break-word}img{max-width:100%;height:auto;border:1px solid #eee}table{border-collapse:collapse;font-size:.85rem;display:block;overflow-x:auto}td,th{border:1px solid #ccc;padding:.3rem .4rem;vertical-align:top}blockquote{color:#555;border-left:3px solid #ccc;margin:0;padding-left:.8rem}h2{border-bottom:1px solid #ddd;padding-bottom:.2rem}"
page=f'<!DOCTYPE html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h.escape(title)}</title><style>{css}</style></head><body><p><a href="../index.html">← Toutes les synthèses</a> · <a href="../feed.xml">Fil RSS</a></p>\n{body}\n</body></html>'
open(f"{root}/syntheses/{date}.html","w",encoding="utf-8").write(page)
absbody=re.sub(r'src="img/',f'src="{B}/syntheses/img/',body)
url=f"{B}/syntheses/{date}.html"
item=f'    <item>\n      <title>{h.escape(title)}</title>\n      <link>{url}</link>\n      <guid isPermaLink="true">{url}</guid>\n      <pubDate>{pub}</pubDate>\n      <description><![CDATA[{absbody}]]></description>\n    </item>\n'
f=open(f"{root}/feed.xml",encoding="utf-8").read()
f=re.sub(r'    <item>\n      <title>[^<]*</title>\n      <link>'+re.escape(url)+r'</link>.*?</item>\n','',f,flags=re.S)
f=re.sub(r'<lastBuildDate>.*?</lastBuildDate>',f'<lastBuildDate>{pub}</lastBuildDate>',f)
m=re.search(r'    <item>',f)
f=f[:m.start()]+item+f[m.start():] if m else f.replace('  </channel>',item+'  </channel>')
items=re.findall(r'    <item>.*?</item>\n',f,flags=re.S)
for extra in items[52:]: f=f.replace(extra,'')
open(f"{root}/feed.xml","w",encoding="utf-8").write(f)
xml.dom.minidom.parse(f"{root}/feed.xml"); print("ok", len(items[:52]), "entrées")
