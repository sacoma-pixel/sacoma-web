#!/usr/bin/env python3
"""Ensambla tools/data/similares.json (datos compactos para 'Inmuebles similares' cuando eGO no trae ninguno).
Entrada: tools/data/raw/{es,en,de}.json = capturas del listado vivo (ver tools/data/LEEME.md). Salida: tools/data/similares.json
Formato: {"p":[[id,ref,img,hab,banos,garaje,util,construida,parcela,mun,par,zona,mtipo,tipo,promo,precio,habN],...],
          "es":{id:[ruta,titulo,tipo,detalle,loc3,loc4,precio,stickers]}, "en":{...}, "de":{...}}"""
import json,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
es=json.load(open(D+'/raw/es.json',encoding='utf-8'))
P=[]
T={'es':{},'en':{},'de':{}}
for r in es:
    id_,href,title,nat,tip,l3,l4,ref,price,img=r[:10]
    hab,ban,gar,util,cons,parc,stk,mun,par,zon,mt,ty,dev,pn,rn=r[10:25]
    P.append([id_,ref,img,hab,ban,gar,util,cons,parc,mun,par,zon,mt,ty,dev,pn,rn])
    T['es'][str(id_)]=[re.sub(r'^/inmueble/','',href),title,nat,tip,l3,l4,price,stk]
for lang in ('en','de'):
    for r in json.load(open(D+'/raw/%s.json'%lang,encoding='utf-8')):
        id_,path,title,nat,tip,l3,l4,price,stk=r
        T[lang][str(id_)]=[path,title,nat,tip,l3,l4,price,stk]
out={'p':P,**T}
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open(D+'/similares.json','w',encoding='utf-8').write(s)
print(len(P),'inmuebles;',len(s)//1024,'KB')
