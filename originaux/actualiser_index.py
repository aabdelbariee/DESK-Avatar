#!/usr/bin/env python3
"""Actualise le seul catalogue de index.html, sans modifier les fichiers d'origine."""
from pathlib import Path
from hashlib import sha256
import json,re,html
ROOT=Path(__file__).resolve().parent
INDEX=ROOT/'index.html'
KEEP_EXT={'.html','.htm','.md','.txt','.pdf','.json','.svg','.png','.jpg','.jpeg','.webp','.docx','.xlsx','.pptx'}
EXCLUDE={'index.html','LIRE_AVANT.txt','actualiser_index.py'}
def guess(p):
 n=p.stem.replace('_',' ').replace('-',' ');lower=n.lower()
 if 'bloodhound' in lower: return 'ad','BloodHound','network'
 if any(w in lower for w in ['active directory','kerbrute','kerberos','ldap']) or re.search(r'\bad\b',lower):return 'ad','Active Directory','database'
 if any(w in lower for w in ['winpeas','linpeas','privilege','privesc']):return 'privesc','WinPEAS & LinPEAS','shield'
 if 'windows' in lower:return 'privesc','Windows','windows'
 if 'linux' in lower:return 'privesc','Linux','terminal'
 if any(w in lower for w in ['web','http','sql','xss','burp','oscp']):return 'web','Pentest Web','globe'
 if p.name=='INDEX.html':return 'archive','Collection originale','folder'
 return 'other','Autres','file'
def main():
 source=INDEX.read_text(encoding='utf8')
 mat=re.search(r'(<script type="application/json" id="library-data">)(.*?)(</script>)',source,re.S)
 if not mat:raise SystemExit('Bloc de catalogue introuvable dans index.html')
 previous=json.loads(mat.group(2));old={d['path']:d for d in previous}
 files=[]
 for p in sorted(ROOT.rglob('*')):
  if not p.is_file() or p.suffix.lower() not in KEEP_EXT or p.name.startswith('.') or p.name.startswith('._') or p.name in EXCLUDE or '__MACOSX' in p.parts:continue
  rel=p.relative_to(ROOT).as_posix()
  if rel in old:
   d=old[rel].copy();d['bytes']=p.stat().st_size;files.append(d);continue
  cat,sub,ico=guess(p)
  title=p.stem.replace('_',' ').replace('-',' ')
  if p.suffix.lower() in ('.html','.htm'):
   with p.open('rb') as f:head=f.read(30000).decode('utf8','replace')
   t=re.search(r'<title[^>]*>(.*?)</title>',head,re.I|re.S)
   if t:title=html.unescape(re.sub('<[^>]+>','',t.group(1))).strip()[:90] or title
  files.append({'id':sha256(rel.encode()).hexdigest()[:12],'path':rel,'filename':p.name,'title':title,'description':'Fichier ajouté à la bibliothèque','category':cat,'subcategory':sub,'tags':[],'icon':ico,'bytes':p.stat().st_size,'type':p.suffix.lower().lstrip('.')})
 files.sort(key=lambda d:({'web':0,'privesc':1,'ad':2,'archive':3,'other':4}.get(d['category'],5),0 if d['path'] in old else 1,d['title'].lower()))
 payload=json.dumps(files,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
 INDEX.write_text(source[:mat.start(2)]+payload+source[mat.end(2):],encoding='utf8')
 print(f'Catalogue actualisé : {len(files)} fichiers. Aucun fichier source modifié.')
if __name__=='__main__':main()
