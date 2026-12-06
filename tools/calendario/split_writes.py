"""Parte writes-N.json en un archivo por documento (para ArtifactData batch con file_path).
Uso: python3 tools/calendario/split_writes.py <carpeta_cliente> <alias>
Imprime, por cada writes-N.json, el array de writes listo para el batch."""
import json,sys,os,glob
carpeta,alias=sys.argv[1],sys.argv[2]
base=f"/home/user/Carruseles-1/.w/{alias}"
os.makedirs(base,exist_ok=True); i=0
for f in sorted(glob.glob(f"{carpeta}/calendario/writes-*.json")):
    res=[]
    for e in json.load(open(f)):
        p=f"{base}/{i}.json"; i+=1
        json.dump(e['data'],open(p,'w'),ensure_ascii=False)
        res.append({"op":e['op'],"collection":e['collection'],"doc_id":e['doc_id'],"file_path":p})
    print(os.path.basename(f)); print(json.dumps(res,ensure_ascii=False,separators=(',',':')))
