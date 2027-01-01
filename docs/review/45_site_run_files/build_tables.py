"""A run's website pieces (viewer/*.json) as tables arranged by day, and as one packed file. tab.py RUN [days per group]"""
import sys,json,gzip,re,os,io,shutil,pyarrow as pa,pyarrow.parquet as pq
run,per=sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1
R=f'/tmp/claude-0/s/132564341819/scratchpad/overlay/runs/{run}/'; V=R+'viewer/'; O=R+f'byday{per}/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
J=lambda f: json.load(open(V+f)); D=lambda x: json.dumps(x,separators=(',',':'),ensure_ascii=False)
n=J('core.json')['n']; tens=sorted(int(f[:-5]) for f in os.listdir(V+'words')); IDX={}
def put(name,cols,rows,key,group=None):
    """rows sorted by key; a new row group each `per` days (or each `group` value)"""
    rows.sort(key=lambda r:r[key]); g=group or (lambda r:r[key]//per); S=pa.schema([pa.field(c,t) for c,t in cols]); b=io.BytesIO()
    w=pq.ParquetWriter(b,S,compression='zstd',compression_level=12,use_dictionary=[c for c,t in cols if t==pa.string() and c in('name','from','to','where','kind')],write_statistics=False); at=[];i=0
    while i<len(rows):
        j=i
        while j<len(rows) and g(rows[j])==g(rows[i]): j+=1
        w.write_table(pa.Table.from_pylist([dict(zip([c for c,_ in cols],r)) for r in rows[i:j]],S),row_group_size=10**9); at.append([g(rows[i]),i,j]); i=j
    w.close(); B=b.getvalue(); open(O+name+'.parquet','wb').write(B); IDX[name]={'size':len(B),'foot':int.from_bytes(B[-8:-4],'little')+8,'at':at}
s,i,bo,li=pa.string(),pa.int32(),pa.bool_(),pa.list_(pa.int32())
rep,msg,sen,hol,tho=[],[],[],[],[]
for k in tens:
    w=J(f'words/{k}.json'); T=J(f'thinking/{k}.json')
    for a,m in enumerate(w['m']): msg.append([m[0],w['at']+a,m[1],m[2],m[3],m[4],m[5],m[6]])
    seen=set()
    for p,ds in w['r'].items():
        for d,r in ds.items():
            seen.add((p,d)); rep.append([int(d),p,r.get('w'),D(r['a']) if 'a' in r else None,bool(r.get('th')),D(r['tk']) if 'tk' in r else None,r.get('ev'),D(r['did']) if 'did' in r else None,r.get('he'),r.get('mem')])
            assert set(r)<= set('w a th tk ev did he mem'.split()),set(r)
    for p,ds in T.items():
        for d,t in ds.items(): tho.append([int(d),p,t])
    x=J(f'sense/{k}.json')
    for q,day in enumerate(x['d']):
        for p,L in (day or {}).items():
            for z in L: sen.append([k*10+q,p,z[0],[x['t'][y] for y in z[1]],z[2] if len(z)>2 else None])
    for q,day in enumerate(J(f'hold/{k}.json')):
        for kind,v in day.items():
            for e in (v.items() if isinstance(v,dict) else v): hol.append([k*10+q,kind,e[0],D(e[1:] if not isinstance(v,dict) else e[1])])
put('replies',[('day',i),('name',s),('why',s),('acts',s),('thought',bo),('talk',s),('evening',s),('did',s),('heard',li),('memory',s)],rep,0)
put('thinking',[('day',i),('name',s),('text',s)],tho,0)
put('messages',[('day',i),('n',i),('time',i),('from',s),('to',s),('text',s),('kind',i),('where',s)],msg,0)
put('senses',[('day',i),('name',s),('kind',s),('words',pa.list_(s)),('of',s)],sen,0)
put('holdings',[('day',i),('kind',s),('name',s),('what',s)],hol,0)
X=J('mind/index.json'); mind=[]
for f in sorted(os.listdir(V+'mind')):
    if f.endswith('.txt'):
        b=open(V+'mind/'+f,'rb').read(); a=0
        import base64
        for q,l in enumerate(X[f[:-4]]):
            c=b[a:a+l]; a+=l; 
            if l: mind.append([f[:-4],q,c])
def txt(c):
    for g in (lambda:gzip.decompress(c),lambda:gzip.decompress(base64.b64decode(c)),lambda:__import__('zlib').decompress(base64.b64decode(c),-15)):
        try: return g().decode()
        except Exception: pass
    raise SystemExit(c[:60])
mind=[[a,q,txt(c)] for a,q,c in mind]; put('minds',[('name',s),('part',i),('what',s)],mind,0,lambda r:r[0])
put('map',[('day',i),('what',s)],[[d,open(V+f'day/{d}.json').read()] for d in range(n)],0,lambda r:r[0])
json.dump(IDX,open(O+'index.json','w'),separators=(',',':'))
print(run[:14],'per',per,{k:[v['size']//1000,'foot',v['foot']//1000,'groups',len(v['at'])] for k,v in IDX.items()}, 'index KB gz',len(gzip.compress(open(O+'index.json','rb').read()))//1000)
FT=b''
for k,v in IDX.items(): B=open(O+k+'.parquet','rb').read(); v['at0']=len(FT); FT+=B[-v['foot']:]
open(O+'feet.bin','wb').write(FT); json.dump(IDX,open(O+'index.json','w'),separators=(',',':')); print('   all footers',len(FT)//1000,'KB')
if per==10:
    P,at=[],{};z=0                                                    # the pack: every small file, compressed, one after another
    for d,_,fs in os.walk(V):
        for f in sorted(fs):
            k=os.path.relpath(os.path.join(d,f),V)
            if k in('core.json','head.json') or k.startswith('mind/') and k.endswith('.txt'): continue
            c=gzip.compress(open(V+k,'rb').read(),9); at[k]=[z,len(c)]; P.append(c); z+=len(c)
    for a,q,t in mind: c=gzip.compress(t.encode(),9); at[f'mind/{a}/{q}']=[z,len(c)]; P.append(c); z+=len(c)
    open(R+'site.pack','wb').write(b''.join(P)); json.dump(at,open(R+'pack.json','w'),separators=(',',':')); print('  pack',z//1000,'KB, its index gz',len(gzip.compress(open(R+'pack.json','rb').read()))//1000)
