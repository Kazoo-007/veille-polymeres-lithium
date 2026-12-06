"""Génère syntheses/DATE.html depuis DATE.md et insère/remplace l'entrée RSS (optimisée lecture tablette 7").
Usage : python3 -I outils/build.py <racine_depot> AAAA-MM-JJ "titre de l'entrée" "pubDate RFC822"
- Page HTML : police 18 px, colonne étroite, sommaire, tableaux convertis en cartes sur écran < 700 px, mode sombre.
- Flux : <description> = résumé court (3 points) ; <content:encoded> = version lecture mobile :
  ordre 3 points → à lire en priorité → fiches ; tableau récapitulatif retiré ; images max-width 100 %.
"""
import sys, re, html as h, xml.dom.minidom, markdown
root,date,title,pub=sys.argv[1:5]
font=int(sys.argv[5]) if len(sys.argv)>5 else 18  # taille de police (px) de la page ; flux agrandi en proportion
B="https://kazoo-007.github.io/veille-polymeres-lithium"
md=open(f"{root}/syntheses/{date}.md",encoding="utf-8").read()

def sections(text):
    parts=re.split(r'(?m)^(## .*)$',text)
    head=parts[0]; secs=[(parts[i],parts[i+1]) for i in range(1,len(parts),2)]
    return head,secs

def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:40]

head,secs=sections(md)
# --- page HTML ---
toc="".join(f'<li><a href="#{slug(t[3:])}">{h.escape(t[3:])}</a></li>' for t,_ in secs)
page_md=head+"".join(f'\n<a id="{slug(t[3:])}"></a>\n{t}\n{b}' for t,b in secs)
body=markdown.markdown(page_md,extensions=["tables"])
body=re.sub(r'<p><strong>\[','<hr><p class="fiche"><strong>[',body)
css="""
:root{color-scheme:light dark;--fg:#1d1d1f;--bg:#fff;--mut:#666;--ln:#0b5cad;--bd:#ddd}
@media (prefers-color-scheme:dark){:root{--fg:#e8e8e8;--bg:#121212;--mut:#aaa;--ln:#6db3ff;--bd:#333}}
html{-webkit-text-size-adjust:100%}
body{font-family:-apple-system,system-ui,sans-serif;font-size:__FONT__px;line-height:1.6;max-width:40rem;margin:0 auto;padding:1rem 1.1rem 3rem;color:var(--fg);background:var(--bg)}
h1{font-size:1.35em;line-height:1.3}h2{font-size:1.15em;border-bottom:1px solid var(--bd);padding-bottom:.2rem;margin-top:2rem}
a{color:var(--ln);word-break:break-word}img{max-width:100%;height:auto;display:block;margin:.6rem 0;border-radius:4px}
ul{padding-left:1.1rem}li{margin:.35rem 0}hr{border:0;border-top:1px dashed var(--bd);margin:1.6rem 0}
blockquote{color:var(--mut);border-left:3px solid var(--bd);margin:0;padding-left:.8rem;font-size:.92rem}
em{color:var(--mut)}nav{font-size:.95rem;background:rgba(127,127,127,.08);padding:.4rem .8rem;border-radius:6px}
table{border-collapse:collapse;font-size:.85rem;width:100%}td,th{border:1px solid var(--bd);padding:.3rem .4rem;vertical-align:top}
@media (max-width:700px){table,thead,tbody,tr,td,th{display:block}thead{display:none}tr{border:1px solid var(--bd);border-radius:6px;margin:.6rem 0;padding:.3rem}td{border:0;padding:.15rem .3rem}}
"""
page=(f'<!DOCTYPE html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{h.escape(title)}</title><style>{css.replace("__FONT__",str(font))}</style></head><body>'
      f'<p><a href="../index.html">← Toutes les synthèses</a> · <a href="../feed.xml">Fil RSS</a></p>\n'
      f'<nav><strong>Sommaire</strong><ul>{toc}</ul></nav>\n{body}\n</body></html>')
open(f"{root}/syntheses/{date}.html","w",encoding="utf-8").write(page)

# --- contenu RSS (lecture tablette) ---
def find(prefix): return [s for s in secs if s[0].startswith(prefix)]
first=find("## Les 3 points"); prio=find("## À lire en priorité")
rest=[s for s in secs if s not in first+prio and not s[0].startswith("## Tableau")]
feed_md=head+"".join(f"\n{t}\n{b}" for t,b in first+prio+rest)
feed_md+=f"\n\n[Version complète avec sommaire et tableau récapitulatif]({B}/syntheses/{date}.html)\n"
fb=markdown.markdown(feed_md,extensions=["tables"])
fb=re.sub(r'<p><strong>\[','<hr/><p><strong>[',fb)
fb=re.sub(r'src="img/',f'src="{B}/syntheses/img/',fb)
fb=re.sub(r'<img ',r'<img style="max-width:100%;height:auto" ',fb)
if font>18: fb=f'<div style="font-size:{font/18:.2f}em;line-height:1.6">{fb}</div>'
fb=re.sub(r'href="(\d{4}-\d{2}-\d{2}[^"]*\.html)"',rf'href="{B}/syntheses/\1"',fb)
# description courte : texte des 3 points
pts=re.findall(r'(?m)^\d\. (.+)$',first[0][1]) if first else []
desc=" ".join(re.sub(r'[*\[\]]|\(http[^)]*\)','',p) for p in pts)[:600] or title
url=f"{B}/syntheses/{date}.html"
item=(f'    <item>\n      <title>{h.escape(title)}</title>\n      <link>{url}</link>\n      <guid isPermaLink="true">{url}</guid>\n'
      f'      <pubDate>{pub}</pubDate>\n      <description>{h.escape(desc)}</description>\n'
      f'      <content:encoded><![CDATA[{fb}]]></content:encoded>\n    </item>\n')
f=open(f"{root}/feed.xml",encoding="utf-8").read()
if 'xmlns:content=' not in f:
    f=f.replace('<rss version="2.0"','<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"',1)
f=re.sub(r'    <item>\n      <title>[^<]*</title>\n      <link>'+re.escape(url)+r'</link>.*?</item>\n','',f,flags=re.S)
f=re.sub(r'<lastBuildDate>.*?</lastBuildDate>',f'<lastBuildDate>{pub}</lastBuildDate>',f)
m=re.search(r'    <item>',f)
f=f[:m.start()]+item+f[m.start():] if m else f.replace('  </channel>',item+'  </channel>')
items=re.findall(r'    <item>.*?</item>\n',f,flags=re.S)
for extra in items[52:]: f=f.replace(extra,'')
open(f"{root}/feed.xml","w",encoding="utf-8").write(f)
xml.dom.minidom.parse(f"{root}/feed.xml"); print("ok", min(len(items),52), "entrées")
