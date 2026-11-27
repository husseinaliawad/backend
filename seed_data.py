# -*- coding: utf-8 -*-
"""AXIORA content importer. Python standard library only; does not store passwords."""
import argparse
import getpass
import json
import sys
import urllib.error
import urllib.request
import http.cookiejar
from urllib.parse import urlsplit

PROFILE = 'https://www.linkedin.com/in/hussein-aoad/'
DEFAULT_SITE = 'https://axiora-jvde.onrender.com'

def item(name, ar, category, cat_ar, desc, desc_ar, **kw):
    return dict(name=name, name_ar=ar, category=category, category_ar=cat_ar,
                description=desc, description_ar=desc_ar, published=True, **kw)

CONTENT = {
    'team': [item('Hussein Al Awad', 'حسين العوض', 'Founder & CEO', 'المؤسس والرئيس التنفيذي',
        'Founder of AXIORA and software developer with experience in Laravel web applications, freelance development and mobile application integration.',
        'مؤسس AXIORA ومطور برمجيات لديه خبرة في تطبيقات الويب باستخدام Laravel والعمل الحر وربط تطبيقات الموبايل بالخدمات الخلفية.', url=PROFILE, order=0)],
    'projects': [
        item('Tawkid Learning Platform', 'منصة توكيد التعليمية', 'Founder’s previous work', 'من أعمال المؤسس السابقة',
             'Enhancements to an existing Saudi online learning platform: Zoom lecture access for students and teachers and an administration dashboard for managing their accounts.',
             'تطويرات على منصة تعليمية سعودية قائمة، تشمل إتاحة حضور المحاضرات عبر Zoom للطلاب والمعلمين ولوحة إدارة لإضافة حساباتهم وإدارتها.',
             url='https://tawkidsa.com', extra='Scope: enhancements to an existing platform, not original development of the entire platform. Source: founder’s public LinkedIn post. Preview artwork is illustrative.', extra_ar='نطاق العمل: تطويرات على منصة قائمة، وليس بناء المنصة كاملة. المصدر: منشور المؤسس العام على LinkedIn. الرسم المعروض توضيحي.', featured=True, order=0),
        item('Freelance Website Development', 'تطوير مواقع إلكترونية بالعمل الحر', 'Founder’s previous work', 'من أعمال المؤسس السابقة',
             'Freelance website development work involving Laravel and Django, shared through the founder’s Khamsat work updates.',
             'أعمال تطوير مواقع إلكترونية باستخدام Laravel وDjango ضمن العمل الحر، وفق منشورات المؤسس عن أعماله على خمسات.',
             extra='Client identity and live URL are not available in the public source. Illustrative preview only.', extra_ar='لم يرد اسم العميل أو رابط المشروع المباشر في المصدر العام. الرسم المعروض توضيحي.', featured=True, order=1),
        item('Flutter Backend Integration', 'ربط تطبيقات Flutter بالخدمات الخلفية', 'Founder’s previous work', 'من أعمال المؤسس السابقة',
             'Previous freelance assignments integrating Flutter applications with MySQL or Firebase backends.',
             'أعمال سابقة في ربط تطبيقات Flutter بقواعد بيانات MySQL أو خدمات Firebase ضمن مشاريع العمل الحر.',
             extra='Client and application names are not available in the public source. Illustrative preview only.', extra_ar='أسماء التطبيقات والعملاء غير متاحة في المصدر العام. الرسم المعروض توضيحي.', featured=True, order=2),
    ],
    'technologies': [
        item('Laravel','Laravel','Backend','الواجهة الخلفية','PHP framework for structured web applications.','إطار PHP لبناء تطبيقات ويب منظمة.',order=10),
        item('PHP','PHP','Language','لغة برمجة','Server-side web development.','تطوير تطبيقات الويب من جهة الخادم.',order=11),
        item('Django','Django','Backend','الواجهة الخلفية','Python web framework for building maintainable applications.','إطار Python لبناء تطبيقات ويب قابلة للصيانة.',order=12),
        item('Flutter','Flutter','Mobile','الموبايل','Cross-platform application development.','تطوير تطبيقات متعددة المنصات.',order=13),
        item('MySQL','MySQL','Database','قواعد البيانات','Relational data storage.','تخزين البيانات العلائقية.',order=14),
        item('Firebase','Firebase','Backend services','خدمات خلفية','Managed application backend services.','خدمات خلفية مُدارة للتطبيقات.',order=15),
    ],
    'articles': [
        item('How to plan your first software project','كيف تخطط لمشروعك البرمجي الأول؟','Product planning','تخطيط المنتجات','Start with the problem, users and a measurable outcome. Define the essential workflows before choosing technology.','ابدأ بتحديد المشكلة والمستخدمين والنتيجة المطلوبة. حدد العمليات الأساسية قبل اختيار التقنيات.',extra='Write a one-page brief: audience, core workflows, acceptance criteria and constraints. Prioritize a small release, validate it with real users, and schedule improvements based on feedback.',extra_ar='اكتب وثيقة من صفحة واحدة تتضمن الجمهور المستهدف والعمليات الأساسية ومعايير القبول والقيود. ابدأ بإصدار صغير واختبره مع مستخدمين فعليين ثم خطط للتحسينات وفق ملاحظاتهم.',order=0),
        item('What makes a useful business dashboard?','ما الذي يجعل لوحة الإدارة مفيدة؟','UI/UX','تجربة المستخدم','A dashboard should help users decide what to do next, not just display numbers.','ينبغي أن تساعد لوحة الإدارة المستخدم على اتخاذ القرار التالي، لا أن تكتفي بعرض الأرقام.',extra='Choose indicators that relate to daily decisions. Give each metric a clear definition and time range. Add search and filters, readable empty states and clear permissions. Test the most frequent tasks with representative users.',extra_ar='اختر مؤشرات مرتبطة بالقرارات اليومية، ووضح تعريف كل مؤشر وفترته الزمنية. أضف البحث والتصفية وحالات فارغة مفهومة وصلاحيات واضحة. اختبر المهام المتكررة مع مستخدمين ممثلين للفئة المستهدفة.',order=1),
        item('Building a secure web application','كيف نبني تطبيق ويب آمناً؟','Engineering','الهندسة البرمجية','Security belongs in the design, implementation and maintenance of a web application.','الأمان جزء من تصميم تطبيق الويب وتنفيذه وصيانته.',extra='Validate input on the server, enforce permissions for every protected resource, and use secure session cookies and modern password hashing. Store secrets outside the source code, install updates, and test backups regularly.',extra_ar='تحقق من المدخلات على الخادم وافرض الصلاحيات لكل مورد محمي. استخدم جلسات آمنة وطرق تجزئة حديثة لكلمات المرور. احفظ الأسرار خارج الكود وحدّث الاعتماديات واختبر النسخ الاحتياطية دورياً.',order=2),
        item('Choosing a backend for mobile apps','اختيار الواجهة الخلفية لتطبيقات الموبايل','Mobile','الموبايل','Select a backend around the data model, authentication, offline needs and maintenance budget.','اختر الواجهة الخلفية بناءً على نموذج البيانات والمصادقة والحاجة للعمل دون اتصال وميزانية الصيانة.',extra='Managed services can speed up common features. A custom API offers control over business rules and integration. Compare access controls, portability, operational cost and data consistency before deciding.',extra_ar='تسرّع الخدمات المدارة تنفيذ الميزات الشائعة، بينما توفر الواجهة البرمجية المخصصة تحكماً أكبر بقواعد العمل والتكاملات. قارن الصلاحيات وقابلية النقل والتكاليف التشغيلية واتساق البيانات قبل القرار.',order=3),
        item('Practical AI automation for businesses','الأتمتة بالذكاء الاصطناعي للأعمال','AI','الذكاء الاصطناعي','Start with repetitive, measurable workflows rather than adding AI everywhere.','ابدأ بالمهام المتكررة والقابلة للقياس بدلاً من إضافة الذكاء الاصطناعي لكل شيء.',extra='Identify a task with clear inputs and expected outputs. Establish a baseline for quality, cost and latency, validate the model on representative cases, and require human review for important decisions. Protect confidential information throughout the workflow.',extra_ar='اختر مهمة ذات مدخلات ومخرجات واضحة، وحدد خط أساس للجودة والتكلفة وزمن الاستجابة. اختبر النموذج على حالات ممثلة وأبقِ المراجعة البشرية للقرارات المهمة، مع حماية المعلومات السرية طوال العملية.',order=4),
        item('From local development to production','من التطوير المحلي إلى النشر الفعلي','DevOps','النشر والتشغيل','A successful deployment needs reproducible builds, configuration management and durable data.','يتطلب النشر الناجح بناءً قابلاً للتكرار وإدارة للإعدادات وتخزيناً دائماً للبيانات.',extra='Separate development and production configuration. Set up health checks, HTTPS, logs and a rollback plan. Use durable storage for databases and uploaded files, and verify recovery from a backup before relying on the service.',extra_ar='افصل إعدادات التطوير عن الإنتاج، وجهز فحوص الصحة وHTTPS والسجلات وخطة التراجع. استخدم تخزيناً دائماً لقواعد البيانات والملفات المرفوعة وتحقق من الاستعادة من نسخة احتياطية قبل الاعتماد على الخدمة.',order=5),
    ],
}
# Optional demonstration records remain unpublished; they do not imply real customers.
DEMO = {'projects': [dict(item('Demo: Retail Analytics Dashboard','نموذج تجريبي: لوحة تحليلات متجر','Concept / Demo','تصور تجريبي','Illustrative design concept only; not a delivered client project.','تصور تصميمي للعرض فقط، وليس مشروعاً منفذاً لعميل.'), published=False)],
        'products': [dict(item('Demo: Appointment Manager','نموذج تجريبي: إدارة المواعيد','Concept / Demo','تصور تجريبي','Example product concept, not a released product.','تصور لمنتج تجريبي، وليس منتجاً مطلقاً.'),published=False)]}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class API:
    def __init__(self, base):
        self.base = base.rstrip('/')
        u = urlsplit(self.base)
        if u.username or u.password or u.path or u.query or u.fragment or not u.hostname or not (u.scheme == 'https' or (u.scheme == 'http' and u.hostname in ('localhost','127.0.0.1'))):
            raise ValueError('Enter an HTTPS origin without a path; HTTP is allowed only on localhost.')
        self.opener = urllib.request.build_opener(NoRedirect(),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(self, method, path, data=None):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8') if data is not None else None
        req = urllib.request.Request(self.base+path, data=body, method=method, headers={'Accept':'application/json','Content-Type':'application/json','Origin':self.base})
        try:
            with self.opener.open(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            detail=e.read(1000).decode('utf-8','replace')
            raise RuntimeError(f'{method} {path}: HTTP {e.code}: {detail}') from None

def import_content(api, include_demo=False):
    result={'added':0,'skipped':0,'settings_updated':False}
    for kind, entries in CONTENT.items():
        path='/api/admin/content/'+kind
        existing=api.call('GET',path)
        names={str(x['name']).strip().casefold() for x in existing}
        for entry in entries + (DEMO.get(kind,[]) if include_demo else []):
            key=entry['name'].strip().casefold()
            if key in names:
                print('SKIP:',kind,entry['name']); result['skipped']+=1; continue
            api.call('POST',path,entry); names.add(key); result['added']+=1
            print('ADD:',kind,entry['name'])
    if include_demo:
        for kind in set(DEMO)-set(CONTENT):
            path='/api/admin/content/'+kind
            names={x['name'].strip().casefold() for x in api.call('GET',path)}
            for entry in DEMO[kind]:
                if entry['name'].strip().casefold() in names: result['skipped']+=1; continue
                api.call('POST',path,entry); names.add(entry['name'].strip().casefold()); result['added']+=1
                print('ADD draft:',kind,entry['name'])
    s=api.call('GET','/api/admin/settings'); changes={}
    if not s.get('linkedin'): changes['linkedin']=PROFILE
    if s.get('about') in ('','We turn ideas into secure, scalable digital products.'):
        changes['about']='AXIORA is a software development initiative founded by Hussein Al Awad. We focus on building practical web applications, mobile solutions and digital systems around business needs. Our portfolio distinguishes the founder’s earlier freelance work from AXIORA projects.'
    if s.get('about_ar') in ('','نحوّل الأفكار إلى منتجات رقمية آمنة وقابلة للتوسع.'):
        changes['about_ar']='AXIORA مبادرة لتطوير البرمجيات أسسها حسين العوض، تركز على بناء تطبيقات الويب والموبايل والأنظمة الرقمية وفق احتياجات الأعمال. يميز معرض الأعمال بين خبرات المؤسس السابقة ومشاريع AXIORA.'
    if changes:
        api.call('PUT','/api/admin/settings',s|changes); result['settings_updated']=True
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url',default=DEFAULT_SITE)
    p.add_argument('--email',default='admin@axiora.local')
    p.add_argument('--preview',action='store_true',help='List content without contacting the server')
    p.add_argument('--demo',action='store_true',help='Also add clearly labeled unpublished demo entries')
    args=p.parse_args()
    print('Target:',args.url)
    for kind, entries in CONTENT.items():
        print(kind+':', ', '.join(x['name'] for x in entries))
    if args.demo: print('Also: two unpublished demo records.')
    if args.preview: return
    api=API(args.url)
    if api.call('GET','/api/health').get('ok') is not True: raise RuntimeError('Unexpected health response.')
    print('The script adds missing names only and preserves existing records and custom settings.')
    if input('Import into this site? [y/N]: ').strip().lower()!='y': return
    password=getpass.getpass('Admin password (hidden): ')
    u=api.call('POST','/api/auth/login',{'email':args.email,'password':password})
    del password
    if u.get('role')!='admin': raise RuntimeError('Admin access required.')
    try:
        print('DONE:',import_content(api,args.demo))
    finally:
        try: api.call('POST','/api/auth/logout')
        except Exception: pass
    print('Open:',api.base+'/admin')

if __name__=='__main__':
    try: main()
    except (RuntimeError, ValueError, urllib.error.URLError, TimeoutError) as e:
        print('ERROR:',e,file=sys.stderr); print('Existing successful additions are preserved. Re-run after fixing the error.',file=sys.stderr); sys.exit(1)
