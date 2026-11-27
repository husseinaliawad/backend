'use strict';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>Array.from(r.querySelectorAll(s));
const site=$('#site'), ar=site.dataset.lang==='ar', t=(en,a)=>ar?a:en;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function imageUrl(value){
  const raw=String(value||'').trim().replace(/\\/g,'/');
  if(!raw||/[\r\n\0]/.test(raw))return '';
  try{
    if(/^https?:\/\//i.test(raw)){
      const url=new URL(raw);
      if(url.username||url.password)return '';
      return ['localhost','127.0.0.1'].includes(url.hostname)&&url.pathname.startsWith('/api/media/')?url.pathname:raw;
    }
    if(raw.startsWith('//')||raw.split('/').includes('..'))return '';
    const path=raw.replace(/^\//,'');
    if(/^(static|api\/media)\//.test(path))return '/'+path;
    if(/^(data\/uploads|uploads|media)\//.test(path))return '/api/media/'+path.replace(/^(data\/uploads|uploads|media)\//,'');
    return /^[a-f0-9]{32}\.webp$/.test(path)?'/api/media/'+path:'';
  }catch(_){return '';}
}
const safeImg=value=>esc(imageUrl(value));
const safeLink=value=>{try{const url=new URL(value);return ['http:','https:'].includes(url.protocol)&&!url.username&&!url.password?esc(value):'';}catch(_){return '';}};
document.documentElement.classList.add('js');
function theme(){
  const dark=document.documentElement.dataset.theme==='dark';
  site.classList.toggle('dark-mode',dark);
  $('#theme')?.setAttribute('aria-pressed',String(dark));
  $('#theme')?.setAttribute('aria-label',dark?t('Switch to light mode','تفعيل المظهر الفاتح'):t('Switch to dark mode','تفعيل المظهر الداكن'));
  $('#theme')?.setAttribute('title',dark?t('Switch to light mode','تفعيل المظهر الفاتح'):t('Switch to dark mode','تفعيل المظهر الداكن'));
}
theme();
$('#theme')?.addEventListener('click',()=>{
  const preference=document.documentElement.dataset.theme==='dark'?'light':'dark';
  document.documentElement.classList.add('theme-changing');
  document.documentElement.dataset.theme=preference;
  try{localStorage.setItem('axiora-theme',preference);}catch(_){}
  theme();window.setTimeout(()=>document.documentElement.classList.remove('theme-changing'),300);
});
function closeMenu(focus=false){
  $('#navlinks')?.classList.remove('open');
  $('#menu')?.setAttribute('aria-expanded','false');
  $('#menu')?.setAttribute('aria-label',t('Open navigation','فتح القائمة'));
  $('#menu use')?.setAttribute('href','/static/icons.svg#menu');
  if(focus)$('#menu')?.focus();
}
$('#menu')?.addEventListener('click',()=>{
  const open=$('#navlinks').classList.toggle('open');
  $('#menu').setAttribute('aria-expanded',String(open));
  $('#menu').setAttribute('aria-label',open?t('Close navigation','إغلاق القائمة'):t('Open navigation','فتح القائمة'));
  $('#menu use')?.setAttribute('href','/static/icons.svg#'+(open?'close':'menu'));
});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&$('#navlinks')?.classList.contains('open'))closeMenu(true);});
document.addEventListener('click',event=>{if(!event.target.closest('.header'))closeMenu();});
$$('#navlinks a').forEach(link=>link.addEventListener('click',()=>closeMenu()));
window.matchMedia('(min-width: 961px)').addEventListener('change',event=>{if(event.matches)closeMenu();});
const updateHeader=()=>$('.header')?.classList.toggle('scrolled',window.scrollY>12);
window.addEventListener('scroll',updateHeader,{passive:true});updateHeader();
function filterContent(){
  const query=($('#filter')?.value||'').toLocaleLowerCase().trim();
  const category=$('#category-filter')?.value||'';
  const cards=$$('.filter-item');let count=0;
  cards.forEach(card=>{const show=(!query||card.textContent.toLocaleLowerCase().includes(query))&&(!category||card.dataset.category===category);card.hidden=!show;if(show)count++;});
  if($('#filter-count'))$('#filter-count').textContent=cards.length?`${count} ${t('of','من')} ${cards.length}`:'';
  if($('#filter-empty'))$('#filter-empty').hidden=!cards.length||count>0;
}
$('#filter')?.addEventListener('input',filterContent);$('#category-filter')?.addEventListener('change',filterContent);
$('#clear-filters')?.addEventListener('click',()=>{$('#filter').value='';$('#category-filter').value='';filterContent();$('#filter').focus();});
filterContent();
async function api(path,method='GET',body){const r=await fetch('/api'+path,{method,credentials:'same-origin',cache:'no-store',headers:body instanceof FormData?{}:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:body instanceof FormData?body:JSON.stringify(body)});const d=await r.json().catch(()=>({detail:`HTTP ${r.status}`}));if(!r.ok){const e=new Error(typeof d.detail==='string'?d.detail:Array.isArray(d.detail)?d.detail.map(x=>`${x.loc?.at(-1)}: ${x.msg}`).join('; '):`HTTP ${r.status}`);e.status=r.status;throw e;}return d;}
const formData=f=>Object.fromEntries(new FormData(f));
$('#inquiry')?.addEventListener('submit',async e=>{e.preventDefault();const f=e.currentTarget,b=$('button[type=submit]',f),status=$('#inquiry-status');b.disabled=true;f.setAttribute('aria-busy','true');status.className='full form-status';status.textContent=t('Sending your enquiry…','جارٍ إرسال طلبك…');try{await api('/inquiries','POST',formData(f));f.reset();status.className='full success';status.textContent=t('Your enquiry has been received. Thank you for telling us about your project.','وصلنا طلبك. شكراً لمشاركتنا تفاصيل مشروعك.');}catch(x){status.className='full error';status.textContent=x.message}finally{b.disabled=false;f.removeAttribute('aria-busy')}});
$('#inquiry button[type=submit]')?.removeAttribute('disabled');
const glyph=name=>`<svg class="ui-icon" aria-hidden="true"><use href="/static/icons.svg#${name}"/></svg>`;
const initials=name=>{const parts=String(name||'A').trim().split(/\s+/);return (parts[0][0]+(parts.length>1?parts.at(-1)[0]:'')).toLocaleUpperCase();};
function workspaceBrand(className,link=false){
  const light='/static/images/brand/axiora-horizontal-light.svg';
  const dark='/static/images/brand/axiora-horizontal-dark.svg';
  const logo=imageUrl(site.dataset.logo);
  const custom=logo&&![site.dataset.defaultLogo,light,dark].includes(logo);
  const name=site.dataset.brand||'AXIORA';
  const tag=link?'a':'div';
  return `<${tag} class="${className}" dir="ltr" ${link?'href="/"':''} aria-label="${esc(name)}"><span class="brand-artwork" data-brand-artwork><img class="brand-variant brand-light" src="${light}" alt="" width="170" height="42" data-brand-variant="light"><img class="brand-variant brand-dark" src="${dark}" alt="" width="170" height="42" data-brand-variant="dark">${custom?`<img class="brand-custom" src="${esc(logo)}" alt="" width="170" height="42" data-brand-custom>`:''}<span class="brand-text-fallback" aria-hidden="true">${esc(name)}</span></span><span class="sr-only">${esc(name)}</span></${tag}>`;
}
const root=$('#workspace');
if(root) start();
const kinds={clients:['Clients','العملاء'],projects:['Portfolio projects','المشاريع والأعمال'],services:['Services','الخدمات'],products:['Products','المنتجات'],articles:['Articles','المقالات'],jobs:['Jobs','الوظائف'],team:['Team','الفريق'],testimonials:['Testimonials','آراء العملاء'],technologies:['Technologies','التقنيات']};
const tabs={overview:['Overview','نظرة عامة'],...kinds,settings:['Company settings','إعدادات الشركة'],inquiries:['Project requests','طلبات المشاريع'],accounts:['Client accounts','حسابات العملاء'],work:['Private projects','المشاريع الخاصة']};
const label=k=>t(...(tabs[k]||[k,k]));
let user,tab='overview',activeWork=null;
// start runs after all lexical declarations have initialized.
async function start(){await Promise.resolve();try{user=await api('/auth/me');if(root.dataset.page==='admin'&&user.role!=='admin'){root.innerHTML=`<div class="wrap section"><div class="panel"><h2>${t('Administrator access required','هذه الصفحة خاصة بالإدارة')}</h2><p><a href="/portal">${t('Client portal','بوابة العملاء')}</a></p><button id="logout" class="btn primary">${t('Sign out','تسجيل الخروج')}</button></div></div>`;$('#logout').onclick=logout;return}if(root.dataset.page==='admin')adminShell();else await portal();}catch(e){if(e.status===401)login();else root.innerHTML=`<div class="wrap section error">${esc(e.message)}</div>`}}
function login(){
  root.innerHTML=`<div class="auth-wrap"><div class="auth-art">${workspaceBrand("auth-brand")}<div><div class="eyebrow">${t('A CONNECTED WORKSPACE','مساحة عمل متكاملة')}</div><h2>${t('Ideas into impact. Together.','من الفكرة إلى الأثر. معاً.')}</h2><p>${t('A focused space for your projects, conversations, and next steps.','مساحة منظمة لمشاريعك وحوارك وخطواتك القادمة.')}</p></div></div><form class="auth panel" id="login"><div class="eyebrow">${root.dataset.page==='admin'?t('AXIORA / ADMINISTRATION','AXIORA / الإدارة'):t('AXIORA / CLIENT WORKSPACE','AXIORA / مساحة العميل')}</div><h2>${t('Welcome back.','أهلاً بعودتك.')}</h2><p>${t('Sign in to continue to your workspace.','سجل الدخول للمتابعة إلى مساحة عملك.')}</p><label for="login-email">${t('Email address','البريد الإلكتروني')}<input id="login-email" name="email" type="email" required maxlength="254" autocomplete="username" placeholder="you@company.com" dir="ltr"></label><label for="login-password">${t('Password','كلمة المرور')}<span class="password-field"><input id="login-password" name="password" type="password" required maxlength="256" autocomplete="current-password"><button type="button" id="password-toggle" aria-label="${t('Show password','إظهار كلمة المرور')}" aria-pressed="false">${glyph('eye')}</button></span></label><button type="submit" class="btn primary">${t('Sign in','تسجيل الدخول')} ${glyph('arrow')}</button><p class="error" id="login-error" role="alert" hidden></p><div class="auth-lock">${glyph('shield')}${t('Your private workspace.','مساحة عملك الخاصة.')}</div><div class="auth-help">${t('Need help accessing your account?','تحتاج مساعدة في الوصول إلى حسابك؟')} <a href="/contact">${t('Contact AXIORA','تواصل مع AXIORA')}</a></div></form></div>`;
  $('#password-toggle').onclick=()=>{const input=$('#login-password'),show=input.type==='password';input.type=show?'text':'password';$('#password-toggle').setAttribute('aria-pressed',String(show));$('#password-toggle').setAttribute('aria-label',show?t('Hide password','إخفاء كلمة المرور'):t('Show password','إظهار كلمة المرور'));};
  $('#login').onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,b=$('button[type=submit]',f);b.disabled=true;f.setAttribute('aria-busy','true');$('#login-error').hidden=true;try{await api('/auth/login','POST',formData(f));await start()}catch(x){const p=$('#login-error');if(p){p.hidden=false;p.textContent=x.message}}finally{b.disabled=false;f.removeAttribute('aria-busy')}};
}
async function logout(){try{await api('/auth/logout','POST');user=null;login()}catch(e){alert(e.message)}}
function adminShell(){
  const groups=[[t('WORKSPACE','مساحة العمل'),['overview','inquiries','accounts','work']],[t('WEBSITE CONTENT','محتوى الموقع'),Object.keys(kinds)],[t('COMPANY','الشركة'),['settings']]];
  root.innerHTML=`<div class="admin-shell"><aside class="admin-sidebar" aria-label="${t('Administration navigation','قائمة الإدارة')}">${workspaceBrand("sidebar-brand",true)}${groups.map(([title,keys])=>`<div class="sidebar-title">${title}</div>${keys.map(k=>`<button type="button" data-tab="${k}" class="${k===tab?'active':''}">${glyph(({overview:'business',clients:'users',projects:'web',services:'design',settings:'settings',accounts:'users',work:'business',technologies:'web',inquiries:'mail',team:'users',testimonials:'quote',products:'business'})[k]||'file')}<span>${esc(label(k))}</span></button>`).join('')}`).join('')}<button type="button" id="logout">${glyph('logout')}${t('Sign out','تسجيل الخروج')}</button><div class="sidebar-note">${t('Your content. Your perspective.','محتواك. رؤيتك.')}</div></aside><div class="admin-main"><div class="admin-top"><div><div class="eyebrow">${t('CONTENT & OPERATIONS','المحتوى والعمليات')}</div><h2 id="tab-title" tabindex="-1"></h2></div><div class="admin-profile"><span aria-hidden="true">${esc(initials(user.name))}</span><div>${esc(user.name)}<small>${t('Administrator','مسؤول الموقع')}</small></div></div></div><div id="notice" role="status" aria-live="polite" hidden></div><div id="admin-content"></div></div></div>`;
  $('#logout').onclick=logout;$$('[data-tab]',root).forEach(b=>b.onclick=()=>loadTab(b.dataset.tab));loadTab(tab);
}
function notice(msg,ok=false){const n=$('#notice');if(n){n.hidden=false;n.className=ok?'success':'error';n.textContent=msg}}
const content=()=>$('#admin-content');
const btn=(text,attrs='',cls='secondary')=>`<button type="button" class="btn ${cls}" ${attrs}>${esc(text)}</button>`;
const field=(key,title,val='',type='text',extra='')=>`<label class="${type==='textarea'?'full':''}">${esc(title)}${type==='textarea'?`<textarea name="${key}" rows="4" ${extra}>${esc(val)}</textarea>`:`<input name="${key}" type="${type}" value="${esc(val)}" ${extra}>`}</label>`;
const select=(key,title,val,opts)=>`<label>${esc(title)}<select name="${key}">${opts.map(([v,n])=>`<option value="${esc(v)}" ${String(v)===String(val)?'selected':''}>${esc(n)}</option>`).join('')}</select></label>`;
const check=(key,title,val)=>`<label class="check"><input type="checkbox" name="${key}" ${val?'checked':''}> ${esc(title)}</label>`;
function imageField(key,title,value=''){
  return `<div class="full upload-field" data-image="${key}"><label>${esc(title)}<input type="text" name="${key}" value="${esc(value)}" placeholder="https://…" maxlength="2000" dir="ltr"></label><div class="upload-preview">${glyph('upload')}${safeImg(value)?`<img src="${safeImg(value)}" alt="${t('Image preview','معاينة الصورة')}" data-upload-preview>`:''}</div><input type="file" accept="image/png,image/jpeg,image/webp" aria-label="${esc(title)}"><small>${t('Drop a PNG, JPEG or WebP here (up to 8 MB), choose a file, or enter its URL.','أسقط صورة PNG أو JPEG أو WebP هنا (حتى 8 MB)، اختر ملفاً، أو أدخل رابطها.')}</small><div class="upload-actions"><button type="button" class="text-link" data-clear-image>${t('Remove from this record','إزالة من هذا السجل')}</button></div><p class="upload-state" role="status" aria-live="polite"></p></div>`;
}
function bindUploads(f){
  let pending=0;
  $$('[data-image]',f).forEach(w=>{
    const input=$('input[type=text]',w),fileInput=$('input[type=file]',w),state=$('.upload-state',w);
    const preview=()=>{$('.upload-preview',w).innerHTML=glyph('upload')+(safeImg(input.value)?`<img src="${safeImg(input.value)}" alt="${t('Image preview','معاينة الصورة')}" data-upload-preview>`:'');repairImages(w);};
    input.addEventListener('change',preview);
    $('[data-clear-image]',w).onclick=()=>{input.value='';preview();state.textContent=t('Removed from this form. Save to apply. The uploaded file is retained.','أزيلت الصورة من النموذج. احفظ لتطبيق التغيير. يبقى الملف المرفوع محفوظاً.');};
    const upload=async file=>{
      if(!file||pending)return;
      if(file.size>8*1024*1024){state.textContent=t('Please choose an image smaller than 8 MB.','يرجى اختيار صورة أصغر من 8 MB.');return;}
      if(!['image/png','image/jpeg','image/webp'].includes(file.type)){state.textContent=t('Choose a PNG, JPEG or WebP image.','اختر صورة بصيغة PNG أو JPEG أو WebP.');return;}
      const fd=new FormData();fd.append('file',file);pending++;f.dataset.uploading='true';w.classList.add('uploading');
      const save=$('button[type=submit]',f);save.disabled=true;$$('input[type=file],[data-clear-image]',f).forEach(el=>el.disabled=true);
      state.textContent=t('Uploading image…','جارٍ رفع الصورة…');
      try{const d=await api('/admin/upload','POST',fd);input.value=d.url;preview();state.textContent=t('Image uploaded. Save this record to publish the change.','رُفعت الصورة. احفظ السجل لتطبيق التغيير.');notice(t('Image uploaded. Save to apply.','تم رفع الصورة، اضغط حفظ لتطبيقها.'),true);}
      catch(error){state.textContent=error.message;notice(error.message);}
      finally{pending--;delete f.dataset.uploading;w.classList.remove('uploading');save.disabled=false;$$('input[type=file],[data-clear-image]',f).forEach(el=>el.disabled=false);fileInput.value='';}
    };
    fileInput.onchange=event=>upload(event.target.files[0]);
    w.addEventListener('dragover',event=>{event.preventDefault();w.classList.add('dragging');});
    w.addEventListener('dragleave',event=>{if(!w.contains(event.relatedTarget))w.classList.remove('dragging');});
    w.addEventListener('drop',event=>{event.preventDefault();w.classList.remove('dragging');upload(event.dataTransfer?.files[0]);});
  });
  repairImages(f);
}
function bindSave(f,save){f.onsubmit=async e=>{e.preventDefault();if(f.dataset.uploading)return;const b=$('button[type=submit]',f);b.disabled=true;f.setAttribute('aria-busy','true');try{await save(formData(f));await loadTab(tab);notice(t('Saved successfully.','تم الحفظ بنجاح.'),true)}catch(x){notice(x.message)}finally{b.disabled=false;f.removeAttribute('aria-busy')}}}
function editor(title,fields){return `<section class="panel"><h3>${esc(title)}</h3><form id="editor" class="form-grid">${fields}<div class="full form-actions"><button type="submit" class="btn primary">${t('Save','حفظ')}</button>${btn(t('Cancel','إلغاء'),'id="cancel"')}</div></form></section>`}
function table(head,rows){return `${rows.length?`<div class="admin-search"><label>${glyph('search')}<input type="search" data-record-search aria-label="${t('Search records','البحث في السجلات')}" placeholder="${t('Search this list…','ابحث في هذه القائمة…')}"></label>${rows.some(row=>row.includes('class="status'))?`<select data-record-status aria-label="${t('Publication status','حالة النشر')}"><option value="">${t('All statuses','جميع الحالات')}</option><option value="published">${t('Published','منشور')}</option><option value="draft">${t('Draft','مسودة')}</option></select>`:''}<span data-record-count role="status">${rows.length} ${t('records','سجلات')}</span></div>`:''}<div class="table-wrap" role="region" aria-label="${esc(label(tab))}" tabindex="0"><table><thead><tr>${head.map(x=>`<th scope="col">${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows.join('')||`<tr><td colspan="${head.length}" class="table-empty">${glyph('file')}${t('No records yet. New entries will appear here.','لا توجد سجلات بعد. ستظهر السجلات الجديدة هنا.')}</td></tr>`}${rows.length?`<tr data-search-empty hidden><td colspan="${head.length}" class="table-empty">${t('No matching records. Try another search.','لا توجد سجلات مطابقة. جرب بحثاً آخر.')}</td></tr>`:''}</tbody></table></div>`}
const td=x=>`<td>${x}</td>`;const tr=xs=>`<tr data-record>${xs.map(td).join('')}</tr>`;
function toolbar(title,add=true){return `<div class="admin-toolbar"><h3>${esc(title)}</h3>${add?`<button type="button" class="btn primary" id="add">${glyph('plus')}${t('Add new','إضافة جديد')}</button>`:''}</div><div id="edit-area"></div>`}
async function loadTab(k){
  tab=k;$('#tab-title').textContent=label(k);
  $$('[data-tab]').forEach(button=>{const active=button.dataset.tab===k;button.classList.toggle('active',active);if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');});
  $('#notice').hidden=true;content().innerHTML=`<div class="loading" role="status">${t('Loading your content…','جارٍ تحميل المحتوى…')}</div>`;
  try{
    if(k==='overview'){
      const data=await api('/admin/overview');if(tab!==k||!content())return;
      const entries=Object.entries(data).sort(([a],[b])=>(a==='new_inquiries'?-1:b==='new_inquiries'?1:a.localeCompare(b)));
      content().innerHTML=`<div class="admin-greeting"><div><h3>${t('A clear view of your next steps.','نظرة واضحة لخطواتك القادمة.')}</h3><p>${t('Manage published content, review project enquiries, and keep your client projects moving.','أدر المحتوى المنشور وراجع طلبات المشاريع وتابع العمل مع عملائك.')}</p></div>${glyph('compass')}</div><div class="overview-grid">${entries.map(([key,v],index)=>`<button type="button" class="overview-card" data-overview="${esc(key==='new_inquiries'?'inquiries':key)}"><span class="index">${String(index+1).padStart(2,'0')}</span>${glyph(key==='new_inquiries'?'mail':key==='team'||key==='clients'?'users':'business')}<strong>${esc(v)}</strong><p>${esc(key==='new_inquiries'?t('New requests','طلبات جديدة'):label(key))}</p></button>`).join('')}</div><div class="quick-actions">${btn(t('Add a project','إضافة مشروع'),'data-quick="projects"','primary')}${btn(t('Review enquiries','مراجعة الطلبات'),'data-quick="inquiries"')}${btn(t('Company settings','إعدادات الشركة'),'data-quick="settings"')}</div>`;
      $$('[data-overview]',content()).forEach(button=>button.onclick=()=>loadTab(button.dataset.overview));
      $$('[data-quick]',content()).forEach(button=>button.onclick=()=>loadTab(button.dataset.quick));
    }else if(kinds[k])await collection(k);else if(k==='settings')await settingsEditor();else if(k==='inquiries')await inquiries();else if(k==='accounts')await accounts();else if(k==='work')await work();
  }catch(error){if(tab===k&&content()){notice(error.message);content().innerHTML=`<div class="empty"><p>${t('This content could not be loaded.','تعذر تحميل هذا المحتوى.')}</p>${btn(t('Try again','حاول مجدداً'),'id="retry-tab"')}</div>`;$('#retry-tab').onclick=()=>loadTab(k);}}
}
function bindRows(items,edit,remove){$('#add')?.addEventListener('click',()=>edit({}));$$('[data-edit]',content()).forEach(b=>b.onclick=()=>edit(items.find(x=>x.id===Number(b.dataset.edit))));$$('[data-delete]',content()).forEach(b=>b.onclick=async()=>{const item=items.find(x=>x.id===Number(b.dataset.delete));if(!confirm(t('Permanently delete this record? ','هل تريد حذف هذا السجل نهائياً؟ ')+(item?.name||'')+(tab==='work'?t('\nIts messages will also be deleted.','\nستُحذف المراسلات المرتبطة به أيضاً.'):'')))return;b.disabled=true;try{await remove(Number(b.dataset.delete));await loadTab(tab);notice(t('Deleted.','تم الحذف.'),true)}catch(e){notice(e.message)}finally{b.disabled=false}})}
const editButton=id=>btn(t('Edit','تعديل'),`data-edit="${id}"`);const delButton=id=>btn(t('Delete','حذف'),`data-delete="${id}"`,'danger');
const detailLabels={overview:['Overview','نظرة عامة'],objectives:['Objectives / benefits','الأهداف / الفوائد'],solution:['Technical solution / capabilities','الحل التقني / الإمكانات'],technologies:['Technologies (comma separated)','التقنيات (افصل بفاصلة)'],features:['Features (one per line)','الميزات (واحدة في كل سطر)'],screenshots:['Screenshot URLs (one per line)','روابط لقطات المشروع (واحد في كل سطر)'],biography:['Biography','السيرة المهنية'],experience:['Professional experience','الخبرة المهنية'],published_at:['Publication date (if known)','تاريخ النشر (إن كان معروفاً)']};
const detailKeys=k=>k==='team'?['biography','experience']:k==='articles'?['overview','objectives','solution','features','technologies','published_at']:k==='projects'?['overview','objectives','solution','technologies','features','screenshots']:k==='services'?['overview','objectives','solution','technologies','features']:[];
function parsedDetails(raw){try{const data=JSON.parse(raw);return data&&typeof data==='object'&&!Array.isArray(data)?data:null;}catch(_){return null;}}
function detailFields(x,k){
  const keys=detailKeys(k);
  let fields='';
  for(const suffix of ['', '_ar']){
    const parsed=parsedDetails(x['extra'+suffix]);
    fields+=field('extra'+suffix,t('Additional details','تفاصيل إضافية')+' / '+(suffix?'العربية':'English'),parsed?(parsed.text||''):x['extra'+suffix],'textarea','maxlength="2000"');
  }
  if(!keys.length)return fields;
  return fields+`<details class="structured-fields"><summary>${t('Optional case study, service, or profile sections','أقسام إضافية للمشروع أو الخدمة أو الملف المهني')}</summary><p class="form-hint">${t('Only filled sections appear publicly. Add verified details; leave unavailable information empty.','تظهر الأقسام المعبأة فقط. أضف معلومات موثوقة واترك المعلومات غير المتاحة فارغة.')}</p><div class="form-grid">${['','_ar'].map(suffix=>{
    const info=parsedDetails(x['extra'+suffix])||{};
    return `<div class="form-section">${suffix?'العربية':'English'}</div>`+keys.map(key=>{
      const value=Array.isArray(info[key])?info[key].join(key==='technologies'?', ':'\n'):info[key]||'';
      return field('detail'+suffix+'_'+key,t(...detailLabels[key]),value,key==='published_at'?'date':'textarea','maxlength="2000"');
    }).join('');
  }).join('')}</div></details>`;
}
function contentPayload(data,x,k){
  const result={...data};
  for(const suffix of ['', '_ar']){
    const original=parsedDetails(x['extra'+suffix]);
    const structured={...(original||{})};
    const keys=detailKeys(k);let hasSections=false;
    for(const key of keys){
      const raw=String(result['detail'+suffix+'_'+key]||'').trim();
      delete result['detail'+suffix+'_'+key];
      if(!raw){delete structured[key];continue;}
      structured[key]=['technologies','features','screenshots'].includes(key)?raw.split(key==='technologies'?/[,،\n]/:/\n/).map(value=>value.trim()).filter(Boolean):raw;
      hasSections=true;
    }
    const text=String(result['extra'+suffix]||'');
    if(hasSections||original){if(text)structured.text=text;else delete structured.text;result['extra'+suffix]=Object.keys(structured).length?JSON.stringify(structured):'';}
    if(String(result['extra'+suffix]||'').length>2000)throw new Error(t('The additional details for each language must fit within 2,000 characters. Shorten the optional sections.','يجب ألا تتجاوز التفاصيل الإضافية لكل لغة 2000 محرف. اختصر الأقسام الإضافية.'));
  }
  if(/^\/api\/media\/[a-f0-9]{32}\.webp$/.test(imageUrl(result.image)))result.image=imageUrl(result.image);
  return result;
}
async function collection(k){
  const items=await api('/admin/content/'+k);if(tab!==k||!content())return;
  content().innerHTML=toolbar(label(k))+table([t('Image','الصورة'),t('Name','الاسم'),t('Category','التصنيف'),t('Status','الحالة'),t('Actions','الإجراءات')],items.map(x=>tr([
    safeImg(x.image)?`<img class="table-img" src="${safeImg(x.image)}" alt="${esc(x.name)}" data-initials="${esc(initials(x.name))}">`:`<span class="table-placeholder">${esc(initials(x.name))}</span>`,
    esc(x.name)+(x.name_ar?`<small lang="ar" dir="rtl">${esc(x.name_ar)}</small>`:''),esc(x.category),
    `<span class="status ${x.published?'published':''}">${x.published?t('Published','منشور'):t('Draft','مسودة')}</span>`,editButton(x.id)+' '+delButton(x.id)
  ])));
  function edit(x){
    $('#edit-area').innerHTML=editor(x.id?t('Edit record','تعديل السجل'):t('New record','سجل جديد'),
      `<div class="form-section">${t('IDENTITY & CONTENT','التعريف والمحتوى')}</div>`+
      field('name',t('Name (English)','الاسم بالإنجليزية'),x.name,'text','required maxlength="180" dir="ltr"')+
      field('name_ar',t('Name (Arabic)','الاسم بالعربية'),x.name_ar,'text','maxlength="180" dir="rtl" lang="ar"')+
      field('category',t('Category (English)','التصنيف بالإنجليزية'),x.category,'text','maxlength="180" dir="ltr"')+
      field('category_ar',t('Category (Arabic)','التصنيف بالعربية'),x.category_ar,'text','maxlength="180" dir="rtl" lang="ar"')+
      field('description',t('Description (English)','الوصف بالإنجليزية'),x.description,'textarea','maxlength="15000" dir="ltr"')+
      field('description_ar',t('Description (Arabic)','الوصف بالعربية'),x.description_ar,'textarea','maxlength="15000" dir="rtl" lang="ar"')+
      detailFields(x,k)+`<div class="form-section">${t('MEDIA & PUBLISHING','الصور والنشر')}</div>`+
      imageField('image',t('Photo / screenshot / logo','الصورة / لقطة الموقع / الشعار'),x.image)+
      field('url',t(k==='team'?'Professional profile URL':'Website URL',k==='team'?'رابط الملف المهني':'رابط الموقع'),x.url,'url','maxlength="2000" dir="ltr"')+
      field('order',t('Display order','ترتيب العرض'),x.order??0,'number','min="0" max="99999"')+
      check('published',t('Published on the website','منشور على الموقع'),x.published??true)+check('featured',t('Featured content','محتوى مميز'),x.featured));
    const f=$('#editor');bindUploads(f);
    $('#cancel').onclick=()=>{if(!f.dataset.uploading)$('#edit-area').innerHTML='';};
    bindSave(f,data=>api('/admin/content/'+k+(x.id?'/'+x.id:''),x.id?'PUT':'POST',{...contentPayload(data,x,k),order:Number(data.order||0),published:f.elements.namedItem('published').checked,featured:f.elements.namedItem('featured').checked}));
    $('#edit-area').scrollIntoView({block:'nearest',behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
    f.elements.namedItem('name').focus({preventScroll:true});
  }
  bindRows(items,edit,id=>api('/admin/content/'+k+'/'+id,'DELETE'));repairImages(content());
}
async function settingsEditor(){const d=await api('/admin/settings');if(tab!=='settings')return;const names={brand:['Brand','اسم الشركة'],headline:['Headline','العنوان الرئيسي'],headline_ar:['Headline Arabic','العنوان بالعربية'],intro:['Intro','المقدمة'],intro_ar:['Intro Arabic','المقدمة بالعربية'],about:['About','نبذة الشركة'],about_ar:['About Arabic','النبذة بالعربية'],email:['Email','البريد'],phone:['Phone','الهاتف'],address:['Address','العنوان'],address_ar:['Address Arabic','العنوان بالعربية'],linkedin:['LinkedIn','لينكدإن'],github:['GitHub','جيت هب'],instagram:['Instagram','إنستغرام']};content().innerHTML=editor(label('settings'),Object.keys(names).map(k=>field(k,t(...names[k]),d[k],['intro','intro_ar','about','about_ar'].includes(k)?'textarea':'text',k==='brand'?'required':'')).join('')+imageField('logo',t('Logo','الشعار'),d.logo)+imageField('hero',t('Hero image','صورة الواجهة'),d.hero));const f=$('#editor');bindUploads(f);$('#cancel').onclick=()=>loadTab('overview');bindSave(f,x=>api('/admin/settings','PUT',x))}
async function inquiries(){
  const rows=await api('/admin/inquiries');if(tab!=='inquiries')return;
  const states={new:t('New','جديد'),reviewing:t('Reviewing','قيد المراجعة'),accepted:t('Accepted','مقبول'),closed:t('Closed','مغلق')};
  content().innerHTML=table([t('Client','العميل'),t('Project','المشروع'),t('Status','الحالة')],rows.map(x=>tr([`<strong>${esc(x.name)}</strong><br>${esc(x.email)}<br>${esc(x.phone)}`,`<strong>${esc(x.service)}</strong><br>${esc(x.budget)}<p class="long-text">${esc(x.message)}</p>`,`<select data-inquiry="${x.id}" aria-label="${t('Request status for','حالة طلب')} ${esc(x.name)}" data-saved-status="${esc(x.status)}">${Object.entries(states).map(([value,text])=>`<option value="${value}" ${value===x.status?'selected':''}>${text}</option>`).join('')}</select>`])));
  $$('[data-inquiry]').forEach(input=>input.onchange=async()=>{input.disabled=true;try{await api('/admin/inquiries/'+input.dataset.inquiry,'PATCH',{status:input.value});input.dataset.savedStatus=input.value;notice(t('Status saved.','تم حفظ الحالة.'),true)}catch(error){input.value=input.dataset.savedStatus;notice(error.message)}finally{input.disabled=false}});
}
async function accounts(){const rows=await api('/admin/accounts');if(tab!=='accounts')return;content().innerHTML=toolbar(label('accounts'))+table([t('Name','الاسم'),t('Email','البريد'),t('Actions','الإجراءات')],rows.map(x=>tr([esc(x.name),esc(x.email),editButton(x.id)])));bindRows(rows,x=>{$('#edit-area').innerHTML=editor(label('accounts'),field('name',t('Name','الاسم'),x.name,'text','required')+field('email',t('Email','البريد'),x.email,'email','required')+field('password',t('New password (min. 10 characters)','كلمة مرور جديدة (10 محارف على الأقل)'),'','password','required minlength="10"'));$('#cancel').onclick=()=>$('#edit-area').innerHTML='';bindSave($('#editor'),d=>api('/admin/accounts'+(x.id?'/'+x.id:''),x.id?'PUT':'POST',d))})}
async function work(){const [rows,users]=await Promise.all([api('/admin/work'),api('/admin/accounts')]);if(tab!=='work')return;content().innerHTML=toolbar(label('work'))+table([t('Project','المشروع'),t('Client','العميل'),t('Progress','التقدم'),t('Actions','الإجراءات')],rows.map(x=>tr([esc(x.name),esc(users.find(u=>u.id===x.client_id)?.name||''),esc(x.progress)+'%',editButton(x.id)+' '+delButton(x.id)+` <a href="/portal?work=${x.id}" class="btn secondary">${t('Messages','المراسلات')}</a>`])));bindRows(rows,x=>{$('#edit-area').innerHTML=editor(label('work'),field('name',t('Project name','اسم المشروع'),x.name,'text','required')+select('client_id',t('Client account','حساب العميل'),x.client_id,users.map(u=>[u.id,u.name]))+field('description',t('Description','الوصف'),x.description,'textarea')+select('status',t('Status','الحالة'),x.status||'planning',['planning','design','development','testing','delivered'].map(v=>[v,workStatus(v)]))+field('progress',t('Progress %','نسبة الإنجاز'),x.progress??0,'number','min="0" max="100" required')+field('due',t('Due date','موعد التسليم'),x.due,'date')+field('url',t('Project link','رابط المشروع'),x.url,'url'));$('#cancel').onclick=()=>$('#edit-area').innerHTML='';bindSave($('#editor'),d=>api('/admin/work'+(x.id?'/'+x.id:''),x.id?'PUT':'POST',{...d,client_id:Number(d.client_id),progress:Number(d.progress)}))},id=>api('/admin/work/'+id,'DELETE'))}
const workStatus=value=>t(...({planning:['Planning','التخطيط'],design:['Design','التصميم'],development:['Development','التطوير'],testing:['Testing','الاختبار'],delivered:['Delivered','تم التسليم']}[value]||[value,value]));
async function portal(){
  const items=await api('/portal/work');const requested=Number(new URLSearchParams(location.search).get('work'));
  activeWork=items.find(x=>x.id===requested)||items[0];
  root.innerHTML=`<div class="wrap portal"><div class="portal-top"><div><div class="eyebrow">${t('YOUR CONNECTED WORKSPACE','مساحة عملك المتكاملة')}</div><h2>${t('A shared view of what’s next.','رؤية مشتركة للخطوة القادمة.')}</h2><p>${t('Welcome,','أهلاً،')} ${esc(user.name)}</p></div>${btn(t('Sign out','تسجيل الخروج'),'id="logout"')}</div>${items.length?`<div class="portal-grid"><aside class="panel"><h3>${t('Your projects','مشاريعك')}</h3>${items.map(x=>`<button type="button" class="portal-item" data-work="${x.id}"><span>${esc(x.name)}</span><small>${esc(workStatus(x.status))} / ${esc(x.progress)}%</small></button>`).join('')}</aside><div class="portal-content" id="work-detail"></div></div>`:`<div class="empty portal-empty">${glyph('business')}<h3>${t('Your workspace is ready.','مساحة عملك جاهزة.')}</h3><p>${t('No projects have been assigned to this account yet. Project updates and conversations will appear here when your project is added.','لم تُسند مشاريع لهذا الحساب بعد. ستظهر التحديثات والمراسلات هنا عند إضافة مشروعك.')}</p><a class="btn secondary" href="/contact">${t('Contact AXIORA','تواصل مع AXIORA')} ${glyph('arrow')}</a></div>`}</div>`;
  $('#logout').onclick=logout;
  $$('[data-work]').forEach(b=>b.onclick=()=>showWork(items.find(x=>x.id===Number(b.dataset.work))));
  if(activeWork)await showWork(activeWork);
}
async function showWork(x){
  if(!x)return;activeWork=x;
  $$('[data-work]').forEach(button=>{const selected=Number(button.dataset.work)===x.id;button.classList.toggle('selected',selected);button.setAttribute('aria-pressed',String(selected));});
  const progress=Math.max(0,Math.min(100,Number(x.progress)||0));
  $('#work-detail').innerHTML=`<article class="panel"><div class="eyebrow">${t('PROJECT OVERVIEW','نظرة عامة على المشروع')}</div><h2>${esc(x.name)}</h2><p class="long-text">${esc(x.description)}</p><div class="project-status"><span class="status">${esc(workStatus(x.status))}</span>${x.due?`<span>${t('Due','موعد التسليم')}: <time datetime="${esc(x.due)}">${esc(x.due)}</time></span>`:''}</div><div class="progress-label"><strong>${t('Project progress','تقدم المشروع')}</strong><span>${progress}%</span></div><div class="progress" role="progressbar" aria-label="${t('Project progress','تقدم المشروع')}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${progress}"><div style="width:${progress}%"></div></div>${safeLink(x.url)?`<a class="btn secondary" href="${safeLink(x.url)}" target="_blank" rel="noopener noreferrer">${t('Open project','فتح المشروع')} ${glyph('external')}</a>`:''}</article><article class="panel"><div class="section-row"><h3>${t('Project conversation','مراسلات المشروع')}</h3>${btn(t('Refresh','تحديث'),'id="refresh"')}</div><div id="messages" class="messages" role="log" aria-live="polite" aria-label="${t('Project messages','رسائل المشروع')}"></div><form id="message" class="message-form"><label class="sr-only" for="message-text">${t('Your message','رسالتك')}</label><input id="message-text" name="text" required maxlength="4000" placeholder="${t('Write a message…','اكتب رسالة…')}"><button type="submit" class="btn primary">${t('Send message','إرسال الرسالة')} ${glyph('arrow')}</button></form><p id="msg-error" role="status"></p></article>`;
  const load=async()=>{
    const box=$('#messages');box.setAttribute('aria-busy','true');
    try{
      const messages=await api('/portal/work/'+x.id+'/messages');if(activeWork?.id!==x.id||!$('#messages'))return;
      $('#messages').innerHTML=messages.length?messages.map(message=>`<div class="message ${message.role===user.role?'own':''}"><small>${esc(message.sender)} · ${esc(new Date(message.created*1000).toLocaleString(ar?'ar':'en'))}</small><p>${esc(message.text)}</p></div>`).join(''):`<div class="message-empty">${glyph('mail')}${t('Start the conversation. Questions and updates stay with this project.','ابدأ الحوار. تبقى الأسئلة والتحديثات مرتبطة بهذا المشروع.')}</div>`;
      $('#msg-error').textContent='';
    }catch(error){if(activeWork?.id===x.id&&$('#msg-error'))$('#msg-error').textContent=error.message;}
    finally{if(activeWork?.id===x.id)$('#messages')?.removeAttribute('aria-busy');}
  };
  $('#refresh').onclick=async event=>{event.currentTarget.disabled=true;try{await load();}finally{if(activeWork?.id===x.id&&$('#refresh'))$('#refresh').disabled=false;}};
  $('#message').onsubmit=async event=>{
    event.preventDefault();const f=event.currentTarget,b=$('button[type=submit]',f);b.disabled=true;
    try{await api('/portal/work/'+x.id+'/messages','POST',formData(f));f.reset();if(activeWork?.id===x.id)await load();}
    catch(error){if(activeWork?.id===x.id&&$('#msg-error'))$('#msg-error').textContent=error.message;}
    finally{b.disabled=false;}
  };
  await load();
}

// Keep real image content when available; reveal local art or initials on failure.
function repairImages(container=document){
  const images=container.matches?.('img')?[container]:Array.from(container.querySelectorAll('img'));
  images.forEach(img=>{
    if(img.dataset.imageBound)return;img.dataset.imageBound='true';
    const loaded=()=>{
      if(img.dataset.brandCustom!==undefined){
        img.hidden=false;
        img.closest('[data-brand-artwork]')?.classList.add('custom-logo-ready');
      }
    };
    const failed=()=>{
      if(img.dataset.brandCustom!==undefined){
        img.hidden=true;
        img.closest('[data-brand-artwork]')?.classList.remove('custom-logo-ready');
        return;
      }
      if(img.dataset.brandVariant!==undefined){
        img.hidden=true;
        img.closest('[data-brand-artwork]')?.classList.add('brand-variant-failed');
        return;
      }
      if(img.dataset.portrait!==undefined){img.hidden=true;return;}
      if(img.dataset.projectImage!==undefined){img.hidden=true;img.closest('.project-visual,.case-preview')?.classList.add('image-failed');return;}
      if(img.dataset.uploadPreview!==undefined){img.hidden=true;return;}
      if(img.classList.contains('table-img')){if(!img.hidden){const placeholder=document.createElement('span');placeholder.className='table-placeholder';placeholder.textContent=img.dataset.initials||'AX';img.after(placeholder);img.hidden=true;}return;}
      const fallback=img.dataset.fallbackSrc;
      if(fallback&&img.dataset.fallbackTried!=='true'){
        img.dataset.fallbackTried='true';img.removeAttribute('srcset');img.src=fallback;return;
      }
      if(img.getAttribute('src')!=='/static/image-fallback.svg'&&img.dataset.finalFallback!=='true'){
        img.dataset.finalFallback='true';img.src='/static/image-fallback.svg';return;
      }
      img.hidden=true;
    };
    img.addEventListener('load',loaded);
    img.addEventListener('error',failed);
    if(img.complete){if(img.naturalWidth===0)failed();else loaded();}
  });
}
repairImages();
if(root){
  new MutationObserver(changes=>changes.forEach(change=>change.addedNodes.forEach(node=>{if(node.nodeType===1)repairImages(node);}))).observe(root,{childList:true,subtree:true});
  const filterRecords=()=>{
    const query=($('[data-record-search]',root)?.value||'').trim().toLocaleLowerCase(),status=$('[data-record-status]',root)?.value||'';
    const rows=$$('tr[data-record]',root);let count=0;
    rows.forEach(row=>{const published=!!$('.status.published',row);const show=(!query||row.textContent.toLocaleLowerCase().includes(query))&&(!status||(status==='published'?published:!published));row.hidden=!show;if(show)count++;});
    const counter=$('[data-record-count]',root);if(counter)counter.textContent=`${count} ${t('of','من')} ${rows.length}`;
    const empty=$('[data-search-empty]',root);if(empty)empty.hidden=count>0;
  };
  root.addEventListener('input',event=>{if(event.target.matches('[data-record-search]'))filterRecords();});
  root.addEventListener('change',event=>{if(event.target.matches('[data-record-status]'))filterRecords();});
}
if('IntersectionObserver' in window&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches){
  const reveal=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('revealing');reveal.unobserve(entry.target);}}),{threshold:.12});
  $$('[data-reveal]').forEach(element=>{
    const rect=element.getBoundingClientRect();
    if(rect.top>=window.innerHeight) reveal.observe(element);
  });
}
$('#copy-link')?.addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(location.href);$('#copy-status').textContent=t('Link copied.','نُسخ الرابط.');}
  catch(_){$('#copy-status').textContent=location.href;}
});
