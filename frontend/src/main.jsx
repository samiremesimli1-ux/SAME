import React,{useEffect,useState,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import {Pencil,BookOpen,LayoutDashboard,Library,Plus,Settings,LogOut,UploadCloud,FileText,GraduationCap,CheckCircle2,Clock,Share2,Search,ChevronRight,Sun,Moon,Bookmark,Video,AudioLines,Download,Menu,X,Link2,History,BarChart3,AlertCircle,Copy,Sparkles,Mail,LockKeyhole,UserRound,KeyRound,Eye,EyeOff} from 'lucide-react'
import katex from 'katex'
import 'katex/dist/katex.min.css'
import './style.css'
import './access.css'
import {dict} from './i18n'
async function api(path,method='GET',body,signal){
  const headers={'X-Sunbul-Request':'1'}
  let data=body
  if(body!==undefined&&!(body instanceof Blob)&&!(body instanceof FormData)){headers['Content-Type']='application/json';data=JSON.stringify(body)}
  const r=await fetch('/api'+path,{method,headers,body:data,signal,credentials:'same-origin'})
  if(!r.ok){let message='Sorğu alınmadı ('+r.status+')';try{const x=await r.json();message=typeof x.detail==='string'?x.detail:JSON.stringify(x.detail)}catch{}throw new Error(message)}
  return r.json()
}
const statusLabel=(status,t)=>t('state_'+status,status)
const date=x=>new Date(x*1000).toLocaleDateString()
const human=x=>x>1e9?(x/1e9).toFixed(2)+' GB':(x/1e6).toFixed(1)+' MB'
const time=x=>Math.floor((x||0)/60)+':'+String(Math.floor((x||0)%60)).padStart(2,'0')
const Brand=()=> <div className="brand"><img className="same-symbol" alt="" src="/assets/same.svg" width="36" height="36"/><strong>SAME</strong></div>
function Theme(){
 const [dark,setDark]=useState(()=>localStorage.getItem('same-theme')==='dark')
 useEffect(()=>{document.documentElement.dataset.theme=dark?'dark':'light';localStorage.setItem('same-theme',dark?'dark':'light')},[dark])
 const title=dark?'Gündüz modu':'Gecə modu'
 return <button className="theme-switch" title={title} aria-label={title} onClick={()=>setDark(!dark)}>{dark?<Sun size={19}/>:<Moon size={19}/>}</button>
}
function Language({lang,setLang}){return <select aria-label="Language" className="lang" value={lang} onChange={e=>setLang(e.target.value)}><option value="az">AZ</option><option value="en">EN</option><option value="ru">RU</option></select>}
function AuthField({label,icon:Icon,...props}){
 const [shown,reveal]=useState(false)
 const secret=props.type==='password'
 return <div className="auth-field">
 <label htmlFor={'auth-'+props.name}>{label}</label>
 <div><Icon size={18} aria-hidden="true"/>
 <input {...props} id={'auth-'+props.name} type={secret&&shown?'text':props.type} required/>
 {secret&&<button type="button" className="reveal" aria-label={label+(shown?' gizlət':' göstər')} aria-pressed={shown} onClick={()=>reveal(!shown)}>{shown?<EyeOff size={18}/>:<Eye size={18}/>}</button>}</div>
 </div>
}
function Auth({t,lang,setLang,setUser}){const [reg,setReg]=useState(false),[role,setRole]=useState('teacher'),[error,setError]=useState(''),[busy,setBusy]=useState(false)
 return <div className="auth-page"><div className="auth-main"><div className="auth-top"><Theme/><Language lang={lang} setLang={setLang}/></div><form key={reg?"register":"login"} className={"auth-form "+(reg?"signup":"signin")} onSubmit={async e=>{e.preventDefault();setBusy(true);setError('');try{let o=Object.fromEntries(new FormData(e.target));setUser(await api(reg?'/register':'/login','POST',reg?{...o,role}:o))}catch(x){setError(x.message)}finally{setBusy(false)}}}><Brand/><h2>{reg?t('register'):t('login')}</h2>{reg&&<><div className="role-picker"><button type="button" aria-pressed={role==='teacher'} className={role==='teacher'?'selected':''} onClick={()=>{setRole('teacher');setError('')}}><BookOpen/>{t('teacher')}</button><button type="button" aria-pressed={role==='student'} className={role==='student'?'selected':''} onClick={()=>{setRole('student');setError('')}}><GraduationCap/>{t('student')}</button></div><AuthField icon={UserRound} label={t('name')} name="name" autoComplete="name" minLength={2} maxLength={120}/></>}
 <AuthField icon={Mail} label={t('email')} name="email" type="email" autoComplete="email" placeholder="ad@example.com"/>
 <AuthField icon={LockKeyhole} label={t('password')} name="password" type="password" autoComplete={reg?'new-password':'current-password'} minLength={reg?10:undefined} placeholder={reg?'Ən azı 10 simvol':'••••••••'}/>
 {reg&&role==='teacher'&&<AuthField icon={KeyRound} label={t('invite')} name="invite" type="password" autoComplete="off"/>}{error&&<div className="notice error">{error}</div>}<button className="primary wide" disabled={busy}>{busy?'...':reg?t('register'):t('login')}<ChevronRight size={18}/></button><button type="button" className="text-btn" onClick={()=>{setReg(!reg);setError('')}}>{reg?t('login'):t('register')}</button></form></div></div>
}
function Status({r,t}){return <span className={'status '+r.status}><i/>{statusLabel(r.status,t)}</span>}
const cleanSubject=name=>(name||'').normalize('NFC').trim().replace(/\s+/g,' ')
const subjectKey=name=>cleanSubject(name).toLocaleLowerCase('az')
const folderLabel=c=>c.name+(c.group_name?' · '+c.group_name:'')
function FolderForm({folder,refresh,t}){
 const [editing,setEditing]=useState(!folder),[busy,setBusy]=useState(false),[error,setError]=useState('')
 if(!editing)return <div className="folder-info"><span>{folder.document||t('noDoc')}</span><button className="secondary" onClick={()=>setEditing(true)}>{t('editFolder')}</button></div>
 async function save(e){
  e.preventDefault()
  const form=e.currentTarget,fd=new FormData(form)
  if(!fd.get('file')?.size)fd.delete('file')
  if(folder)fd.set('course_id',folder.id)
  setBusy(true);setError('')
  try{await api('/folders','POST',fd);form.reset();setEditing(!folder);await refresh()}catch(x){setError(x.message)}finally{setBusy(false)}
 }
 return <form className="folder-form" onSubmit={save}>
 <label>{t('courseName')}<input required name="name" defaultValue={folder?.name} maxLength={100} placeholder="Riyazi analiz"/></label>
 <label>{t('groupName')}<input required name="group_name" defaultValue={folder?.group_name} maxLength={80} placeholder="Məsələn, 231A"/></label>
 <label>{t('optionalDoc')}<input type="file" name="file" accept=".pdf,.docx,.txt"/><small>{folder?.document||'PDF, Word və ya TXT · 10 MB'}</small></label>
 <div className="actions"><button className="primary" disabled={busy}>{busy?t('saving'):folder?t('save'):t('createFolder')}</button>{folder&&<button type="button" className="secondary" onClick={()=>setEditing(false)}>{t('cancel')}</button>}</div>
 {error&&<p className="notice error">{error}</p>}</form>
}
function Groups({rows,courses=[],open,t,refresh,student=false}){
 const groups=new Map()
 for(const item of [...courses.map(c=>({subject:c.name,course_id:c.id,group_name:c.group_name,folder:c})),...rows]){
   const key=student?subjectKey(item.subject):item.course_id||subjectKey(item.subject)
   if(student&&!groups.has(key))groups.set(key,{name:cleanSubject(item.subject)||t('otherSubject'),items:[]})
   if(!groups.has(key))groups.set(key,{folder:item.folder,name:item.subject+(item.group_name?" · "+item.group_name:!item.course_id&&refresh?" · "+t("groupNeeded"):""),items:[]})
   if(item.id)groups.get(key).items.push(item)
 }
 if(student&&!groups.size)return <div className="card empty"><Bookmark size={26}/><p>{t('savedHint')}</p></div>
 if(!groups.size)return <LectureList rows={[]} t={t}/>
 return <div className="subject-list">{Array.from(groups,([key,g])=><details key={key} className="card subject-block" open={groups.size===1}>
 <summary><BookOpen size={19}/>{g.name}<span>{t('lessonCount')} · {g.items.length}</span></summary>
 {refresh&&g.folder&&<FolderForm t={t} folder={g.folder} refresh={refresh}/>}
 <LectureList rows={g.items} open={open} t={t}/></details>)}</div>
}
function Processing({r,t,student}){
 const [broken,setBroken]=React.useState(false)
 const video=r.kind==='video'
 const steps=['preparing','transcribing',...(video?['visualizing']:[]),'organizing','evaluating']
 const active=steps.indexOf(r.status)
 const preview=!student&&!broken&&!r.media_deleted&&['video','audio'].includes(r.kind)
 const Player=video?'video':'audio'
 return <section className={'process-grid'+(preview?' has-preview':'')}>
  {preview&&<div className="card recording">
   <div>{video?<Video size={18}/>:<AudioLines size={18}/>} {t('originalRecording','Orijinal yazı')}</div>
   <Player controls preload="metadata" onError={()=>setBroken(true)} src={'/api/lectures/'+r.id+'/media'+(video?'#t=0.5':'')}/>
  </div>}
  <div className="card stages">
   <div className="stage-title"><div><h2>{statusLabel(r.status,t)}</h2><span>{t('progressText')}</span></div><strong>{r.progress}%</strong></div>
   <progress aria-label={t('progressText')} value={r.progress} max="100"/>
   <ol>{steps.map((key,i)=><li key={key} aria-current={i===active?'step':undefined} className={i<active?'done':''}>
    {i<active?<CheckCircle2 size={21}/>:<span>{i+1}</span>}{statusLabel(key,t)}
   </li>)}</ol>
  </div>
 </section>
}

function EditLabels({r,act,courses,t}){
 const [edit,setEdit]=useState(false)
 if(!edit)return <button className="subtle" onClick={()=>setEdit(true)}><Pencil size={14}/>{t('rename')}</button>
 return <form className="label-edit" onSubmit={async e=>{e.preventDefault();if(await act('/labels','PATCH',Object.fromEntries(new FormData(e.currentTarget))))setEdit(false)}}>
 <label>{t('title')}<input name="title" required maxLength={200} defaultValue={r.title}/></label>
 <label>{t('courseGroup')}<select name="course_id" defaultValue={r.course_id||""}><option value="">{t('noFolder')}</option>{courses.map(c=><option key={c.id} value={c.id}>{folderLabel(c)}</option>)}</select></label>
 <input type="hidden" name="subject" value={r.subject}/>
 <button className="primary">{t('save')}</button><button type="button" className="secondary" onClick={()=>setEdit(false)}>{t('cancel')}</button></form>
}
function LectureList({rows,open,t}){return rows.length?<div className="table-wrap lecture-table"><table><thead><tr><th>{t('title')}</th><th>{t('subject')}</th><th>{t('status')}</th><th>{t('date')}</th><th></th></tr></thead><tbody>{rows.map(r=><tr key={r.id} onClick={()=>open(r.id)}><td><div className="lecture-title"><div className="doc-icon">{r.kind==='video'?<Video size={20}/>:<AudioLines size={20}/>}</div><div><strong>{r.title}</strong><small>{r.duration?time(r.duration)+' ('+t('units')+')':human(r.size||0)}</small></div></div></td><td>{r.subject}{r.group_name?' · '+r.group_name:''}</td><td><Status r={r} t={t}/></td><td>{date(r.created)}</td><td><button className="icon-btn" aria-label={t('open')} onClick={e=>{e.stopPropagation();open(r.id)}}><ChevronRight size={18}/></button></td></tr>)}</tbody></table></div>:<div className="empty"><div className="empty-icon"><BookOpen/></div><h3>{t('empty')}</h3><p>Materiallar burada görünəcək.</p></div>}
function Dashboard({u,rows,t,open,setPage}){
 const student=u.role==='student'
 const stats=student?[
   {title:t('savedLectures'),value:rows.length,icon:Bookmark},
   {title:t('courses'),value:new Set(rows.map(r=>subjectKey(r.subject))).size,icon:BookOpen}
 ]:[{title:t('total'),value:rows.length,icon:BookOpen},{title:t('ready'),value:rows.filter(r=>r.status==='ready').length,icon:CheckCircle2},{title:t('processing'),value:rows.filter(r=>!['ready','failed','uploading'].includes(r.status)).length,icon:Clock},{title:t('shared'),value:rows.filter(r=>r.shared).length,icon:Share2}]
 return <>
  <div className="overview-heading">
   <div><h1>{t('welcome')}, {u.name.split(' ')[0]}</h1>
    <p>{t(u.role==='teacher'?'intro':student?'studentIntro':'reviewIntro')}</p>
   </div>
   {u.role==='teacher'&&<button className="primary" onClick={()=>setPage('new')}><Plus size={18}/>{t('new')}</button>}
   {student&&<button className="primary" onClick={()=>setPage('join')}><Link2 size={18}/>{t('join')}</button>}
  </div>
  <div className={student?'stats student-stats':'stats'}>{stats.map(({title,value,icon:Icon})=>
   <div className="stat" key={title}><div className="stat-icon"><Icon size={20}/></div><div><p>{title}</p><strong>{value}</strong></div></div>)}
  </div>
  <div className="card"><div className="card-head"><h2>{t('recent')}</h2><button className="subtle" onClick={()=>setPage('lectures')}>{t('lectures')} <ChevronRight size={16}/></button></div><LectureList rows={rows.slice(0,7)} open={open} t={t}/></div>
 </>
}
async function getDuration(file){return new Promise((resolve,reject)=>{const el=document.createElement(file.type.startsWith('audio')?'audio':'video'),url=URL.createObjectURL(file);el.preload='metadata';let timer=setTimeout(()=>finish(null),6000);function finish(d){clearTimeout(timer);URL.revokeObjectURL(url);resolve(d)}el.onloadedmetadata=()=>finish(Number.isFinite(el.duration)?el.duration:null);el.onerror=()=>finish(null);el.src=url})}
function Upload({t,courses,open,u,existing}){const [file,setFile]=useState(null),[kind,setKind]=useState(existing?.kind||'video'),[err,setErr]=useState(''),[busy,setBusy]=useState(false),[pct,setPct]=useState(existing?Math.floor(existing.received/existing.size*100):0),[id,setId]=useState(existing?.id||''),[drag,setDrag]=useState(false);const ctl=useRef(null)
 async function pick(f){if(!f||busy)return;setErr('');if(id&&file&&(file.name!==f.name||file.size!==f.size)){setErr('Davam etmək üçün eyni faylı seçin.');return}setFile(null);if(f.size>5e9||!f.size){setErr('Fayl 5 GB-dan kiçik və boş olmamalıdır.');return}if(existing&&(f.size!==existing.size||f.name!==existing.filename)){setErr('Eyni orijinal faylı seçin.');return}const d=await getDuration(f);if(d!==null&&d>5400){setErr('Maksimum 90 dəqiqə.');return}setFile(f);if(!existing)setKind(f.type.startsWith('audio')?'audio':'video')}

 async function start(e){e.preventDefault();if(!file){setErr('Fayl seçin.');return}setBusy(true);setErr('');ctl.current=new AbortController();let ident=id;try{let received=0,chunk=8*1024*1024;if(!ident){const result=await api('/lectures','POST',{filename:file.name,title:new FormData(e.currentTarget).get('title')?.trim()||'',course_id:new FormData(e.currentTarget).get('course_id')||null,kind,size:file.size,lang:new FormData(e.currentTarget).get('lang')||'auto',consent:true,metadata:{timed:new FormData(e.currentTarget).get('timed')!=='no'}});ident=result.id;setId(ident);chunk=result.chunk_size}else{const r=await api('/lectures/'+ident);received=r.received;if(r.size!==file.size||r.filename!==file.name)throw new Error('Eyni faylı seçin.')}
 while(received<file.size){const part=file.slice(received,Math.min(received+chunk,file.size));const r=await api('/lectures/'+ident+'/chunk?offset='+received,'PUT',part,ctl.current.signal);received=r.received;setPct(Math.floor(received/file.size*100))}await api('/lectures/'+ident+'/complete','POST');open(ident)}catch(x){setErr(x.name==='AbortError'?'Yükləmə dayandırıldı. Eyni faylla davam edə bilərsiniz.':x.message)}finally{setBusy(false)}}
 return <form className="card form-card quick-upload" onSubmit={start}>
 <label className={'dropzone '+(drag?'drag':'')} onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={()=>setDrag(false)} onDrop={e=>{e.preventDefault();setDrag(false);pick(e.dataTransfer.files[0])}}>
 <input type="file" accept="video/*,audio/*,.mkv,.m4a,.webm" disabled={busy} onChange={e=>pick(e.target.files[0])}/>
 <UploadCloud size={42}/><strong>{file?file.name:existing?'Davam etmək üçün seçin · '+existing.filename:'Video və ya audio faylını seçin'}</strong>
 <span>{file?human(file.size):'Faylı bura da ata bilərsiniz · 5 GB-a və 90 dəqiqəyə qədər'}</span></label>
 {err&&<div className="notice error" role="alert">{err}</div>}
 {(busy||pct>0)&&<><div className="progress"><div style={{width:pct+'%'}}/></div><span aria-live="polite">{pct}% yüklənib</span></>}
 {!existing&&<label>{t('title')}<input name="title" maxLength={200} disabled={busy||!!id} placeholder={t('autoTitle')}/></label>}
 {!existing&&<label>{t('courseGroup')}<select name="course_id" disabled={busy}><option value="">{t('autoFolder')}</option>{courses.map(c=><option key={c.id} value={c.id}>{folderLabel(c)}</option>)}</select></label>}
 <p>Emaldan sonra video, audio və kadrlar 24 saat saxlanılır. Mühazirə və qiymətləndirmə saxlanılır. Yarımçıq yükləmələr 24 saat sonra silinir.</p>
 {!existing&&<label>{t('language')}<select name="lang" defaultValue="auto" disabled={busy||!!id}>
   <option value="auto">{t('autoSpeech')}</option><option value="az">Azərbaycan dili</option>
   <option value="tr">Türkçe</option><option value="en">English</option><option value="ru">Русский</option>
 </select></label>}
 {!existing&&<fieldset className="time-choice"><legend>Mühazirənin görünüşü</legend><label><input type="radio" name="timed" value="yes" defaultChecked disabled={busy}/>Vaxtlı</label><label><input type="radio" name="timed" value="no" disabled={busy}/>Vaxtsız</label></fieldset>}
 <button className="primary" disabled={busy||!file}><Sparkles size={18}/>{busy?'Yüklənir…':id?'Emala davam et':'Emal et'}</button>
 {busy&&<button type="button" className="secondary" onClick={()=>ctl.current?.abort()}>Dayandır</button>}
 <small>“Emal et” düyməsinə basmaqla faylı emal etməyə icazəniz olduğunu təsdiqləyirsiniz.</small></form>
}
function MathText({value,display=false}){const ref=useRef(null);useEffect(()=>{try{katex.render(value.replace(/\x0crac/g,'\\frac'),ref.current,{throwOnError:true,trust:false,displayMode:display,strict:'warn',maxExpand:400,maxSize:10})}catch{ref.current.textContent='⚠ '+value}},[value,display]);return <span className="math" ref={ref}/>}
function Inline({text}){return <>{String(text).split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|\*\*[^*]+?\*\*|`[^`]+`)/g).map((p,i)=>p.startsWith('$$')&&p.endsWith('$$')?<div className="formula" key={i}><MathText display value={p.slice(2,-2)}/></div>:p.startsWith('$')&&p.endsWith('$')?<MathText key={i} value={p.slice(1,-1)}/>:p.startsWith('**')&&p.endsWith('**')?<strong key={i}>{p.slice(2,-2)}</strong>:p.startsWith('`')&&p.endsWith('`')?<code key={i}>{p.slice(1,-1)}</code>:<React.Fragment key={i}>{p}</React.Fragment>)}</>}
function Markdown({text}){return <div className="markdown">{String(text).split(/(```[\s\S]*?```|\$\$[\s\S]*?\$\$)/g).map((p,i)=>p.startsWith('```')?<pre key={i}>{p.replace(/^```[^\n]*\n?/,'').replace(/```$/,'')}</pre>:p.startsWith('$$')?<div className="formula" key={i}><MathText display value={p.slice(2,-2)}/></div>:<div key={i}>{p.split('\n').map((line,j)=>line.startsWith('###')?<h4 key={j}>{line.replace(/^#+\s*/,'')}</h4>:line.startsWith('##')?<h3 key={j}>{line.replace(/^#+\s*/,'')}</h3>:line.startsWith('- ')?<div className="bullet" key={j}>• <Inline text={line.slice(2)}/></div>:line.trim()?<p key={j}><Inline text={line}/></p>:null)}</div>)}</div>}
function Syllabus({r}){
 return <div className="notice">{r.syllabus_state==='pending'?'Qovluğun sillabusu ilə müqayisə aparılır.':r.syllabus_state==='failed'?'Sillabusla müqayisə tamamlanmadı. Fənlər bölməsində sənədi yoxlayın.':r.syllabus?'Dərs üçün ümumi sillabus tətbiq olunub.':'Ümumi sillabusu Fənlər bölməsində qovluğa əlavə edə bilərsiniz.'}</div>
}
function Evaluation({r,rubric,t,u,act}){const [scores,setScores]=useState({}),[notes,setNotes]=useState({}),[commission,setCommission]=useState(''),[comment,setComment]=useState(''),[email,setEmail]=useState('')
 useEffect(()=>{if(r.evaluation){setScores(Object.fromEntries(r.evaluation.scores.map(s=>[s.id,s.review_score??''])));setNotes(Object.fromEntries(r.evaluation.scores.map(s=>[s.id,s.review_note||'']))) }},[r.id,r.evaluation?.approved])
 if(!r.evaluation||!rubric)return <div className="empty">Qiymətləndirmə hazır deyil.</div>
 const ev=r.evaluation,review=u.role==='reviewer',sum=ev.ai_summary
 const save=approve=>act('/evaluation','PUT',{scores:Object.fromEntries(Object.entries(scores).map(([k,v])=>[k,v===''?null:Number(v)])),notes,approve})
 return <div className="eval-layout"><div className="score-top card"><div className="score-circle" style={{'--score':(sum.possible?100*sum.points/sum.possible:0)+'%'}}><div><strong>{sum.possible?Math.round(100*sum.points/sum.possible):'—'}</strong><small> / 100</small></div></div><div><h2>Dərsin keyfiyyəti · AI</h2><p>{sum.possible?sum.points+' / '+sum.possible+' bal · '+ev.scores.filter(s=>Number.isInteger(s.score)).length+' / '+ev.scores.length+' meyar':'Sübut kifayət deyil'}</p><p>{sum.total===null?'İlkin nəticə yalnız qiymətləndirilən meyarların 100-lük qarşılığıdır.':sum.level}</p><span className="status ready">{ev.approved?'Ekspert təsdiqləyib':'AI təklifi · təsdiqlənməyib'}</span><p>Ekspert: {ev.review_summary.total===null?'Yekun yoxdur':ev.review_summary.total+' / 100 · '+ev.review_summary.level}</p></div><a className="secondary" href={'/api/lectures/'+r.id+'/report'}><Download size={16}/> Hesabat PDF</a></div><div className="notice">{ev.limitations.map(x=><p key={x}>{x}</p>)}</div>{r.syllabus&&ev.comparison?.length>0&&<div className="card form-card"><h3>Sillabusla müqayisə</h3><div className="table-wrap"><table><thead><tr><th>Element</th><th>Sillabusda</th><th>Dərsdə faktiki</th><th>Uyğunluq</th></tr></thead><tbody>{ev.comparison.map(x=><tr key={x.element}><td>{x.element}</td><td data-label="Sillabusda">{x.planned||"—"}</td><td data-label="Dərsdə faktiki">{x.actual||"—"}</td><td data-label="Uyğunluq">{x.match}</td></tr>)}</tbody></table></div></div>}{rubric.groups.map(([group,title,max])=><div className="card form-card" key={group}><div className="card-head"><h3>{title}</h3><span className="chip">{max} bal</span></div>{rubric.criteria.filter(c=>c.id.startsWith(group+'.')).map(c=>{const s=ev.scores.find(s=>s.id===c.id);return <div className="criterion" key={c.id}><div className="criterion-head"><h4>{c.id} · {c.title}</h4><strong>{s?.score??'—'} / {c.max}</strong></div><div className="progress"><div style={{width:(s?.score??0)/c.max*100+'%'}}/></div><p>{s?.reason}</p><details><summary>Bal şkalası və sübutlar</summary>{c.bands.map(b=><p key={b.min}><strong>{b.min===b.max?b.min:b.min+'–'+b.max}:</strong> {b.description}</p>)}{s?.evidence.map(e=><blockquote key={e.id}>{time(e.time)} · {e.text}</blockquote>)}</details>{review&&<div className="review-row"><label>Ekspert balı<input type="number" min="0" max={c.max} value={scores[c.id]??''} onChange={e=>setScores({...scores,[c.id]:e.target.value})}/></label><label>Əsaslandırma<textarea rows="2" value={notes[c.id]||''} onChange={e=>setNotes({...notes,[c.id]:e.target.value})}/></label></div>}{!review&&s?.review_score!==null&&<p>Ekspert: {s.review_score} · {s.review_note}</p>}</div>})}</div>)}{review&&<div className="actions"><button className="secondary" onClick={()=>save(false)}>{t('save')}</button><button className="primary" onClick={()=>save(true)}>Bütün meyarları təsdiqlə</button></div>}<div className="card form-card"><h3>Komissiya</h3>{u.role==='teacher'&&<form className="inline-form" onSubmit={e=>{e.preventDefault();act('/reviewers','POST',{email});setEmail('')}}><input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="Qiymətləndiricinin e-poçtu" required/><button className="secondary">Təyin et</button></form>}{r.reviewers?.map(x=><p key={x.id}>{x.name} · {x.email}</p>)}{r.commission?.map(x=><p key={x.name}>{x.name}: {x.score}/100 — {x.comment}</p>)}<strong>Yekun orta: {r.commission_average??'3 üzv gözlənilir'}</strong>{review&&<form onSubmit={e=>{e.preventDefault();act('/commission','PUT',{score:Number(commission),comment})}}><label>Komissiya balı<input type="number" min="0" max="100" value={commission} onChange={e=>setCommission(e.target.value)} required/></label><label>Qeyd<textarea value={comment} onChange={e=>setComment(e.target.value)} required/></label><button className="primary">{t('save')}</button></form>}</div></div>
}
function Quality({id,metrics}){const [res,setRes]=useState(null),[error,setError]=useState('');return <details className="quality"><summary>Transkripsiya keyfiyyəti — WER / CER</summary><p>Təxmini akustik ölçülər: RMS {metrics?.rms_dbfs??'—'} dBFS · Klipinq {metrics?.clipped_sample_pct??'—'}% · Sakit bloklar {metrics?.quiet_block_pct??'—'}%. Bunlar nitq balı deyil.</p><form onSubmit={async e=>{e.preventDefault();setError('');const f=Object.fromEntries(new FormData(e.target));try{setRes(await api('/lectures/'+id+'/quality','POST',{reference:f.reference,start:Number(f.start),end:Number(f.end)}))}catch(x){setError(x.message)}}}><p>İnsan tərəfindən sözbəsöz yazılmış etalon mətni seçilmiş aralıq üçün daxil edin (maks. 5 dəqiqə).</p><div className="two"><label>Başlanğıc (san.)<input name="start" type="number" min="0" defaultValue="0" required/></label><label>Son (san.)<input name="end" type="number" min="1" defaultValue="60" required/></label></div><label>Etalon mətn<textarea name="reference" rows="4" required/></label><button className="secondary">Hesabla</button></form>{res&&<div className="notice">WER: {(res.wer*100).toFixed(2)}% · CER: {(res.cer*100).toFixed(2)}%</div>}{error&&<div className="notice error">{error}</div>}</details>}
function Transcript({r,t,student=false,onSaved}){
 const [draft,setDraft]=useState(null),[preview,setPreview]=useState(false)
 const [busy,setBusy]=useState(false),[error,setError]=useState(''),[saved,setSaved]=useState(-1)
 useEffect(()=>{
   if(!draft)return
   function warn(e){e.preventDefault();e.returnValue=''}
   window.addEventListener('beforeunload',warn)
   return ()=>window.removeEventListener('beforeunload',warn)
 },[!!draft])
 async function saveBlock(e){
   e.preventDefault()
   if(busy||!draft.text.trim())return
   setBusy(true);setError('')
   try{
     const result=await api('/lectures/'+r.id+'/transcript','PATCH',draft)
     onSaved(result,draft.index)
     setSaved(draft.index);setDraft(null)
   }catch(e){setError(e.message)}
   finally{setBusy(false)}
 }
 const [mode,setMode]=useState('speech')
 const hasSpeech=!student&&!!r.raw?.length
 const speech=hasSpeech&&mode==='speech'
 const [timed,setTimed]=useState(r.timed!==false)
 const player=useRef(null)
 const doc=r.transcript, blocks=doc?.blocks||[], complete=doc&&doc.done===doc.total
 const seek=seconds=>{
   if(!player.current)return
   player.current.currentTime=seconds
   player.current.play().catch(()=>{})
 }
 const Player=r.kind==='video'?'video':'audio'
 return <section className="reading">
    {hasSpeech&&<div className="time-switch">
     <button type="button" aria-pressed={speech} disabled={!!draft} onClick={()=>setMode('speech')}>{t('raw')}</button>
     <button type="button" aria-pressed={!speech} onClick={()=>setMode('notes')}>{t('aiNotes')}</button>
   </div>}
   <div className="reading-head"><h2>{speech?t('raw'):t('notes')}</h2>
     <div className="actions"><div className="time-switch">{[true,false].map(v=><button key={String(v)} aria-pressed={timed===v} onClick={()=>setTimed(v)}>{v?'Vaxtlı':'Vaxtsız'}</button>)}</div>
     {speech&&<button type="button" className="secondary" onClick={()=>{
       const text=r.raw.map(s=>(timed?time(s.start)+' ':'')+s.text).join(timed?'\n':' ')
       const url=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}))
       const link=document.createElement('a')
       link.href=url;link.download='transcript-'+r.id+'.txt';link.click()
       setTimeout(()=>URL.revokeObjectURL(url),1000)
     }}><Download size={17}/> TXT</button>}
     {!speech&&!student&&blocks.length>0&&<details className="export"><summary><Download size={17}/>Yüklə</summary><div>{[['pdf','PDF'],['txt','TXT'],['docx','Word (.docx)']].map(([f,label])=><a key={f} href={'/api/lectures/'+r.id+'/export/'+f+'?timed='+timed}>{label}</a>)}</div></details>}</div>
   </div>
   {!speech&&!complete&&<p className="muted" role="status">{doc?.retry?'AI redaktəsi yenidən sınanacaq.':'AI mətni redaktə edir…'} {doc&&Math.floor(100*doc.done/doc.total)+'%'}</p>}
   {!speech&&complete&&!blocks.length&&<p>Aydın dərs məzmunu aşkarlanmadı.</p>}
   {!student&&!r.media_deleted&&<details className="source-player"><summary>Orijinal yazı</summary><Player ref={player} controls preload="none" src={'/api/lectures/'+r.id+'/media'}/></details>}
   {speech?<div className="speech-text">
     <p className="muted">{t('speechHint')} {timed&&!r.media_deleted&&t('listenHint')}</p>
     {r.raw.map((segment,i)=><React.Fragment key={segment.id||i}>
       {timed&&(r.media_deleted?<span>{time(segment.start)} </span>:<button type="button" onClick={()=>{
         player.current.closest('details').open=true
         seek(segment.start)
       }}>{time(segment.start)}</button>)}
       {segment.text}{' '}{timed&&<br/>}
     </React.Fragment>)}
   </div>:blocks.map((b,i)=><article key={b.start}>
     <header>{timed&&(student||r.media_deleted?<span>{time(b.start)}</span>:<button type="button" onClick={()=>{player.current.closest('details').open=true;seek(b.start)}} aria-label={time(b.start)+' anından dinlə'}>{time(b.start)}</button>)}<h3>{b.topic}</h3>
      {saved===i&&<small role="status">{t('savedLabel')}</small>}
      {!student&&r.owned&&complete&&doc.revision&&onSaved&&!draft&&
       <button type="button" className="block-edit" onClick={()=>{
        setSaved(-1);setPreview(false);setError('')
        setDraft({index:i,revision:doc.revision,topic:b.topic||'',text:b.text})
       }}><Pencil size={15}/>{t('edit')}</button>}
     </header>
     {draft?.index===i?<form className="block-form" onSubmit={saveBlock}>
       <label>{t('sectionTitle')}<input autoFocus value={draft.topic} disabled={busy} maxLength={500} onChange={e=>setDraft({...draft,topic:e.target.value})}/></label>
       {preview?<div className="block-preview"><h3>{draft.topic}</h3><Markdown text={draft.text}/></div>:
        <label>{t('sectionText')}<textarea required value={draft.text} disabled={busy} maxLength={100000} onChange={e=>setDraft({...draft,text:e.target.value})}/></label>}
       <small>{t('formulaTip')}</small>
       {error&&<div role="alert" className="notice error">{error}</div>}
       <div className="actions">
        <button type="submit" className="primary" disabled={busy||!draft.text.trim()}>{busy?t('saving'):t('save')}</button>
        <button type="button" className="secondary" onClick={()=>setPreview(!preview)}>{t(preview?'edit':'preview')}</button>
        <button type="button" className="subtle" disabled={busy} onClick={()=>setDraft(null)}>{t('cancel')}</button>
       </div>
     </form>:<Markdown text={b.text}/>}
   </article>)}
 </section>
}
function SaveLecture({saved,onToggle,t}){
 const [busy,setBusy]=useState(false)
 async function toggle(){
   if(busy)return
   setBusy(true)
   try{await onToggle()}finally{setBusy(false)}
 }
 return <button type="button" className="save-lecture" aria-pressed={saved} aria-label={t('save')}
   title={saved?t('removeSaved'):t('save')} disabled={busy} onClick={toggle}>
   <Bookmark size={19} strokeWidth={1.9} fill={saved?'currentColor':'none'} aria-hidden="true"/>
   {saved?t('savedLabel'):t('save')}
 </button>
}
function Detail({id,u,t,rubric,courses,back,refresh,tab,setTab}){const [r,setR]=useState(null),[err,setErr]=useState(''),[share,setShare]=useState('');const load=async()=>{try{setR(await api('/lectures/'+id));setErr(old=>old==='Failed to fetch'?'':old)}catch(e){setErr(e.message)}};useEffect(()=>{setR(null);setShare('');load()},[id]);useEffect(()=>{if(r?.syllabus_state!=="pending"&&(r?.status==="ready"&&(!r?.raw?.length||r.transcript?.done===r.transcript?.total&&r.transcript)))return;const timer=setInterval(load,4000);return()=>clearInterval(timer)},[id,r?.status,r?.transcript?.done,r?.syllabus_state])
 async function act(path,method='POST',body){try{const result=await api('/lectures/'+id+path,method,body);await load();refresh();return result}catch(e){setErr(e.message);return null}}
 if(!r)return <div className="card form-card">{err||'Yüklənir...'}</div>
 if(r.status==='uploading'&&r.owned)return <><h1>{r.title}</h1><Upload t={t} courses={courses} open={()=>load()} u={u} existing={r}/><button className="danger" onClick={async()=>{if(confirm('Yükləməni silmək istəyirsiniz?')){await act('','DELETE');back()}}}>{t('delete')}</button></>
 const teacher=u.role==='teacher',student=u.role==='student',ready=r.status==='ready'
 return <><div className="detail-head"><div><div className="eyebrow"><span/> {r.subject}{r.group_name?' · '+r.group_name:''}</div><div className="lecture-heading"><h1>{r.title}</h1>{r.owned&&<EditLabels t={t} r={r} act={act} courses={courses}/>}</div><div className="muted lecture-meta"><History size={15}/>{new Date(r.created*1000).toLocaleDateString('en-GB').replaceAll('/','.')}{!!r.duration&&<><Clock size={15}/>{time(r.duration)}</>}{ready&&<Status r={r} t={t}/>}</div></div>{ready&&<div className="actions">{teacher&&<button className="primary" onClick={async()=>{const x=await act('/share');if(x)setShare((x.origin||location.origin)+'/#join='+encodeURIComponent(x.token))}}><Share2 size={17}/>{t('share')}</button>}{student&&<SaveLecture key={r.id} saved={!!r.saved} t={t} onToggle={()=>act('/save?saved='+!r.saved,'PUT')}/>}</div>}</div>{err&&<div className="notice error">{err}</div>}{share&&<div className="notice share-box"><input readOnly value={share}/><button className="secondary" onClick={()=>navigator.clipboard?.writeText(share)}><Copy size={16}/> {t("copy")}</button></div>}{!ready&&r.status!=='failed'?<><Processing key={r.id} r={r} t={t} student={student}/>{!!r.transcript?.blocks?.length&&<div className="card form-card reader-card"><Transcript t={t} r={r} student={student}/></div>}</>:!ready?<div className="card form-card"><h2>{statusLabel(r.status,t)}</h2><div className="progress-line"><span>{r.error||t('progressText')}</span><strong>{r.progress}%</strong></div><div className="progress"><div style={{width:r.progress+'%'}}/></div>{r.raw?.length>0&&<Transcript t={t} r={r}/>}{r.status==='failed'&&r.owned&&<div className="actions"><button className="primary" disabled={!!r.media_deleted} onClick={()=>act('/retry')}>{t('retry')}</button><button className="danger" onClick={async()=>{if(confirm('Tam silinsin?')){await act('','DELETE');back()}}}>{t('delete')}</button></div>}</div>:<>{!student&&<div className="tabs">{[['raw','Mühazirə'],['evaluation','Qiymətləndirmə']].map(([k,label])=><button key={k} className={tab===k?'active':''} onClick={()=>setTab(k)}>{label}</button>)}</div>}
 {(student||tab==='raw')&&<div className="card form-card reader-card"><Transcript key={r.id} t={t} r={r} student={student} onSaved={({block,revision},index)=>setR(old=>old?.id===r.id?{...old,transcript:{...old.transcript,revision,blocks:old.transcript.blocks.map((x,i)=>i===index?block:x)}}:old)}/></div>}
 {!student&&tab==='evaluation'&&<>{teacher&&<Syllabus r={r} act={act}/>}<Evaluation r={r} rubric={rubric} t={t} u={u} act={act}/></>}

 {r.owned&&<div className="card form-card danger-zone"><h3>Media və məlumat idarəetməsi</h3><p>{r.expires_at&&!r.media_deleted?'Medianın silinmə vaxtı '+new Date(r.expires_at*1000).toLocaleString('en-GB',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}).replaceAll('/','.')+'. ':''}Media silindikdə mühazirə və hesabat saxlanılır. Tam silmə bütün materialları ləğv edir.</p><div className="actions">{!r.media_deleted&&<button className="secondary" onClick={()=>{if(confirm('Orijinal media həmişəlik silinəcək. Ekspert təsdiqləməyibsə, təkrar video/audio qiymətləndirilməsi mümkün olmayacaq. Davam edək?'))act('/delete-media?acknowledge_unreviewed=true')}}>Yalnız media sil</button>}<button className="danger" onClick={async()=>{if(confirm('Bütün mühazirə və paylaşım silinəcək. Davam edək?')){if(await act('','DELETE'))back()}}}>Tam sil</button></div></div>}</>}</>
}
const azMonths='yanvar fevral mart aprel may iyun iyul avqust sentyabr oktyabr noyabr dekabr'.split(' ')
function registrationDate(seconds,lang){
 if(!seconds)return '—'
 const d=new Date(seconds*1000)
 if(lang==='az')return [d.getDate(),azMonths[d.getMonth()],d.getFullYear()].join(' ')
 return new Intl.DateTimeFormat(lang,{day:'numeric',month:'long',year:'numeric'}).format(d)
}
function Profile({u,t,lang,setUser}){
 const [editing,setEditing]=useState(false),[draft,setDraft]=useState({})
 const {name='',email='',phone='',current_password=''}=draft
 const changingEmail=email.trim().toLowerCase()!==u.email
 const fields={name:['text','name',120],email:['email','email',254],phone:['tel','tel',32],current_password:['password','current-password',128]}
 const [busy,setBusy]=useState(false),[message,setMessage]=useState('')
 const initials=u.name.trim().split(/\s+/).slice(0,2).map(w=>w[0]).join('').toLocaleUpperCase(lang)
 const joined=registrationDate(u.created,lang)
 async function save(e){
   e.preventDefault()
   if(busy||name.trim().length<2)return
   setBusy(true)
   try{
     const profile=await api('/me','PATCH',{name,phone,...(changingEmail?{email,current_password}:{})})
     setUser(current=>current?.id===profile.id?profile:current)
     setEditing(false)
     setDraft({})
     setMessage('profileSaved')
   }catch(err){setMessage(['invalid_phone','invalid_email','wrong_password','email_taken'].includes(err.message)?err.message:'profileError')}finally{setBusy(false)}
 }
 return <section className="card profile">
  <header><div className="avatar">{initials}</div>
   <div><h1>{u.name}</h1><span>{t(u.role)}</span></div>
  </header>
  <div className="profile-body">
   <div className="profile-title"><h2>{t('profileTitle')}</h2>
    {!editing&&<button className="secondary" onClick={()=>{setDraft({name:u.name,email:u.email,phone:u.phone||''});setEditing(true);setMessage('')}}>{t('edit')}</button>}
   </div>
   <form onSubmit={save}>
    <dl>{[['name',u.name],['email',u.email],...(editing&&changingEmail?[['current_password','']]:[]),['phone',u.phone||'—'],['accountType',t(u.role)],['joined',joined]].map(([key,value])=>
     <div key={key}><dt>{editing&&fields[key]?<label htmlFor={'profile-'+key}>{t(key)}</label>:t(key)}</dt>
      <dd>{editing&&fields[key]?<input id={'profile-'+key} type={fields[key][0]} autoFocus={key==='name'} required={key!=='phone'} disabled={busy}
       autoComplete={fields[key][1]} minLength={key==='name'?2:undefined} maxLength={fields[key][2]} value={draft[key]||''}
       onChange={e=>{setDraft({...draft,[key]:e.target.value});setMessage('')}}/>:value}</dd>
     </div>)}</dl>
    {editing&&<div className="actions"><button className="primary" disabled={busy||name.trim().length<2}>{busy?t('saving'):t('save')}</button>
     <button type="button" className="secondary" disabled={busy} onClick={()=>{setDraft({});setEditing(false);setMessage('')}}>{t('cancel')}</button></div>}
    {message&&<p role={message==="profileSaved"?"status":"alert"}>{t(message)}</p>}
   </form>
  </div>
 </section>
}
function App(){const [lang,setLang]=useState(localStorage.getItem('sunbul-lang')||'az'),[u,setUser]=useState(undefined),[rows,setRows]=useState([]),[courses,setCourses]=useState([]),[rubric,setRubric]=useState(null),[page,changePage]=useState('home'),[id,setId]=useState(''),[error,setError]=useState(''),[search,setSearch]=useState(''),[join,setJoin]=useState(''),[mobile,setMobile]=useState(false);const t=(k,fallback=k)=>dict[lang]?.[k]||dict.az[k]||fallback
 useEffect(()=>{api('/me').then(setUser).catch(()=>setUser(null))},[])
 useEffect(()=>{localStorage.setItem('sunbul-lang',lang);document.documentElement.lang=lang},[lang])
 const refresh=async()=>{if(!u)return;try{setRows(await api('/lectures'));setCourses(await api('/courses'));setRubric(await api('/rubric'));setError(old=>old==='Failed to fetch'?'':old)}catch(e){setError(e.message)}}
 const [tab,changeTab]=useState('raw')
 const navigate=(target,lecture='',section='raw',push=true)=>{
   if(push)history.pushState({target,lecture,section},'',location.pathname+'#'+(lecture?[target,lecture,section].join('/'):target))
   changePage(target);setId(lecture);changeTab(section);setMobile(false);window.scrollTo(0,0)
 }
 const open=lecture=>{refresh();navigate('detail',lecture)}
 const setPage=target=>navigate(target)
 useEffect(()=>{
   if(!u)return
   const sync=()=>{
     const [target,lecture,section]=location.hash.slice(1).split('/')
     const allowed=['home','courses','lectures','settings',...(u.role==='teacher'?['new']:u.role==='student'?['join']:[])]
     if(target==='detail'&&/^[a-f0-9]{32}$/.test(lecture))navigate(target,lecture,['evaluation'].includes(section)?section:'raw',false)
     else if(target.startsWith('join=')&&u.role==='student'){setJoin(target.slice(5));navigate('join','','raw',false)}
     else navigate(allowed.includes(target)?target:'home','','raw',false)
   }
   sync();window.addEventListener('popstate',sync);return()=>window.removeEventListener('popstate',sync)
 },[u?.id])
 useEffect(()=>{if(!u)return;refresh();const timer=setInterval(refresh,6000);return()=>clearInterval(timer)},[u?.id])
 if(u===undefined)return <div className="loading"><Brand/>Yüklənir...</div>
 if(!u)return <Auth t={t} lang={lang} setLang={setLang} setUser={x=>{setUser(x)}}/>
 const nav=[['home',LayoutDashboard],['lectures',Library],...(u.role==='teacher'?[['courses',BookOpen],['new',Plus]]:u.role==='student'?[['courses',BookOpen],['join',Link2]]:[]),['settings',Settings]]
 return <div className="app-shell">{mobile&&<button className="menu-shade" aria-label={t('cancel')} onClick={()=>setMobile(false)}/>}<aside className={'sidebar '+(mobile?'mobile-open':'')}><Brand/><nav>{nav.map(([key,Icon])=><button className={(page===key||key==='lectures'&&page==='detail')?'active':''} key={key} onClick={()=>{setPage(key);setMobile(false)}}><Icon size={19}/>{t(key)}</button>)}</nav><div className="sidebar-bottom"><button className="logout" onClick={async()=>{await api('/logout','POST');history.replaceState(null,'',location.pathname);setUser(null);setRows([]);setId('');setJoin('');setCourses([]);setError('')}}><LogOut size={18}/>{t('logout')}</button></div></aside><div className="main"><header className="header"><div className="header-left"><button className="mobile-menu" aria-label="Menu" aria-expanded={mobile} onClick={()=>setMobile(!mobile)}>{mobile?<X/>:<Menu/>}</button><span>{page==='detail'?t('lectures'):t(page)}</span></div><div className="header-right"><Theme/>{page!=='settings'&&<Language lang={lang} setLang={setLang}/>}<button className="avatar" aria-label={t('profileTitle')} title={t('profileTitle')} onClick={()=>setPage('settings')}>{u.name[0]?.toLocaleUpperCase(lang)}</button><div className="header-user"><strong>{u.name}</strong><small>{t(u.role)}</small></div></div></header><main className="content">{error&&<div className="notice error" onClick={()=>setError('')}>{error}</div>}{page==='home'&&<Dashboard u={u} rows={rows} t={t} open={open} setPage={setPage}/ >}{page==='lectures'&&<><div className="page-title"><div><h1>{t('lectures')}</h1><p>{rows.length} {t('total').toLowerCase()}</p></div>{u.role==='teacher'&&<button className="primary" onClick={()=>setPage('new')}><Plus size={18}/>{t('new')}</button>}</div><div className="card"><div className="card-head"><div className="search"><Search size={18}/><input placeholder={t('search')} value={search} onChange={e=>setSearch(e.target.value)}/></div></div><LectureList rows={rows.filter(r=>(r.title+' '+r.subject).toLowerCase().includes(search.toLowerCase()))} open={open} t={t}/></div></>}{page==='new'&&u.role==='teacher'&&<><div className="page-title"><div><h1>{t('new')}</h1><p>Faylı seçin və emalı başladın.</p></div></div><Upload t={t} courses={courses} open={open} u={u}/></>}{page==='detail'&&<Detail tab={tab} setTab={k=>navigate('detail',id,k)} key={id} id={id} u={u} courses={courses} t={t} rubric={rubric} back={()=>setPage('lectures')} refresh={refresh}/ >}{page==='courses'&&u.role==='student'&&<><h1>{t('courses')}</h1><Groups student rows={rows} open={open} t={t}/></>}{page==='courses'&&u.role==='teacher'&&<><h1>{t('courses')}</h1><div className="card form-card"><h3>{t('newFolder')}</h3><p>{t('folderHint')}</p><FolderForm t={t} refresh={refresh}/></div><Groups rows={rows} courses={courses} open={open} t={t} refresh={refresh}/></>}{page==='join'&&u.role==='student'&&<><h1>{t('join')}</h1><form className="card form-card" onSubmit={async e=>{e.preventDefault();try{let token=join.trim();if(token.includes('#join='))token=decodeURIComponent(token.split('#join=')[1]);const x=await api('/join','POST',{token});refresh();open(x.id)}catch(x){setError(x.message)}}}><label>{t('link')}<input value={join} onChange={e=>setJoin(e.target.value)} required/></label><button className="primary">{t('join')}</button></form></>}{page==='settings'&&<Profile u={u} t={t} lang={lang} setUser={setUser}/>}</main></div></div>
}
createRoot(document.getElementById('root')).render(<App/>)
