import json, re, subprocess, math, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).resolve().parents[1]; W,H,FPS=1920,1080,24
data=json.loads((P/'project/timing-v2.json').read_text()); words=data['words']; duration=182.2
for w in words:
 w['start_time']+=0.8; w['end_time']+=0.8
def norm(s): return re.sub(r'[^\w]','',s).lower()
plain=(P/'project/narracao-v2.txt').read_text().split()
assert len(plain)==len(words),(len(plain),len(words))
for token,w in zip(plain,words):
 assert norm(token)==norm(w['text']),(token,w)
 w['display']=token
def anchor(phrase):
 tokens=[norm(s) for s in phrase.split()]
 for i in range(len(words)-len(tokens)+1):
  if [norm(w['text']) for w in words[i:i+len(tokens)]]==tokens:return words[i]['start_time']
 raise ValueError(phrase)
scenes=[
(0,'piscina',''),
(anchor('Em Marechal Deodoro'),'local-aereo','Fotografia do local'),
(anchor('Um projeto da Brasil'),'portaria-aerea',''),
(anchor('Os terrenos residenciais'),'implantacao',''),
(anchor('A implantação prevê'),'implantacao',''),
(anchor('A natureza ocupa'),'caminhada',''),
(anchor('São mais de vinte'),'pergolado',''),
(anchor('Para o lazer'),'lazer',''),
(anchor('Piscinas adulto'),'piscina-infantil',''),
(anchor('Para quem gosta'),'academia',''),
(anchor('quadra de tênis'),'tenis',''),
(anchor('campos de futebol'),'esportes',''),
(anchor('Os encontros'),'salao-festas',''),
(anchor('ambientes gourmet'),'gourmet',''),
(anchor('Para as crianças'),'brinquedoteca',''),
(anchor('Para os pets'),'pet',''),
(anchor('A praticidade'),'market',''),
(anchor('O projeto de segurança'),'portaria',''),
(anchor('Tudo isso'),'local-aereo','Fotografia do local'),
(anchor('Se você está'),'salao-externo',''),
(anchor('Eu sou Diego'),'end',''),
(anchor('Buriti Garden Prime. Espaço'),'end','')
]
# One complete subtitle track aligned to the generated master, at its original speed.
groups=[]; group=[]
for i,w in enumerate(words):
 group.append(w)
 text=' '.join(x['display'] for x in group)
 end=bool(re.search(r'[.!?]$',w['display']))
 nextlen=len(text)+(1+len(words[i+1]['display']) if i+1<len(words) else 0)
 if end or nextlen>76 or (w['end_time']-group[0]['start_time']>4.5 and w['display'].endswith(',')) or i==len(words)-1:
  groups.append(group);group=[]
def vtttime(t):
 ms=round(t*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
def asstime(t):
 cs=round(t*100);return f'{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}'
vtt=['WEBVTT','']; ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','WrapStyle: 0','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Default,DejaVu Sans,42,&H00FFFFFF,&H00FFFFFF,&H00152319,&H90152319,0,0,0,0,100,100,0,0,3,1,0,2,180,180,65,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
cues=[]
for n,g in enumerate(groups):
 start=g[0]['start_time'];end=min(g[-1]['end_time']+.18,groups[n+1][0]['start_time'] if n+1<len(groups) else duration)
 text=' '.join(w['display'] for w in g);lines=textwrap.wrap(text,43,break_long_words=False,break_on_hyphens=False)
 if len(lines)>2:lines=textwrap.wrap(text,48,break_long_words=False,break_on_hyphens=False)
 assert len(lines)<=2
 vtt += [str(n+1),vtttime(start)+' --> '+vtttime(end),'\n'.join(lines),'']
 ass.append('Dialogue: 0,'+asstime(start)+','+asstime(end)+',Default,,0,0,0,,'+r'\N'.join(lines))
 cues.append({'start':start,'end':end,'text':text})
(P/'legendas.vtt').write_text('\n'.join(vtt));(P/'project/legendas.ass').write_text('\n'.join(ass));(P/'project/cues.json').write_text(json.dumps(cues,ensure_ascii=False))
serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'; sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
im=Image.new('RGB',(W,H),'#123b30');draw=ImageDraw.Draw(im)
draw.rectangle((110,130,180,134),fill='#d8c89e')
for text,xy,size,color,font in [
('BURITI GARDEN PRIME',(110,180),30,'#e7dcc4',sans),
('Seu próximo capítulo.',(110,265),88,'#f4f1e7',serif),
('Diego Lira',(110,445),66,'#f4f1e7',serif),
('Corretor de imóveis · CRECI-AL 8490',(115,535),28,'#d4dfcd',sans),
('WhatsApp',(115,640),26,'#d4dfcd',sans),
('(82) 98222-3895',(110,690),64,'#e7dcc4',sans),
('diegoliraimoveis.com.br',(115,785),28,'#d4dfcd',sans)]:
 draw.text(xy,text,font=ImageFont.truetype(font,size),fill=color)
# Genuine supplied perspective detail, contained on the right.
photo=Image.open(P/'assets/piscina.webp').convert('RGB')
ratio=max(600/photo.width,670/photo.height);photo=photo.resize((round(photo.width*ratio),round(photo.height*ratio)))
x=(photo.width-600)//2;y=(photo.height-670)//2;im.paste(photo.crop((x,y,x+600,y+670)),(1210,160))
im.save(P/'assets/end.png')
# Safe, modest image provenance label. Captions remain the primary text.
def run(args):
 r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode()[-3000:])
(P/'segments').mkdir(exist_ok=True)
entries=[]
def source(name): return P/'assets'/(name+('.png' if name=='end' else '.webp'))
def label_for(name,note):return note or ('Atendimento com Diego Lira' if name=='end' else 'Perspectiva artística · Imagem ilustrativa')
def still_filter(name,note):
 label=label_for(name,note)
 return f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps={FPS},settb=AVTB,setpts=PTS-STARTPTS,drawtext=fontfile={sans}:text='{label}':fontsize=20:fontcolor=white:box=1:boxcolor=0x123b30@0.75:boxborderw=9:x=60:y=44,format=yuv420p"
for i,(start,name,note) in enumerate(scenes):
 finish=scenes[i+1][0] if i+1<len(scenes) else duration
 a=round(start*FPS) if i else 0;b=round(finish*FPS) if i+1<len(scenes) else math.ceil(duration*FPS)
 frames=max(1,b-a-(6 if i else 0)-(6 if i+1<len(scenes) else 0))
 clip=P/'segments'/f'static-{i:02d}.mp4'
 run(['ffmpeg','-y','-v','error','-loop','1','-framerate',str(FPS),'-i',str(source(name)),'-vf',still_filter(name,note),'-frames:v',str(frames),'-c:v','libx264','-preset','ultrafast','-crf','22','-threads','2',str(clip)])
 entries.append(clip)
 if i+1<len(scenes):
  _,nname,nnote=scenes[i+1];trans=P/'segments'/f'transition-{i:02d}.mp4'
  filt=f"[0:v]{still_filter(name,note)}[a];[1:v]{still_filter(nname,nnote)}[b];[a][b]xfade=transition=fade:duration=0.5:offset=0,format=yuv420p[v]"
  run(['ffmpeg','-y','-v','error','-loop','1','-framerate',str(FPS),'-i',str(source(name)),'-loop','1','-framerate',str(FPS),'-i',str(source(nname)),'-filter_complex',filt,'-map','[v]','-frames:v','12','-r',str(FPS),'-c:v','libx264','-preset','ultrafast','-crf','22','-threads','2',str(trans)])
  entries.append(trans)
 print('static scene',i+1,'/',len(scenes),flush=True)
(P/'project/concat.txt').write_text('\n'.join("file '"+str(x)+"'" for x in entries))
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(P/'project/concat.txt'),'-i',str(P/'buriti-audio-aprovacao-v2.mp3'),'-i',str(P/'assets/logo.png'),'-filter_complex',"[0:v]ass="+str(P/'project/legendas.ass')+",drawbox=x=1424:y=24:w=460:h=150:color=0x123b30@0.28:t=fill[base];[2:v]scale=430:-1,format=rgba,lutrgb=r=255:g=255:b=255,colorchannelmixer=aa=0.76[mark];[base][mark]overlay=W-w-45:28:format=auto,format=yuv420p[v]",'-map','[v]','-map','1:a','-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf','24','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(P/'buriti-garden-prime-v3.mp4')])
(P/'project/review.json').write_text(json.dumps({'duration':duration,'fps':FPS,'width':W,'height':H,'listening_review':'not_performed','subtitle_source':'HeyGen generated speech word alignment','retiming':False,'voice':'Afonso - Warm & Resonant','voiceId':'9ce5f601f9e04382bb26141d5a3f839d','provenance':'User-supplied Buriti perspectives PDF and WhatsApp images','scenes':scenes},ensure_ascii=False,indent=2))
print('VIDEO_READY', (P/'buriti-garden-prime-v3.mp4').stat().st_size,flush=True)

