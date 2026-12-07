import {TableFiller,TableNavigation,useTableSearch} from './TableNavigation'
import {useTablePageSize} from './Appearance'
import {useEffect,useLayoutEffect,useRef,useState,type KeyboardEvent} from 'react'
import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {Shape,ShapeStream} from '@electric-sql/client'
import {api} from './api'
import {type Project} from './Projects'
import './ProjectIncidents.css'

type RecordValue=Record<string,unknown>
type IncidentProject=Pick<Project,'identifier'|'name'>
type Incident={incident_id:string;project_id:string;run_id:string|null;has_coding_session?:boolean;category:string;summary:string;evidence:RecordValue[];state:string;claim:RecordValue;resolution:RecordValue;created:string;purge_revision?:string|null;project?:IncidentProject}
type IncidentSelection={scope:string|null;incident:Incident}
type Registry={incidents:Incident[];total:number;page:number;page_size:number;has_next:boolean}
const incidentTabs=[{id:'ongoing',label:'En cours'},{id:'resolved',label:'Résolus'}] as const
type IncidentTab=(typeof incidentTabs)[number]['id']
const record=(value:unknown):value is RecordValue=>!!value&&typeof value==='object'&&!Array.isArray(value)
function registry(value:unknown,global:boolean):Registry{
  if(!record(value)||!Array.isArray(value.incidents)||!Number.isSafeInteger(value.total)||Number(value.total)<0||!Number.isSafeInteger(value.page)||Number(value.page)<1||!Number.isSafeInteger(value.page_size)||Number(value.page_size)<1||typeof value.has_next!=='boolean')throw new Error('Registre CCAB invalide.')
  for(const row of value.incidents){
    if(!record(row)||!['incident_id','project_id','category','summary','state','created'].every(key=>typeof row[key]==='string')||(row.run_id!==null&&typeof row.run_id!=='string')||(row.purge_revision!=null&&typeof row.purge_revision!=='string')||!Array.isArray(row.evidence)||!row.evidence.every(record)||!record(row.claim)||!record(row.resolution))throw new Error('Déclaration CCAB invalide.')
    if(row.has_coding_session!==undefined&&typeof row.has_coding_session!=='boolean')throw new Error('Session de la déclaration invalide.')
    if(global&&(!record(row.project)||typeof row.project.identifier!=='string'||typeof row.project.name!=='string'))throw new Error('Projet de la déclaration invalide.')
  }
  return value as Registry
}
const stateLabel=(state:string)=>{const labels:Record<string,string>={OPEN:'Ouvert',CLAIMED:'Pris en charge',RESOLVED:'Résolu'};return Object.hasOwn(labels,state)?labels[state]:state}
function IncidentTableState({state}:{state:string}){
  if(state!=='RESOLVED')return <span className="badge">{stateLabel(state)}</span>
  return <svg className="ccab-resolved" role="img" aria-label="Résolu" width="18" height="18"
    viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="m5 12 4 4L19 6"/>
  </svg>
}
const text=(value:unknown)=>typeof value==='string'&&value?value:'—'
function date(value:string|number|undefined){
  if(value===undefined)return '—'
  const parsed=new Date(value);return Number.isNaN(parsed.getTime())?'—':parsed.toLocaleString('fr-FR')
}
function claimExpiry(incident:Incident){
  return typeof incident.claim.until==='number'?incident.claim.until*1000:undefined
}
function IncidentOverview({incident,project,now,close}:{incident:Incident;project:IncidentProject;now:number;close:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{const element=dialog.current;if(element){element.showModal();element.scrollTop=0;element.querySelector('h2')?.focus({preventScroll:true})}},[])
  const until=claimExpiry(incident)
  const projectId=project.identifier||incident.project_id
  return <dialog ref={dialog} className="lifecycle-dialog ccab-dialog" aria-labelledby="ccab-detail-title" onCancel={close} onClose={close}>
    <h2 id="ccab-detail-title" tabIndex={-1}>Déclaration CCAB</h2>
    <dl className="ccab-detail-grid">
      <div><dt>Identifiant</dt><dd>{incident.incident_id}</dd></div>
      <div><dt>Catégorie</dt><dd>{incident.category}</dd></div>
      <div><dt>État</dt><dd>{stateLabel(incident.state)}</dd></div>
      <div><dt>Déclaré le</dt><dd>{date(incident.created)}</dd></div>
      <div><dt>Projet</dt><dd><Link to="/projects/$projectId" params={{projectId}}>{project.name}</Link></dd></div>
      <div><dt>RUN</dt><dd>{incident.run_id||'—'}</dd></div>
      {incident.has_coding_session&&incident.run_id&&<div><dt>Session de codage</dt>
        <dd><Link to="/projects/$projectId/runs/$runId" params={{projectId,runId:incident.run_id}}>Ouvrir la session</Link></dd>
      </div>}
    </dl>
    <h3>Résumé</h3><p className="ccab-detail-text">{incident.summary}</p>
    <h3>Preuves ({incident.evidence.length})</h3>{incident.evidence.length?<ol className="ccab-evidence">{incident.evidence.map((item,index)=><li key={index}><span>{text(item.reference)}</span><code>{text(item.sha256)}</code></li>)}</ol>:<p>Aucune preuve enregistrée.</p>}
    <h3>Prise en charge</h3>{Object.keys(incident.claim).length?<dl className="ccab-detail-grid"><div><dt>Identifiant du claim</dt><dd>{text(incident.claim.id)}</dd></div><div><dt>Responsable</dt><dd>{text(incident.claim.actor)}</dd></div><div><dt>Bail jusqu’au</dt><dd>{date(until)}{until!==undefined&&until<=now?' · Expiré':''}</dd></div></dl>:<p>Aucune prise en charge enregistrée.</p>}
    <h3>Résolution</h3>{Object.keys(incident.resolution).length?<pre>{JSON.stringify(incident.resolution,null,2)}</pre>:<p>Aucune résolution enregistrée.</p>}
    <details><summary>Déclaration complète (JSON)</summary><pre>{JSON.stringify(incident,null,2)}</pre></details>
    <div className="form-actions"><button type="button" onClick={close}>Fermer</button></div>
  </dialog>
}
function IncidentPurge({incident,close}:{incident:Incident;close:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const queryClient=useQueryClient()
  useEffect(()=>{dialog.current?.showModal()},[])
  const purge=useMutation({
    mutationFn:()=>api<{status:string}>(`projects/${encodeURIComponent(incident.project_id)}/incidents/${encodeURIComponent(incident.incident_id)}/purge`,{expected_revision:incident.purge_revision}),
    onSuccess:async()=>{
      await Promise.all([
        queryClient.invalidateQueries({queryKey:['project-incidents',incident.project_id]}),
        queryClient.invalidateQueries({queryKey:['project-incidents',null]}),
      ])
      close()
    },
  })
  return <dialog ref={dialog} className="lifecycle-dialog" aria-labelledby="ccab-purge-title"
    onCancel={event=>{event.preventDefault();if(!purge.isPending)close()}}>
    <h2 id="ccab-purge-title">Supprimer la déclaration CCAB</h2>
    <p>Confirmer la suppression définitive de <strong>{incident.incident_id}</strong> du registre ?</p>
    {purge.error&&<p role="alert">{purge.error.message}</p>}
    <div className="form-actions">
      <button type="button" autoFocus disabled={purge.isPending} onClick={close}>Annuler</button>
      <button type="button" disabled={purge.isPending} onClick={()=>purge.mutate()}>{purge.isPending?'Suppression…':'Supprimer'}</button>
    </div>
  </dialog>
}
export function ProjectIncidents({project}:{project?:Project}){
  const projectId=project?.id??null
  const global=projectId===null
  const endpoint=global?'project-incidents':`projects/${encodeURIComponent(projectId)}/incidents`
  const pageSize=useTablePageSize('incidents')
  const navigation=useTableSearch()
  const {page,setPage}=navigation
  const search=navigation.query.trim()
  const [tab,setTab]=useState<IncidentTab>('ongoing')
  const [selected,setSelected]=useState<IncidentSelection|null>(null)
  const [purgeTarget,setPurgeTarget]=useState<IncidentSelection|null>(null)
  const [liveScope,setLiveScope]=useState<string|null|undefined>()
  const [clockTick,setClockTick]=useState(0)
  const tableWrapper=useRef<HTMLDivElement>(null)
  const queryClient=useQueryClient()
  const query=useQuery({
    queryKey:['project-incidents',projectId,tab,page,pageSize,search],
    queryFn:async()=>registry(await api<unknown>(endpoint+'?'+
      new URLSearchParams({status_group:tab,page:String(page),page_size:String(pageSize),search})),global),
    refetchInterval:liveScope===projectId?false:15000,
  })
  useLayoutEffect(()=>{
    const wrapper=tableWrapper.current
    const table=wrapper?.querySelector('table')
    if(!wrapper||!table)return
    const fit=()=>{
      wrapper.removeAttribute('data-incident-compact')
      wrapper.toggleAttribute('data-incident-compact',table.offsetWidth>wrapper.clientWidth)
    }
    fit()
    const observer=new ResizeObserver(fit)
    observer.observe(wrapper)
    observer.observe(table)
    return ()=>observer.disconnect()
  },[query.data,global])
  useEffect(()=>{
    setLiveScope(undefined)
    const controller=new AbortController()
    const stream=new ShapeStream({
      url:new URL(projectId===null?'/api/v1/sync/global-incident-states':'/api/v1/sync/project-incident-states',location.origin).href,
      params:projectId===null?{}:{project_id:projectId},
      signal:controller.signal,
      onError:()=>{
        if(!controller.signal.aborted)setLiveScope(undefined)
        return {}
      },
    })
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(()=>{
      if(controller.signal.aborted||shape.isLoading())return
      setLiveScope(projectId)
      void queryClient.invalidateQueries({queryKey:['project-incidents',projectId]})
    })
    return ()=>{controller.abort();unsubscribe()}
  },[projectId,queryClient])
  useEffect(()=>{setPage(1);setSelected(null);setPurgeTarget(null)},[projectId])
  useEffect(()=>{if(query.data&&query.data.page!==page)setPage(query.data.page)},[query.data,page])
  const selection=selected?.scope===projectId?selected.incident:null
  const shown=selection?(query.data?.incidents.find(row=>row.incident_id===selection.incident_id)||selection):null
  const shownProject=project??shown?.project
  const now=Date.now()
  let nextExpiry=Infinity
  const detailExpiry=shown?claimExpiry(shown):undefined
  if(detailExpiry!==undefined&&detailExpiry>now)nextExpiry=detailExpiry
  for(const row of query.data?.incidents??[]){
    const expiry=row.state==='CLAIMED'?claimExpiry(row):undefined
    if(expiry!==undefined&&expiry>now)nextExpiry=Math.min(nextExpiry,expiry)
  }
  useEffect(()=>{
    if(!Number.isFinite(nextExpiry))return
    const delay=Math.max(0,Math.min(Math.ceil(nextExpiry-Date.now()),2_147_483_647))
    const timer=window.setTimeout(()=>setClockTick(tick=>tick+1),delay)
    return ()=>window.clearTimeout(timer)
  },[projectId,nextExpiry,clockTick])
  const pages=query.data?Math.max(1,Math.ceil(query.data.total/query.data.page_size)):1
  function selectTab(next:IncidentTab){
    if(next===tab)return
    setTab(next)
    setPage(1)
  }
  function navigateTabs(event:KeyboardEvent<HTMLButtonElement>,index:number){
    let target:number
    if(event.key==='Home')target=0
    else if(event.key==='End')target=incidentTabs.length-1
    else if(event.key==='ArrowLeft'||event.key==='ArrowRight'){
      const direction=event.key==='ArrowLeft'?-1:1
      target=(index+direction+incidentTabs.length)%incidentTabs.length
    }else return
    event.preventDefault()
    selectTab(incidentTabs[target].id)
    event.currentTarget.parentElement?.querySelectorAll<HTMLButtonElement>('[role=tab]')[target]?.focus()
  }
  return <section className="ccab-incidents">
    <nav className="table-tabs" role="tablist" aria-label="État des incidents">
      {incidentTabs.map(({id,label},index)=><button key={id} type="button" role="tab" id={`ccab-tab-${id}`}
        aria-selected={tab===id} aria-controls="ccab-incidents-panel" tabIndex={tab===id?0:-1}
        onClick={()=>selectTab(id)} onKeyDown={event=>navigateTabs(event,index)}>{label}</button>)}
    </nav>
    <div id="ccab-incidents-panel" role="tabpanel" aria-labelledby={`ccab-tab-${tab}`} tabIndex={0}>
    <h2>Registre des Incidents</h2>
    {query.isPending&&<p role="status">Chargement des déclarations…</p>}{query.error&&<p role="alert">Registre CCAB indisponible.</p>}
    <div className="table-wrap" ref={tableWrapper}><table className="monitor-table ccab-table" aria-label="Déclarations d’incident CCAB">
      <thead><tr>{global&&<th scope="col"><span>Projets</span></th>}<th scope="col"><span>Identifiant / RUN</span></th><th scope="col"><span>Catégorie</span></th><th scope="col" className="ccab-summary-column"><span>Résumé</span></th><th scope="col"><span>État</span></th><th scope="col"><span>Déclaré le</span></th><th scope="col"><span>Responsable</span></th><th scope="col"><span>Preuves</span></th><th scope="col"><span>Supprimer</span></th></tr></thead>
      <tbody>
        {query.data?.incidents.map(row=><tr key={row.incident_id}>
          {global&&<td data-label="Projets"><Link className="text-button" to="/projects/$projectId/incidents"
            params={{projectId:row.project?.identifier||row.project_id}}>{row.project?.identifier||row.project?.name||row.project_id}</Link></td>}
          <td data-label="Identifiant / RUN">
            <button type="button" className="text-button ccab-id" onClick={()=>setSelected({scope:projectId,incident:row})} aria-label={`Consulter l’incident ${row.incident_id}`}>{row.incident_id}</button>
            {row.run_id&&<small>{row.run_id}</small>}
          </td>
          <td data-label="Catégorie">{row.category}</td>
          <td data-label="Résumé" className="ccab-summary-column"><span className="ccab-summary">{row.summary}</span></td>
          <td data-label="État"><IncidentTableState state={row.state}/></td>
          <td data-label="Déclaré le">{date(row.created)}</td>
          <td data-label="Responsable">{text(row.state==='RESOLVED'?(row.resolution.actor||row.claim.actor):row.claim.actor)}{row.state==='CLAIMED'&&(claimExpiry(row)??Infinity)<=now&&<small>Bail expiré</small>}</td>
          <td data-label="Preuves">{row.evidence.length}</td>
          <td data-label="Supprimer" className="ccab-purge-cell">{row.state==='RESOLVED'&&row.purge_revision&&
            <button type="button" className="lifecycle-icon danger session-trash" aria-label={`Supprimer la déclaration ${row.incident_id}`} title="Supprimer la déclaration" onClick={()=>setPurgeTarget({scope:projectId,incident:row})}>
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.7" aria-hidden="true"><path d="M4 7h16m-10 0V4h4v3M6.5 7l1 13h9l1-13m-7 3v7m3-7v7"/></svg>
            </button>}
          </td>
        </tr>)}
        <TableFiller count={query.data?.incidents.length??0} columns={global?9:8}
          empty={query.data?(search?'Aucun résultat.':tab==='resolved'?'Aucun incident résolu.':'Aucun incident en cours.'):undefined}/>
      </tbody>
    </table></div>
    <TableNavigation {...navigation} label="Pagination des incidents" searchLabel="Rechercher dans les incidents"
      current={query.data?.page??page} pages={pages} total={query.data?.total} busy={query.isFetching||!query.data}/>
    </div>
    {shown&&shownProject&&<IncidentOverview incident={shown} project={shownProject} now={now} close={()=>setSelected(null)}/>}
    {purgeTarget?.scope===projectId&&<IncidentPurge incident={purgeTarget.incident} close={()=>setPurgeTarget(null)}/>}
  </section>
}
