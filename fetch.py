import json,re,os,time,subprocess,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
UA='GeoSportEncyclopedia/1.0 (https://github.com/lorenzosciallato/esercizi-geografia; educational project)'
os.makedirs('out',exist_ok=True); LOG=open('out/log.txt','a')
def log(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); LOG.write(s+'\n'); LOG.flush()
def get(url,binary=False,tries=4):
    err=''
    for i in range(tries):
        try:
            b=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60).read()
            return b if binary else b.decode()
        except Exception as e: err=str(e); time.sleep(3+6*i)
    log('FAIL',url[:110],err[:80]); return None
def api(host,**p):
    p.update(format='json',formatversion=2); t=get(f'https://{host}/w/api.php?'+urllib.parse.urlencode(p)); return json.loads(t) if t else {}
CITY={'denver':'Denver','saltlake':'Salt Lake City','losangeles':'Los Angeles','phoenix':'Phoenix, Arizona','miami':'Miami','tampa':'Tampa, Florida','stpetersburg':'St. Petersburg, Florida','oklahomacity':'Oklahoma City','raleigh':'Raleigh, North Carolina','seattle':'Seattle','minneapolis':'Minneapolis','saintpaul':'Saint Paul, Minnesota','toronto':'Toronto','milwaukee':'Milwaukee','chicago':'Chicago','memphis':'Memphis, Tennessee','sanjose':'San Jose, California','neworleans':'New Orleans','stlouis':'St. Louis','baltimore':'Baltimore','atlanta':'Atlanta','jacksonville':'Jacksonville, Florida','charlotte':'Charlotte, North Carolina','detroit':'Detroit','cincinnati':'Cincinnati','nashville':'Nashville, Tennessee','pittsburgh':'Pittsburgh','philadelphia':'Philadelphia','cleveland':'Cleveland','washington':'Washington, D.C.','kansascity':'Kansas City, Missouri','sandiego':'San Diego','newyork':'New York City','boston':'Boston','arlington':'Arlington, Texas','dallas':'Dallas','portland':'Portland, Oregon','sanfrancisco':'San Francisco','calgary':'Calgary','columbus':'Columbus, Ohio','buffalo':'Buffalo, New York','vancouver':'Vancouver','lasvegas':'Las Vegas','sacramento':'Sacramento, California','sanantonio':'San Antonio','houston':'Houston','montreal':'Montreal','greenbay':'Green Bay, Wisconsin','edmonton':'Edmonton','winnipeg':'Winnipeg','indianapolis':'Indianapolis','orlando':'Orlando, Florida','ottawa':'Ottawa','anaheim':'Anaheim, California','newark':'Newark, New Jersey','oakland':'Oakland, California','brooklyn':'Brooklyn'}
NOVID={'stpetersburg','saintpaul','arlington','brooklyn'}
MAN={'newyork':['New York 1911','Scenes in New York City, 1903','104th Street curve','New Brooklyn to New York via Brooklyn Bridge','Flatiron Building and Street Scene'],'chicago':['Chicago Scenes (ca. 1974)','Driving the Kennedy Expressway','Corner Madison and State'],'seattle':['c. 1930 street scenes','Seattle Harbor (ca. 1933)','Seattle documentary clip, 1961','Picture of a Young City','Parks, Pleasant Occasions','Fremont Bridge film clip'],'detroit':['C. 1940 Color 8mm','Detroit Today and Tomorrow','City of Neighbors'],'boston':['Boston by streetcar, 1903'],'vancouver':['Street and Harbour Scenes 1907','Walking in Downtown, Vancouver','A Street Scene, City Centre Downtown'],'ottawa':["Canada's Capital City (1938)"],'baltimore':['This is Baltimore - 1959','Parkway time-lapse'],'neworleans':['Carnival Week, February 22, 1941','Aerial views of New Orleans','Drone footage in New Orleans'],'minneapolis':['Municipal Market ca. 1936','Stunning Video Of Minneapolis'],'cleveland':['Aerial footage of Cleveland, Ohio (1924)','Public Square parade','Giant Coal Dumper, 1897'],'sanfrancisco':['Trip Down Market Street','2012-07-18 Market Street - San Francisco','Street dancing in San Francisco'],'losangeles':['Driving through BEVERLY HILLS','Aerial views of freeway in Los Angeles'],'lasvegas':['Las Vegas Strip by Don Ramey Logan','Aerial views of Las Vegas'],'charlotte':['Charlotte, North Carolina Drone Footage 2019','Aerial Video of Charlotte'],'raleigh':['Downtown Raleigh'],'denver':['Train Ride From Denver To Aurora'],'atlanta':['Interstate 75 North - Atlanta'],'phoenix':['Phoenix downtown timelapse'],'stlouis':['Driver view I-70 eastbound'],'montreal':['20181014 - 39 - Montreal','Jean-Drapeau Park','Montreal (downtown)'],'toronto':['Toronto Skyline2','Go Train arriving into downtown','CN Tower Skywalk','CP 150 train in Toronto'],'memphis':['Video Downtown Memphis','Parkway Memphis','MATA Trolley'],'miami':['Grove Isle Miami Panorama','Miami DJI Mini 4 Pro'],'sanjose':['San Jose Aerial 1','Downtown San Jose, California 1'],'buffalo':['Wet & Wild Main Street','Happy New Year 2018 in Downtown Buffalo','Buffalo Harbor State Park'],'pittsburgh':['Gateway subway station in Pittsburgh'],'washington':['DC Streetcar','Tunnel view from front of Metro'],'oakland':['San Francisco Oakland Bay Bridge, California'],'philadelphia':['Philadelphia Art museum and Water works'],'orlando':['7-Eleven, Orlando'],'milwaukee':['Amtrak Hiawatha 334 Dome View'],'kansascity':['National WWI Memorial Aerial'],'anaheim':['pedestrian crossing Katella'],'portland':['Aerial Video - Portland Picture','Street drummer in Portland'],'sandiego':['San Diego Trolley departing'],'oklahomacity':['Stockyards in Oklahoma City']}
BAD=re.compile(r'police|arrest|shoot|officer|bodycam|chase|crash|suspect|protest|riot|speech|president|mayor|governor|senator|interview|funeral|trial|court|biden|trump|obama|clinton|roosevelt|wedding|deputies|jail|press conference|hearing|testimony|briefing|campaign|rally|ceremony|hurricane|flood|tornado|earthquake|sermon|lecture|concert|performs|song|music|trailer|game|vs\.|nba|nfl|nhl|mlb|match|killed|murder|attack|bomb|war |army|navy|military|soldier|covid|vaccin|strike|march|pride|flag|church|fireworks|zoo|bird|insect|logo|animation|council|meeting|news|commercial|debate|convention|summit|award|fbi|wikimania|wikipedia|podcast|talk|panel|testif|secretary|minister|king|queen|prince|pope|debbie|stella|revue|film\)|movie|episode|cartoon|1978\)',re.I)
strip=lambda s:re.sub(r'<ref[\s\S]*?</ref>','',re.sub(r'<ref[^>]*/>','',re.sub(r'<!--[\s\S]*?-->','',s)))
def fld(w,name):
    m=re.search(r'\n\s*\|\s*'+name+r'\s*=([\s\S]*?)(?=\n\s*\|[^|=\n]{1,40}=|\n\}\})',w); return m.group(1) if m else ''
def num(s):
    m=re.search(r'\d+',s.replace("'''",'')); return int(m.group()) if m else None
yrs=lambda s:sorted(set(int(x) for x in re.findall(r'\b(1[89]\d\d|20\d\d)\b',s)))
def wt(t):
    d=api('en.wikipedia.org',action='query',prop='revisions',rvprop='content',rvslots='main',rvsection=0,titles=t,redirects=1)
    try: return strip(d['query']['pages'][0]['revisions'][0]['slots']['main']['content'])
    except Exception: return ''
def dg(s):
    m=re.search(r'\d{4,}',re.sub(r'\{\{[^}]*\}\}',' ',s.replace(',',''))); return int(m.group()) if m else None
def save_img(url,out,mx,png=False):
    from PIL import Image; import io
    b=get(url,True)
    if not b: return False
    im=Image.open(io.BytesIO(b)); im=im.convert('RGBA' if png else 'RGB'); im.thumbnail((mx,mx)); im.save(out,**({} if png else {'quality':80})); return True
DATA=json.load(open('out/data.json')) if os.path.exists('out/data.json') else {}
def dump(): json.dump(DATA,open('out/data.json','w'),ensure_ascii=False)
def phase_data():
    from PIL import Image; import io
    if not os.path.exists('out/mappa-topo.jpg'):
        X0,X1,Y0,Y1=4,10,9,13; c=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256)); ok=0
        for y in range(Y0,Y1+1):
            for x in range(X0,X1+1):
                b=get(f'https://a.tile.opentopomap.org/5/{x}/{y}.png',True,2)
                if b: c.paste(Image.open(io.BytesIO(b)).convert('RGB'),((x-X0)*256,(y-Y0)*256)); ok+=1
                time.sleep(0.3)
        log('tiles',ok)
        if ok==35: c.save('out/mappa-topo.jpg',quality=86)
    if 'teams' not in DATA:
        T={}
        for tid,title,lg in json.load(open('teams-min.json')):
            w=wt(title); n=None;y=[];sb=None
            if 'stanley_cups' in w: f=fld(w,'stanley_cups'); n=num(f); y=yrs(f)
            elif re.search(r'\|\s*WS\s*=',w): n=num(fld(w,'WS')); y=yrs(fld(w,'WORLD CHAMPIONS'))
            elif 'no_league_champs' in w: n=num(fld(w,'no_league_champs')); sb=num(fld(w,'no_sb_champs')); y=yrs(fld(w,'league_champs'))
            else: f=fld(w,'league_champs'); n=num(f); y=yrs(f)
            T[tid]={'n':n,'y':y,'sb':sb,'ok':bool(w)}; time.sleep(0.2)
        DATA['teams']=T; dump(); log('teams',sum(1 for v in T.values() if v['ok']))
    if 'cities' not in DATA:
        os.makedirs('out/city',exist_ok=True); C={}
        for k,t in CITY.items():
            w=wt(t); c={'pop':dg(fld(w,'population_total')),'metro':dg(fld(w,'population_metro')),'asof':(re.findall(r'\d{4}',fld(w,'population_as_of'))+[''])[0]}
            d=api('en.wikipedia.org',action='query',titles=t,prop='pageimages',piprop='name',redirects=1)
            try:
                pi=d['query']['pages'][0]['pageimage']
                e=api('en.wikipedia.org',action='query',titles='File:'+pi,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960,iiextmetadatafilter='LicenseShortName|Artist')
                ii=e['query']['pages'][0]['imageinfo'][0]; m=ii.get('extmetadata',{})
                if save_img(ii.get('thumburl') or ii['url'],f'out/city/{k}.jpg',1000):
                    c.update(img=1,file=pi,lic=m.get('LicenseShortName',{}).get('value',''),art=re.sub(r'<[^>]+>','',m.get('Artist',{}).get('value','')).strip()[:60])
            except Exception as ex: c['err']=str(ex)[:60]
            C[k]=c; time.sleep(1.2)
        DATA['cities']=C; dump(); log('cities',sum(1 for v in C.values() if v.get('img')))
    os.makedirs('out/league',exist_ok=True)
    for k,t in {'NBA':'National Basketball Association','NHL':'National Hockey League','NFL':'National Football League','MLB':'Major League Baseball'}.items():
        if os.path.exists(f'out/league/{k}.png'): continue
        d=api('en.wikipedia.org',action='query',titles=t,prop='pageimages',piprop='thumbnail',pithumbsize=500,pilicense='any')
        try: log('league',k,save_img(d['query']['pages'][0]['thumbnail']['source'],f'out/league/{k}.png',400,True))
        except Exception as ex: log('league fail',k,ex)
        time.sleep(1.2)
def vids(pages):
    out=[]
    for p in pages or []:
        ii=(p.get('imageinfo') or [{}])[0]; m=ii.get('extmetadata',{}); lic=m.get('LicenseShortName',{}).get('value',''); t=p['title'].replace('File:','')
        if not re.search(r'public domain|cc0|cc by|pd',lic,re.I) or re.search(r'-nc|-nd',lic,re.I): continue
        dur=ii.get('duration') or 0
        if dur<12: continue
        dv=(p.get('videoinfo') or [{}])[0].get('derivatives',[])
        der=next((x for x in dv if x.get('transcodekey')=='360p.vp9.webm'),None) or next((x for x in dv if x.get('transcodekey')=='240p.vp9.webm'),None) or next((x for x in dv if x.get('transcodekey')=='480p.vp9.webm'),None)
        if not der: continue
        y=re.search(r'1[89]\d\d|20[0-2]\d',re.sub(r'<[^>]+>','',m.get('DateTimeOriginal',{}).get('value',''))+' '+t)
        out.append({'t':t,'dur':round(dur),'lic':lic,'yr':int(y.group()) if y else None,'art':re.sub(r'<[^>]+>','',m.get('Artist',{}).get('value','')).strip()[:50],'src':der['src']})
    return out
VP=dict(prop='imageinfo|videoinfo',iiprop='size|extmetadata',iiextmetadatafilter='LicenseShortName|DateTimeOriginal|Artist',viprop='derivatives')
def search(q,n=8):
    return vids(api('commons.wikimedia.org',action='query',generator='search',gsrnamespace=6,gsrlimit=n,gsrsearch=q+' filetype:video',**VP).get('query',{}).get('pages'))
def cat(title):
    return vids(api('commons.wikimedia.org',action='query',generator='categorymembers',gcmtype='file',gcmlimit=60,gcmtitle='Category:'+title,**VP).get('query',{}).get('pages'))
def sheet(job):
    from PIL import Image,ImageDraw
    k,i,v=job; out=f'out/sheets/{k}_{i}.jpg'
    if os.path.exists(out): return
    n=12; fr=[]
    for j in range(n):
        ts=v['dur']*(j+0.5)/n; f=f'/tmp/{k}_{i}_{j}.jpg'
        subprocess.run(['ffmpeg','-v','error','-y','-user_agent',UA,'-ss',f'{ts:.1f}','-i',v['src'],'-frames:v','1','-vf','scale=200:150:force_original_aspect_ratio=decrease,pad=200:150:(ow-iw)/2:(oh-ih)/2','-q:v','6',f],timeout=90,check=False)
        fr.append((ts,f)); time.sleep(0.4)
    s=Image.new('RGB',(200*6,165*2+16),'white'); d=ImageDraw.Draw(s); d.text((2,2),f"{k}_{i} | {v['yr']} | {v['dur']}s | {v['t'][:90]}",fill='black'); okc=0
    for j,(ts,f) in enumerate(fr):
        if os.path.exists(f):
            try: s.paste(Image.open(f),((j%6)*200,16+(j//6)*165+14)); okc+=1
            except Exception: pass
        d.text(((j%6)*200+2,16+(j//6)*165),f'{ts:.0f}s',fill='red')
    if okc: s.save(out,quality=70)
    log('sheet',k,i,okc)
def phase_pick():
    if 'videos' not in DATA:
        V={}
        for k,title in CITY.items():
            if k in NOVID: continue
            P=[]
            for sub in MAN.get(k,[]):
                for v in search('"'+sub+'"',6):
                    if sub.lower() in v['t'].lower() and all(x['t']!=v['t'] for x in P): P.append(v)
                time.sleep(0.5)
            if sum(min(v['dur'],90) for v in P)<150:
                short=title.split(',')[0]; cand=[]
                for c in ['Videos of '+title,'Videos of '+short,'Videos from '+short]: cand+=cat(c); time.sleep(0.5)
                cand+=search('intitle:"'+short+'" (street OR downtown OR skyline OR aerial OR drone OR driving OR city)',12); time.sleep(0.5)
                add=0
                for v in cand:
                    if BAD.search(v['t']) or any(x['t']==v['t'] for x in P) or v['dur']>2400: continue
                    P.append(v); add+=1
                    if add>=6: break
            P.sort(key=lambda v:v['yr'] or 2100); V[k]=P[:7]; log('pick',k,len(V[k]),sum(v['dur'] for v in V[k]))
        DATA['videos']=V; dump()
    os.makedirs('out/sheets',exist_ok=True)
    jobs=[(k,i,v) for k,P in DATA['videos'].items() for i,v in enumerate(P)]
    with ThreadPoolExecutor(4) as ex: list(ex.map(sheet,jobs))
def phase_cut():
    cuts=json.load(open('cuts.json')); os.makedirs('out/video',exist_ok=True)
    for k,segs in cuts.items():
        out=f'out/video/{k}.mp4'
        if os.path.exists(out): continue
        parts=[]
        for j,(i,ss,dd) in enumerate(segs):
            v=DATA['videos'][k][i]; f=f'/tmp/{k}_{j}.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-user_agent',UA,'-ss',str(ss),'-i',v['src'],'-t',str(dd),'-an','-vf','scale=480:360:force_original_aspect_ratio=increase,crop=480:360,fps=24,setsar=1','-c:v','libx264','-crf','29','-preset','slow','-pix_fmt','yuv420p',f],timeout=600,check=False)
            if os.path.exists(f) and os.path.getsize(f)>5000: parts.append(f)
            time.sleep(1)
        if parts:
            open(f'/tmp/{k}.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
            subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'/tmp/{k}.txt','-c','copy','-movflags','+faststart',out],check=False)
        log('cut',k,len(parts),os.path.getsize(out) if os.path.exists(out) else 0)

PBAD=re.compile(r'map|flag|seal|logo|coat|locator|chart|graph|portrait|mayor|governor|president|senator|icon|symbol|diagram|population|climate|census|signature|wordmark|player|jersey|team|game| vs|headshot|official|congress|speaking|speech|\bsen\b|\brep\b|crop|montage|collage|poster|painting|engraving|stamp|plan |plat|pyramid|satellite|landsat|iss0|nasa|commons-logo|edit-clear|question|ambox|wik',re.I)
def phase_photos():
    from PIL import Image,ImageDraw; import io
    os.makedirs('out/ph',exist_ok=True); PH=DATA.setdefault('photos',{})
    for k,title in CITY.items():
        if k in PH: continue
        pg=[];cont={}
        for _ in range(4):
            d=api('en.wikipedia.org',action='query',generator='images',gimlimit=100,titles=title,redirects=1,prop='imageinfo',iiprop='size|mime|url|extmetadata',iiurlwidth=800,iiextmetadatafilter='LicenseShortName|Artist|ImageDescription',**cont)
            pg+=d.get('query',{}).get('pages',[])
            if 'continue' in d: cont=d['continue']
            else: break
            time.sleep(0.4)
        c=[]
        for p in pg:
            ii=(p.get('imageinfo') or [{}])[0]; t=p['title'].replace('File:','')
            if ii.get('mime')!='image/jpeg' or PBAD.search(t): continue
            w,h=ii.get('width',0),ii.get('height',1)
            if w<1100 or not 1.2<=w/h<=2.3: continue
            m=ii.get('extmetadata',{}); lic=m.get('LicenseShortName',{}).get('value','')
            if not re.search(r'public domain|cc0|cc by|pd',lic,re.I) or re.search(r'-nc|-nd',lic,re.I): continue
            cl=lambda x:re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',x)).strip()
            c.append({'t':t,'lic':lic,'art':cl(m.get('Artist',{}).get('value',''))[:60],'d':cl(m.get('ImageDescription',{}).get('value',''))[:160],'u':ii.get('thumburl')})
        if len(c)>10: c=[c[round(j*(len(c)-1)/9)] for j in range(10)]
        got=[]
        for x in c:
            f=f'out/ph/{k}_{len(got)}.jpg'
            if save_img(x.pop('u'),f,800): got.append(x)
            time.sleep(0.7)
        PH[k]=got; log('photos',k,len(pg),len(got)); dump()
    ks=list(PH); os.makedirs('out/sheets',exist_ok=True)
    for n in range(0,len(ks),8):
        s=Image.new('RGB',(1500,8*104),'white'); d=ImageDraw.Draw(s)
        for r,k in enumerate(ks[n:n+8]):
            d.text((2,r*104+40),k,fill='black')
            for j in range(len(PH[k])):
                try:
                    im=Image.open(f'out/ph/{k}_{j}.jpg'); im.thumbnail((138,100)); s.paste(im,(100+j*140,r*104+2)); d.text((102+j*140,r*104+2),str(j),fill='red')
                except Exception: pass
        s.save(f'out/sheets/ph_{n//8}.jpg',quality=60)
def dl(v,f,cap=45_000_000):
    if os.path.exists(f) and os.path.getsize(f)>20000: return True
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(v['src'],headers={'User-Agent':UA}),timeout=90)
            with open(f,'wb') as o:
                n=0
                while n<cap:
                    b=r.read(1<<20)
                    if not b: break
                    o.write(b); n+=len(b)
            return True
        except Exception as e: err=str(e); time.sleep(5+10*i)
    log('DLFAIL',v['t'][:60],err[:80]); return False
def phase_sheets():
    from PIL import Image,ImageDraw
    os.makedirs('out/sheets',exist_ok=True); os.makedirs('/tmp/v',exist_ok=True)
    rows=[]
    for k,P in DATA['videos'].items():
        for i,v in enumerate(P):
            f=f'/tmp/v/{k}_{i}.webm'
            if not dl(v,f): continue
            fr=[]
            for j in range(12):
                ts=v['dur']*(j+0.5)/12; o=f'/tmp/v/{k}_{i}_{j}.jpg'
                subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{ts:.1f}','-i',f,'-frames:v','1','-vf','scale=120:90:force_original_aspect_ratio=decrease,pad=120:90:(ow-iw)/2:(oh-ih)/2','-q:v','7',o],timeout=120,check=False)
                fr.append(o)
            rows.append((k,i,v,fr)); os.remove(f); log('vs',k,i,sum(os.path.exists(x) for x in fr)); time.sleep(1)
    for n in range(0,len(rows),10):
        s=Image.new('RGB',(1440,10*104),'white'); d=ImageDraw.Draw(s)
        for r,(k,i,v,fr) in enumerate(rows[n:n+10]):
            d.text((2,r*104),f"{k} #{i} | {v['yr']} | {v['dur']}s | {v['t'][:150]}",fill='black')
            for j,o in enumerate(fr):
                try: s.paste(Image.open(o),(j*120,r*104+13))
                except Exception: pass
        s.save(f'out/sheets/vs_{n//10:02d}.jpg',quality=55)
def phase_cut2():
    cuts=json.load(open('cuts.json')); os.makedirs('out/video',exist_ok=True); os.makedirs('/tmp/v',exist_ok=True)
    for k,segs in cuts.items():
        out=f'out/video/{k}.mp4'; parts=[]
        if os.path.exists(out): continue
        for j,(i,ss,dd) in enumerate(segs):
            v=DATA['videos'][k][i]; f=f'/tmp/v/{k}_{i}.webm'; o=f'/tmp/v/{k}_p{j}.mp4'
            if not dl(v,f,200_000_000): continue
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f,'-t',str(dd),'-an','-vf','scale=640:480:force_original_aspect_ratio=increase,crop=640:480,fps=24,setsar=1','-c:v','libx264','-crf','30','-preset','slow','-pix_fmt','yuv420p',o],timeout=900,check=False)
            if os.path.exists(o) and os.path.getsize(o)>5000: parts.append(o)
            time.sleep(1)
        if parts:
            open(f'/tmp/{k}.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
            subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'/tmp/{k}.txt','-c','copy','-movflags','+faststart',out],check=False)
        log('cut',k,len(parts),os.path.getsize(out) if os.path.exists(out) else 0)

def itx(en):
    d=api('en.wikipedia.org',action='query',prop='langlinks',lllang='it',lllimit=5,titles=en,redirects=1)
    try: it=d['query']['pages'][0]['langlinks'][0]['title']
    except Exception: return None
    time.sleep(0.3)
    d=api('it.wikipedia.org',action='query',prop='extracts',explaintext=1,exsectionformat='wiki',titles=it,redirects=1)
    try: x=d['query']['pages'][0]['extract']
    except Exception: return None
    return {'t':it,'x':x[:9000]}
def phase_wiki():
    W={'teams':{},'cities':{}}
    for tid,name,lg in json.load(open('teams-min.json')):
        en=name.replace('St Louis','St. Louis')
        if name=='Texas Rangers': en='Texas Rangers (baseball)'
        W['teams'][tid]=itx(en); log('wiki',tid,bool(W['teams'][tid])); time.sleep(0.4)
    for k,title in CITY.items():
        W['cities'][k]=itx(title); log('wikic',k,bool(W['cities'][k])); time.sleep(0.4)
    json.dump(W,open('out/wiki.json','w'),ensure_ascii=False)
ph=open('run.txt').read().split()[0]; log('=== phase',ph,time.strftime('%H:%M:%S'))
try:
    if ph=='media': phase_sheets()
    elif ph=='cut': phase_cut2()
    elif ph=='wiki': phase_wiki()
except Exception as e:
    import traceback; log('ERROR',traceback.format_exc()[-600:])
log('=== end',time.strftime('%H:%M:%S'))
