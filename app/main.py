import os, json, secrets, hashlib, hmac, re, time, base64
from pathlib import Path
from datetime import datetime, timezone
from typing import Literal
from urllib.parse import urlparse
from io import BytesIO
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Response, UploadFile, File, Depends
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import create_engine, String, Text, Integer, select, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from PIL import Image, ImageOps
from app.project_catalog import BUNDLED_PROJECT_IMAGES
from app.project_seed import find_duplicate_project, seed_portfolio_projects

DEFAULT_LOGO='/static/images/brand/axiora-software-studio-logo.png'

BASE = Path(os.getenv('DATA_DIR','./data')).resolve(); BASE.mkdir(parents=True,exist_ok=True)
UPLOADS = BASE/'uploads'; UPLOADS.mkdir(exist_ok=True)
DB_URL=os.getenv('DATABASE_URL',f'sqlite:///{BASE}/axiora.db')
engine=create_engine(DB_URL, pool_pre_ping=True, connect_args={'check_same_thread':False} if DB_URL.startswith('sqlite') else {})
COOKIE='axiora_session'; SECURE=os.getenv('COOKIE_SECURE','false').lower()=='true'
class Base(DeclarativeBase): pass
class Record(Base):
    __tablename__='records'
    id: Mapped[int]=mapped_column(primary_key=True)
    kind: Mapped[str]=mapped_column(String(32),index=True)
    payload: Mapped[str]=mapped_column(Text)
    created: Mapped[int]=mapped_column(Integer,default=lambda:int(time.time()))
class User(Base):
    __tablename__='users'
    id: Mapped[int]=mapped_column(primary_key=True)
    email: Mapped[str]=mapped_column(String(254),unique=True,index=True)
    name: Mapped[str]=mapped_column(String(160))
    password: Mapped[str]=mapped_column(Text)
    role: Mapped[str]=mapped_column(String(16))
class LoginSession(Base):
    __tablename__='login_sessions'
    token: Mapped[str]=mapped_column(String(64),primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey('users.id'),index=True)
    expires: Mapped[int]=mapped_column(Integer)

def password_hash(password,salt=None):
    salt=salt or secrets.token_hex(16)
    return salt+':'+hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600_000).hex()
def password_ok(password,encoded):
    return hmac.compare_digest(password_hash(password,encoded.split(':')[0]),encoded)
def digest(token): return hashlib.sha256(token.encode()).hexdigest()
def db():
    with Session(engine) as s: yield s

def current(request:Request,s:Session=Depends(db)):
    token=request.cookies.get(COOKIE)
    obj=s.get(LoginSession,digest(token)) if token else None
    if not obj or obj.expires<int(time.time()): raise HTTPException(401,'Please sign in')
    user=s.get(User,obj.user_id)
    if not user: raise HTTPException(401,'Please sign in')
    return user

def admin(user:User=Depends(current)):
    if user.role!='admin': raise HTTPException(403,'Admin access required')
    return user

def safe_url(value, *, image=False):
    if not value: return ''
    if image and value in (BUNDLED_PROJECT_IMAGES|{DEFAULT_LOGO}): return value
    if image and re.fullmatch(r'/api/media/[a-f0-9]{32}\.webp',value): return value
    p=urlparse(value)
    if p.scheme not in ('http','https') or not p.hostname or p.username or p.password: raise ValueError('Use a valid HTTP(S) URL')
    return value

class Content(BaseModel):
    name: str=Field(min_length=1,max_length=180)
    name_ar: str=Field(default='',max_length=180)
    description: str=Field(default='',max_length=15000)
    description_ar: str=Field(default='',max_length=15000)
    category: str=Field(default='',max_length=180)
    category_ar: str=Field(default='',max_length=180)
    image: str=Field(default='',max_length=2000)
    url: str=Field(default='',max_length=2000)
    extra: str=Field(default='',max_length=2000)
    extra_ar: str=Field(default='',max_length=2000)
    featured: bool=False
    published: bool=True
    order: int=Field(default=0,ge=0,le=99999)
    @field_validator('image')
    @classmethod
    def image_url(cls,v): return safe_url(v,image=True)
    @field_validator('url')
    @classmethod
    def website_url(cls,v): return safe_url(v)
class Settings(BaseModel):
    brand:str=Field(default='AXIORA',min_length=1,max_length=80)
    headline:str=Field(default='We build digital solutions that create real impact.',max_length=220)
    headline_ar:str=Field(default='نبني حلولاً رقمية تصنع أثراً حقيقياً.',max_length=220)
    intro:str=Field(default='Software engineering, design and AI — built around your business.',max_length=2000)
    intro_ar:str=Field(default='هندسة البرمجيات والتصميم والذكاء الاصطناعي لتطوير أعمالك.',max_length=2000)
    about:str=Field(default='We turn ideas into secure, scalable digital products.',max_length=8000)
    about_ar:str=Field(default='نحوّل الأفكار إلى منتجات رقمية آمنة وقابلة للتوسع.',max_length=8000)
    email:str=Field(default='',max_length=254)
    phone:str=Field(default='',max_length=80)
    address:str=Field(default='',max_length=250)
    address_ar:str=Field(default='',max_length=250)
    logo:str=Field(default=DEFAULT_LOGO,max_length=2000)
    hero:str=Field(default='',max_length=2000)
    linkedin:str=Field(default='',max_length=2000)
    github:str=Field(default='',max_length=2000)
    instagram:str=Field(default='',max_length=2000)
    @field_validator('logo','hero')
    @classmethod
    def img(cls,v): return safe_url(v,image=True)
    @field_validator('linkedin','github','instagram')
    @classmethod
    def link(cls,v): return safe_url(v)
class Login(BaseModel):
    email:str=Field(min_length=3,max_length=254)
    password:str=Field(min_length=1,max_length=256)
class Account(Login):
    name:str=Field(min_length=1,max_length=160)
    password:str=Field(min_length=10,max_length=256)
class Inquiry(BaseModel):
    name:str=Field(min_length=2,max_length=160)
    email:str=Field(min_length=3,max_length=254)
    phone:str=Field(default='',max_length=80)
    service:str=Field(default='',max_length=200)
    budget:str=Field(default='',max_length=100)
    message:str=Field(min_length=10,max_length=5000)
    @field_validator('email')
    @classmethod
    def email_check(cls,v):
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',v): raise ValueError('Invalid email')
        return v
class Status(BaseModel): status:Literal['new','reviewing','accepted','closed']
class Work(BaseModel):
    client_id:int
    name:str=Field(min_length=1,max_length=180)
    description:str=Field(default='',max_length=5000)
    status:Literal['planning','design','development','testing','delivered']='planning'
    progress:int=Field(default=0,ge=0,le=100)
    due:str=Field(default='',max_length=30)
    url:str=Field(default='',max_length=2000)
    @field_validator('url')
    @classmethod
    def link(cls,v): return safe_url(v)
class Message(BaseModel): text:str=Field(min_length=1,max_length=4000)
KINDS={'clients','projects','services','products','articles','jobs','team','testimonials','technologies'}

def row(r): return {'id':r.id,**json.loads(r.payload),'created':r.created}
def records(s,kind): return [row(r) for r in s.scalars(select(Record).where(Record.kind==kind).order_by(Record.id.desc()))]
def get_record(s,kind,id):
    r=s.get(Record,id)
    if not r or r.kind!=kind: raise HTTPException(404,'Not found')
    return r
def create(s,kind,data):
    r=Record(kind=kind,payload=json.dumps(data,ensure_ascii=False)); s.add(r); s.commit(); s.refresh(r); return row(r)
def update(s,r,data):
    r.payload=json.dumps(data,ensure_ascii=False); s.commit(); s.refresh(r); return row(r)
def kind_check(kind):
    if kind not in KINDS: raise HTTPException(404,'Unknown collection')
def settings(s):
    rows=records(s,'settings'); return Settings().model_dump() | ({k:v for k,v in rows[0].items() if k not in ('id','created')} if rows else {})

SERVICES=[('Web development','تطوير المواقع','Secure, scalable websites and web applications.','مواقع وتطبيقات ويب آمنة وقابلة للتوسع.','web'),('Mobile applications','تطبيقات الموبايل','Intuitive mobile experiences for iOS and Android.','تطبيقات مميزة لنظامي Android وiOS.','mobile'),('AI solutions','الذكاء الاصطناعي','Intelligent automation, assistants and data solutions.','أتمتة ذكية ومساعدات ذكية وحلول البيانات.','ai'),('Cloud & DevOps','الحوسبة السحابية','Reliable infrastructure and deployment pipelines.','بنية تحتية موثوقة ونشر مستمر.','cloud'),('UI/UX design','تصميم الواجهات','Human-centered design and design systems.','تصميم يركز على المستخدم وأنظمة التصميم.','design'),('Business systems','الأنظمة الإدارية','Custom CRM, ERP and workflow applications.','أنظمة إدارية مخصصة لإدارة الأعمال.','business')]
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        email=os.getenv('ADMIN_EMAIL','admin@axiora.local').lower(); pw=os.getenv('ADMIN_PASSWORD','')
        if not s.scalar(select(User).where(User.role=='admin')):
            if len(pw)<12 or pw.startswith('REPLACE_WITH_'): raise RuntimeError('Set ADMIN_PASSWORD to at least 12 characters before first startup.')
            s.add(User(email=email,name='AXIORA Admin',role='admin',password=password_hash(pw))); s.commit()
            for i,(n,na,d,da,c) in enumerate(SERVICES): create(s,'services',Content(name=n,name_ar=na,description=d,description_ar=da,category=c,order=i).model_dump())
            for i,n in enumerate(['HTML5','CSS3','JavaScript','Python','FastAPI','SQLite','PostgreSQL']): create(s,'technologies',Content(name=n,order=i).model_dump())
    seed_portfolio_projects(engine,Record)
    yield
class TextCompressionMiddleware:
    """Compress HTML/JSON/CSS/JS, not already compressed image assets."""
    def __init__(self, app):
        self.app = app
        self.compressed = GZipMiddleware(app, minimum_size=1024, compresslevel=4)

    async def __call__(self, scope, receive, send):
        path = scope.get('path', '')
        if scope['type'] != 'http' or path.startswith('/api/media/') or Path(path).suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.avif', '.gif', '.ico', '.woff', '.woff2'}:
            await self.app(scope, receive, send)
        else:
            await self.compressed(scope, receive, send)

app=FastAPI(title='AXIORA API',lifespan=lifespan)
app.add_middleware(TextCompressionMiddleware)
app.mount('/api/media',StaticFiles(directory=UPLOADS),name='media')
@app.middleware('http')
async def protection(request:Request,call_next):
    if request.method not in ('GET','HEAD','OPTIONS'):
        origin=request.headers.get('origin')
        if origin:
            allowed={os.getenv('PUBLIC_ORIGIN','http://localhost:8000').rstrip('/'),'http://127.0.0.1:8000','http://localhost:8000'}
            if origin.rstrip('/') not in allowed: return Response('Origin not allowed',status_code=403)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    path=request.url.path
    if path.startswith(('/api/admin','/api/portal','/api/auth')) or path in ('/admin','/portal'):
        response.headers['Cache-Control']='no-store'
    elif request.method in ('GET','HEAD') and response.status_code in (200,206,304):
        if path.startswith('/static/'):
            if re.fullmatch(r'/static/fonts/[a-z0-9/-]+\.[a-f0-9]{12}\.woff2',path):
                response.headers['Cache-Control']='public, max-age=31536000, immutable'
                response.headers['Content-Type']='font/woff2'
                return response
            # Unversioned files remain revalidatable after deployment. Versioned
            # CSS/JS are cached longer; their URL changes when the source changes.
            versioned=bool(request.query_params.get('v')) and Path(path).suffix in ('.css','.js')
            response.headers['Cache-Control']='public, max-age='+('604800' if versioned else '3600')
        elif path.startswith('/api/media/'):
            response.headers['Cache-Control']='private, max-age=3600'
        elif 'text/html' in response.headers.get('content-type',''):
            # Language varies by cookie. Do not cache HTML in a shared proxy.
            response.headers['Cache-Control']='private, no-cache'
    return response
@app.get('/api/health')
def health(): return {'ok':True}
def public_data(s, kinds):
    # One round trip rather than querying every collection separately.
    # Select only the collections needed by the page. Private records never enter it.
    kinds=set(kinds)&KINDS
    result={kind:[] for kind in KINDS}
    result['settings']=Settings().model_dump()
    found_settings=False
    query=select(Record).where(Record.kind.in_(kinds|{'settings'})).order_by(Record.id.desc())
    for record in s.scalars(query):
        if record.kind=='settings':
            if not found_settings:
                result['settings'].update(json.loads(record.payload))
                found_settings=True
        else:
            item=row(record)
            if item.get('published'):
                result[record.kind].append(item)
    for kind in kinds:
        result[kind].sort(key=lambda x:(x.get('order',0),-x['id']))
    return result

@app.get('/api/public')
def public(s:Session=Depends(db)):
    return public_data(s,KINDS)
@app.post('/api/inquiries',status_code=201)
def inquiry(data:Inquiry,s:Session=Depends(db)):
    create(s,'inquiries',data.model_dump()|{'status':'new'}); return {'ok':True}
@app.post('/api/auth/login')
def login(data:Login,response:Response,s:Session=Depends(db)):
    u=s.scalar(select(User).where(User.email==data.email.lower().strip()))
    if not u or not password_ok(data.password,u.password): raise HTTPException(401,'Incorrect email or password')
    token=secrets.token_urlsafe(32); expiry=int(time.time())+86400
    s.add(LoginSession(token=digest(token),user_id=u.id,expires=expiry)); s.commit()
    response.set_cookie(COOKIE,token,max_age=86400,httponly=True,secure=SECURE,samesite='strict',path='/')
    return {'id':u.id,'name':u.name,'email':u.email,'role':u.role}
@app.get('/api/auth/me')
def me(u:User=Depends(current)): return {'id':u.id,'name':u.name,'email':u.email,'role':u.role}
@app.post('/api/auth/logout')
def logout(request:Request,response:Response,s:Session=Depends(db)):
    token=request.cookies.get(COOKIE); obj=s.get(LoginSession,digest(token)) if token else None
    if obj: s.delete(obj); s.commit()
    response.delete_cookie(COOKIE,path='/'); return {'ok':True}
@app.get('/api/admin/overview')
def overview(_:User=Depends(admin),s:Session=Depends(db)):
    return {**{k:len(records(s,k)) for k in KINDS|{'inquiries','work'}},'new_inquiries':sum(x['status']=='new' for x in records(s,'inquiries'))}
@app.get('/api/admin/settings')
def admin_settings(_:User=Depends(admin),s:Session=Depends(db)): return settings(s)
@app.put('/api/admin/settings')
def save_settings(data:Settings,_:User=Depends(admin),s:Session=Depends(db)):
    r=s.scalar(select(Record).where(Record.kind=='settings')); return update(s,r,data.model_dump()) if r else create(s,'settings',data.model_dump())
@app.post('/api/admin/upload')
async def upload(file:UploadFile=File(...),_:User=Depends(admin)):
    raw=await file.read(8*1024*1024+1)
    if len(raw)>8*1024*1024: raise HTTPException(413,'Maximum file size is 8 MB')
    try:
        with Image.open(BytesIO(raw)) as im:
            if im.format not in ('JPEG','PNG','WEBP') or im.width*im.height>24_000_000: raise ValueError()
            im=ImageOps.exif_transpose(im); im.thumbnail((1800,1800)); im=im.convert('RGBA' if 'A' in im.getbands() else 'RGB')
            filename=secrets.token_hex(16)+'.webp'; im.save(UPLOADS/filename,'WEBP',quality=88)
    except (OSError,ValueError,Image.DecompressionBombError): raise HTTPException(400,'Only valid PNG, JPEG or WebP images are supported')
    return {'url':'/api/media/'+filename}
@app.get('/api/admin/content/{kind}')
def list_content(kind:str,_:User=Depends(admin),s:Session=Depends(db)): kind_check(kind); return records(s,kind)
@app.post('/api/admin/content/{kind}',status_code=201)
def add_content(kind:str,data:Content,_:User=Depends(admin),s:Session=Depends(db)):
    kind_check(kind)
    if kind=='projects' and find_duplicate_project(s,Record,data.model_dump()):
        raise HTTPException(409,'A portfolio project with this URL or name already exists.')
    return create(s,kind,data.model_dump())
@app.put('/api/admin/content/{kind}/{id}')
def edit_content(kind:str,id:int,data:Content,_:User=Depends(admin),s:Session=Depends(db)):
    kind_check(kind)
    record=get_record(s,kind,id)
    if kind=='projects' and find_duplicate_project(s,Record,data.model_dump(),exclude_id=id):
        raise HTTPException(409,'A portfolio project with this URL or name already exists.')
    return update(s,record,data.model_dump())
@app.delete('/api/admin/content/{kind}/{id}')
def delete_content(kind:str,id:int,_:User=Depends(admin),s:Session=Depends(db)): kind_check(kind); s.delete(get_record(s,kind,id)); s.commit(); return {'ok':True}
@app.get('/api/admin/inquiries')
def inquiries(_:User=Depends(admin),s:Session=Depends(db)): return records(s,'inquiries')
@app.patch('/api/admin/inquiries/{id}')
def inquiry_status(id:int,data:Status,_:User=Depends(admin),s:Session=Depends(db)):
    r=get_record(s,'inquiries',id); return update(s,r,json.loads(r.payload)|data.model_dump())
@app.get('/api/admin/accounts')
def accounts(_:User=Depends(admin),s:Session=Depends(db)):
    return [{'id':u.id,'name':u.name,'email':u.email} for u in s.scalars(select(User).where(User.role=='client'))]
@app.post('/api/admin/accounts',status_code=201)
def account(data:Account,_:User=Depends(admin),s:Session=Depends(db)):
    email=data.email.lower().strip()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise HTTPException(422,'Invalid email')
    if s.scalar(select(User).where(User.email==email)): raise HTTPException(409,'Email already in use')
    u=User(email=email,name=data.name,role='client',password=password_hash(data.password)); s.add(u); s.commit(); s.refresh(u); return {'id':u.id,'name':u.name,'email':u.email}
@app.put('/api/admin/accounts/{id}')
def edit_account(id:int,data:Account,_:User=Depends(admin),s:Session=Depends(db)):
    u=s.get(User,id)
    if not u or u.role!='client': raise HTTPException(404,'Client not found')
    email=data.email.lower().strip()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise HTTPException(422,'Invalid email')
    other=s.scalar(select(User).where(User.email==email))
    if other and other.id!=id: raise HTTPException(409,'Email already in use')
    u.name=data.name; u.email=email; u.password=password_hash(data.password)
    for session in s.scalars(select(LoginSession).where(LoginSession.user_id==id)): s.delete(session)
    s.commit(); return {'id':u.id,'name':u.name,'email':u.email}
@app.get('/api/admin/work')
def work_all(_:User=Depends(admin),s:Session=Depends(db)): return records(s,'work')
def check_client(s,id):
    u=s.get(User,id)
    if not u or u.role!='client': raise HTTPException(422,'Select a valid client')
@app.post('/api/admin/work',status_code=201)
def work_add(data:Work,_:User=Depends(admin),s:Session=Depends(db)): check_client(s,data.client_id); return create(s,'work',data.model_dump())
@app.put('/api/admin/work/{id}')
def work_edit(id:int,data:Work,_:User=Depends(admin),s:Session=Depends(db)): check_client(s,data.client_id); return update(s,get_record(s,'work',id),data.model_dump())
@app.delete('/api/admin/work/{id}')
def work_delete(id:int,_:User=Depends(admin),s:Session=Depends(db)):
    r=get_record(s,'work',id)
    for item in records(s,'messages'):
        if item['work_id']==id: s.delete(get_record(s,'messages',item['id']))
    s.delete(r); s.commit(); return {'ok':True}
@app.get('/api/portal/work')
def my_work(u:User=Depends(current),s:Session=Depends(db)):
    return [x for x in records(s,'work') if u.role=='admin' or x['client_id']==u.id]
def authorize_work(s,id,u):
    r=row(get_record(s,'work',id))
    if u.role!='admin' and r['client_id']!=u.id: raise HTTPException(404,'Not found')
@app.get('/api/portal/work/{id}/messages')
def messages(id:int,u:User=Depends(current),s:Session=Depends(db)):
    authorize_work(s,id,u); return list(reversed([x for x in records(s,'messages') if x['work_id']==id]))
@app.post('/api/portal/work/{id}/messages',status_code=201)
def message(id:int,data:Message,u:User=Depends(current),s:Session=Depends(db)):
    authorize_work(s,id,u); return create(s,'messages',data.model_dump()|{'work_id':id,'sender':u.name,'role':u.role})


# Server-rendered frontend (no Node.js or build step).
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
HERE=Path(__file__).resolve().parent
app.mount('/static',StaticFiles(directory=HERE/'static'),name='static')
templates=Jinja2Templates(directory=HERE/'templates')

# Presentation helpers only: stored records and upload paths are never rewritten.
def media_url(value):
    value=str(value or '').strip().replace('\\','/')
    if not value or any(c in value for c in ('\r','\n','\x00')): return ''
    try: parsed=urlparse(value)
    except ValueError: return ''
    if parsed.scheme in ('http','https') and parsed.hostname and not (parsed.username or parsed.password):
        if parsed.hostname in ('localhost','127.0.0.1') and parsed.path.startswith('/api/media/'):
            return parsed.path
        return value
    if parsed.scheme or parsed.netloc or '..' in parsed.path.split('/'): return ''
    path=parsed.path.lstrip('/')
    if path.startswith(('static/','api/media/')):
        original='/'+path
        if original in BUNDLED_PROJECT_IMAGES and original.endswith('.png'):
            optimized=original[:-4]+'.webp'
            if (HERE/optimized.removeprefix('/')).is_file(): return optimized
        return original
    for prefix in ('data/uploads/','uploads/','media/'):
        if path.startswith(prefix): return '/api/media/'+path[len(prefix):]
    if re.fullmatch(r'[a-f0-9]{32}\.webp',path): return '/api/media/'+path
    return ''

def public_link(value):
    value=str(value or '').strip()
    try: parsed=urlparse(value)
    except ValueError: return ''
    return value if parsed.scheme in ('http','https') and parsed.hostname and not (parsed.username or parsed.password) else ''

def content_details(obj,ar=False):
    raw=(obj.get('extra_ar') if ar else '') or obj.get('extra','')
    try:
        structured=json.loads(raw)
    except (ValueError,TypeError):
        structured=None
    allowed={'text','overview','objectives','solution','features','technologies','screenshots','experience','biography','published_at'}
    if isinstance(structured,dict):
        result={k:v for k,v in structured.items() if k in allowed and isinstance(v,(str,list))}
        for k in ('features','technologies','screenshots'):
            if k in result:
                result[k]=[v for v in (result[k] if isinstance(result[k],list) else result[k].split(',')) if isinstance(v,str) and v.strip()]
        for k in ('text','overview','objectives','solution','experience','biography','published_at'):
            if k in result and not isinstance(result[k],str): result.pop(k)
        return result
    return {'text':raw}

def monogram(name):
    parts=str(name or 'A').split()
    return ''.join(p[0] for p in (parts[:1] if len(parts)==1 else [parts[0],parts[-1]])).upper()

def content_date(value):
    try:
        if isinstance(value,(int,float)): return datetime.fromtimestamp(value,timezone.utc).strftime('%Y-%m-%d')
        return datetime.fromisoformat(str(value).replace('Z','+00:00')).strftime('%Y-%m-%d')
    except (ValueError,TypeError,OverflowError,OSError): return ''

def reading_minutes(obj,ar=False):
    extra=content_details(obj,ar)
    sections=[(obj.get('description_ar') if ar else '') or obj.get('description','')]
    sections.extend(extra.get(k,'') for k in ('text','overview','objectives','solution'))
    sections.extend(extra.get('features',[]))
    text=' '.join(str(section) for section in sections)
    return max(1,(len(text.split())+199)//200)

def static_version(name):
    file=HERE/'static'/name
    return hashlib.sha256(file.read_bytes()).hexdigest()[:12]

ASSET_VERSIONS={name:static_version(name) for name in ('fonts.css','editorial.css','branding.css','workspace.css','site.js','theme-init.js')}

def asset_url(name):
    return '/static/'+name+'?v='+ASSET_VERSIONS[name]

# Small built-in vector assets arrive with the HTML instead of waiting for another HTTP request.
def inline_logo(theme):
    svg=HERE/'static/images/brand'/f'axiora-horizontal-{theme}.svg'
    return 'data:image/svg+xml;base64,'+base64.b64encode(svg.read_bytes()).decode('ascii')

inline_icons=(HERE/'static/icons.svg').read_text(encoding='utf-8').replace('id="','id="ax-icon-').replace(
    '<svg ', '<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute;overflow:hidden;pointer-events:none" ',1)
templates.env.globals.update(inline_logo=inline_logo,inline_icons=inline_icons)

templates.env.globals.update(asset_url=asset_url,theme_bootstrap=(HERE/'static/theme-init.js').read_text(encoding='utf-8'),font_preloads=json.loads((HERE/'static/fonts/manifest.json').read_text(encoding='utf-8'))['preload'],media_url=media_url,public_link=public_link,details=content_details,monogram=monogram,content_date=content_date,reading_minutes=reading_minutes,default_logo=DEFAULT_LOGO)
PAGES={'services':'services','portfolio':'projects','products':'products','blog':'articles','careers':'jobs','clients':'clients','about':None,'contact':None,'request':None,'privacy':None,'admin':None,'portal':None}
@app.get('/',response_class=HTMLResponse,include_in_schema=False)
@app.get('/{page}',response_class=HTMLResponse,include_in_schema=False)
@app.get('/{page}/{item_id:int}',response_class=HTMLResponse,include_in_schema=False)
def web_page(request:Request,page:str='home',item_id:int|None=None,s:Session=Depends(db)):
    if page in ('products','technologies'):
        lang=request.query_params.get('lang')
        destination='/portfolio' if page=='products' else '/services'
        return RedirectResponse(destination+('?lang='+lang if lang in ('ar','en') else ''),status_code=307)
    if page!='home' and page not in PAGES: raise HTTPException(404,'Page not found')
    kind=PAGES.get(page); item=None
    # The footer needs services and clients; admin and portal need only branding.
    needed=set() if page in ('admin','portal') else {'services','clients'}
    if page=='home': needed.update({'projects','testimonials','articles'})
    elif page=='about': needed.add('team')
    elif kind: needed.add(kind)
    data=public_data(s,needed)
    if item_id is not None:
        if not kind: raise HTTPException(404,'Page not found')
        item=next((x for x in data[kind] if x['id']==item_id),None)
        if not item: raise HTTPException(404,'Page not found')
    ar=request.query_params.get('lang',request.cookies.get('axiora_lang','en'))=='ar'
    def t(en,arabic): return arabic if ar else en
    def loc(obj,key): return (obj.get(key+'_ar') if ar else None) or obj.get(key,'')
    response=templates.TemplateResponse(request=request,name='site.html',context=dict(page=page,item=item,kind=kind,data=data,settings=data['settings'],ar=ar,t=t,loc=loc,year=datetime.now(timezone.utc).year))
    if request.query_params.get('lang') in ('ar','en'): response.set_cookie('axiora_lang','ar' if ar else 'en',max_age=31536000,samesite='lax')
    return response
