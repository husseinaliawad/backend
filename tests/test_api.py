import os, tempfile, io
from pathlib import Path
os.environ['DATA_DIR']=tempfile.mkdtemp(prefix='axiora-test-')
os.environ['DATABASE_URL']='sqlite:///'+str(Path(os.environ['DATA_DIR'])/'test.db')
os.environ['ADMIN_EMAIL']='admin@example.com'
os.environ['ADMIN_PASSWORD']='A-test-password-2026'
from fastapi.testclient import TestClient
from PIL import Image
from app.main import app

def test_end_to_end():
    with TestClient(app) as c:
        assert c.get('/api/health').json()=={'ok':True}
        assert c.get('/api/admin/overview').status_code==401
        public=c.get('/api/public').json(); assert len(public['services'])==6
        assert not public['clients'] and not public['projects']
        assert c.post('/api/auth/login',json={'email':'admin@example.com','password':'wrong'}).status_code==401
        assert c.post('/api/auth/login',json={'email':'admin@example.com','password':'A-test-password-2026'}).status_code==200
        assert c.get('/api/auth/me').json()['role']=='admin'
        img=io.BytesIO(); Image.new('RGB',(32,32),'blue').save(img,'PNG'); img.seek(0)
        upload=c.post('/api/admin/upload',files={'file':('logo.png',img,'image/png')}); assert upload.status_code==200,upload.text
        url=upload.json()['url']; assert c.get(url).status_code==200
        assert c.post('/api/admin/upload',files={'file':('bad.png',b'not an image','image/png')}).status_code==400
        client=c.post('/api/admin/content/clients',json={'name':'Test Client','image':url}).json(); cid=client['id']
        assert c.put(f'/api/admin/content/clients/{cid}',json={'name':'Updated Client','name_ar':'عميل','image':url}).status_code==200
        assert c.get('/api/public').json()['clients'][0]['name']=='Updated Client'
        p=c.post('/api/admin/content/projects',json={'name':'Website','url':'https://example.com','image':url,'featured':True}).json(); pid=p['id']
        assert c.get('/api/public').json()['projects'][0]['url']=='https://example.com'
        assert c.put(f'/api/admin/content/projects/{pid}',json={'name':'Website','published':False}).status_code==200
        assert not c.get('/api/public').json()['projects']
        assert c.post('/api/admin/content/projects',json={'name':'bad','url':'javascript:alert(1)'}).status_code==422
        assert c.put('/api/admin/settings',json={'brand':'AXIORA TEST','headline':'Test headline'}).status_code==200
        assert c.get('/api/public').json()['settings']['brand']=='AXIORA TEST'
        assert c.post('/api/inquiries',json={'name':'Visitor','email':'visitor@example.com','message':'Need a website please.'}).status_code==201
        req=c.get('/api/admin/inquiries').json()[0]; assert c.patch(f'/api/admin/inquiries/{req["id"]}',json={'status':'reviewing'}).status_code==200
        a=c.post('/api/admin/accounts',json={'name':'Client A','email':'a@example.com','password':'ClientPassword-A'}).json()
        b=c.post('/api/admin/accounts',json={'name':'Client B','email':'b@example.com','password':'ClientPassword-B'}).json()
        w=c.post('/api/admin/work',json={'name':'Private project','client_id':a['id'],'progress':45}).json(); wid=w['id']
        assert c.post(f'/api/portal/work/{wid}/messages',json={'text':'Admin message'}).status_code==201
        assert c.post('/api/admin/content/clients',headers={'Origin':'https://untrusted.example'},json={'name':'blocked'}).status_code==403
        c.post('/api/auth/logout'); assert c.get('/api/admin/overview').status_code==401
        assert c.post('/api/auth/login',json={'email':'b@example.com','password':'ClientPassword-B'}).status_code==200
        assert c.get('/api/portal/work').json()==[]
        assert c.get(f'/api/portal/work/{wid}/messages').status_code==404
        assert c.get('/api/admin/overview').status_code==403
        c.post('/api/auth/logout'); c.post('/api/auth/login',json={'email':'a@example.com','password':'ClientPassword-A'})
        assert c.get('/api/portal/work').json()[0]['progress']==45
        assert c.post(f'/api/portal/work/{wid}/messages',json={'text':'Client reply'}).status_code==201
        assert len(c.get(f'/api/portal/work/{wid}/messages').json())==2
        c.post('/api/auth/logout'); c.post('/api/auth/login',json={'email':'admin@example.com','password':'A-test-password-2026'})
        assert c.delete(f'/api/admin/content/clients/{cid}').status_code==200
        assert c.delete(f'/api/admin/content/projects/{pid}').status_code==200
        assert c.delete(f'/api/admin/work/{wid}').status_code==200
