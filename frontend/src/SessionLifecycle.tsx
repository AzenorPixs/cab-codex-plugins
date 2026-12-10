import {TableFiller,TableNavigation,useTableSearch} from './TableNavigation'
import {cycleDuration} from './RunView'
import {formatCostValue} from './cycleTokens'
import {useTablePageSize} from './Appearance'
import {newRequestId} from './requestId'
import {useEffect,useRef,useState} from 'react'
import {Link} from '@tanstack/react-router'
import {useQuery,useQueryClient} from '@tanstack/react-query'
import {api} from './api'
import {Shape,ShapeStream} from '@electric-sql/client'
import type {Project} from './Projects'
import {SessionPinCell,SessionPinHeader} from './SessionPins'

export type ClosedRecovery={run_id:string;closure_receipt:string}
export type Evaluation={run_id:string;action:string;state:string;suspension:string;reasons:string[];archive_allowed:boolean;archive_index?:{id:number;state:string};archive_path?:string;evaluation_digest?:string;evidence_digest?:string;closed_recovery?:ClosedRecovery|null}

export function ClosedRecoveryLink({projectId,recovery}:{projectId:string;recovery:ClosedRecovery}){
  return <Link to="/projects/$projectId/runs/$runId" params={{projectId,runId:recovery.run_id}}
    title={recovery.closure_receipt}>Change clôturé · RUN de reprise</Link>
}
const reasons:Record<string,string>={
  'session-git-index-protected':'L’index Git de cette session doit être conservé tant que sa livraison n’est pas confirmée.',
  'session-archive-index-open':'L’archivage est bloqué car l’index Git de la session est encore ouvert.',
  'session-not-closed':'La session doit être clôturée sur preuves avant suppression.',
  'session-delete-protected':'Les conditions de suppression ne sont pas réunies.',
  'session-delete-preview-stale':'Les liens ont changé. Fermez cette fenêtre et vérifiez à nouveau.',
  'session-shared-coordination-protected':'D’autres sessions utilisent encore ses avis de coordination.',
  'session-incident-unresolved':'Un incident non résolu référence encore cette session.',
  'session-receipt-pending':'Un reçu d’exécution reste à réconcilier.',
  'session-reservation-protected':'Une réservation de cette session est encore active.',
  'session-shared-lease-protected':'Une autre session utilise un bail lié à cette exécution.',
  'session-shared-stage-protected':'Une autre session dépend encore d’une étape de cette session.',
  'session-proof-unavailable':'Les preuves de clôture sont indisponibles.',
  'legacy-service-still-running':'Le composant historique fonctionne encore.',
  'legacy-service-observation-unavailable':'Le retrait du composant historique ne peut pas être vérifié.',
  'finalization-contract-required':'Le contrat initial de finalisation manque.',
  'reserved-review-required':'La décision finale réservée à l’autorité du RUN est attendue.',
  'finalization-policy-divergent':'Le contrat et son empreinte ne concordent pas.',
  'finalization-owner-inactive':'Le compte propriétaire du RUN est inactif.',
  'closure-effects-protected':'Un effet reste en cours, inconnu ou conserve un bail.',
  'closure-measurement-open':'Une période de mesure est encore ouverte.',
  'closure-exception-unresolved':'Une exception attend une décision.',
  'change-still-open':'Le change est encore ouvert.',
  'archive-missing-or-ambiguous':'L’archive est absente ou ambiguë.',
  'archive-tasks-incomplete':'Les tâches sont absentes ou incomplètes.',
  'historical-tasks-incomplete':'Les tâches sont absentes ou incomplètes.',
  'historical-proof-unavailable':'Une preuve documentaire requise est indisponible.',
  'service-terminal-proof-required':'Session de service : aucune preuve de fin. Les tâches ne sont pas applicables.',
  'explicit-historical-confirmation-required':'Une régularisation historique exige votre confirmation explicite.',
  'accepted-source-stale':'Les sources ont changé depuis leur acceptation.',
  'accepted-receipt-stale':'Les reçus ne prouvent plus l’acceptation courante.',
  'final-acceptance-required':'La revue finale n’a pas été acceptée.',
  'legacy-terminal-proof-missing':'Le snapshot importé ne prouve pas la clôture de cette identité.',
  'legacy-snapshot-divergent':'Le snapshot et sa référence d’import ne concordent pas.',
  'legacy-terminal-proof-unavailable':'La preuve de clôture importée est indisponible.',
  'maintenance-in-progress':'Une maintenance est en cours.',
  'terminal-proof-required':'Une preuve terminale manque.',
  'terminal-receipt-missing':'Le reçu de clôture manque.',
  'terminal-audit-missing':'Le reçu de clôture n’a pas de trace d’audit correspondante.',
}
export function reasonText(code:string){
  if(code.startsWith('evidence:')){const [,id,why]=code.split(':');return `Preuve « ${id} » : ${({'missing':'manquante','source-stale':'les sources ont changé','not-passed':'le contrôle n’est pas satisfait','producer-inactive':'producteur désactivé','receipt-stale':'le reçu ne correspond plus','integrity':'empreinte divergente','scope':'périmètre divergent'} as Record<string,string>)[why]||why}.`}
  if(code.startsWith('artifact:'))return 'Les preuves ne concernent pas le même artefact.'
  return reasons[code]||code
}
const runStates:Record<string,string>={
  WORKING:'In progress',REVIEW_PENDING:'In review',ACCEPTED:'Accepted',
  FINALIZATION_PENDING:'Awaiting closure',FINALIZING:'Finalizing',CLOSURE_INVALID:'Closure issue',
  BLOCKING:'Stopping',BLOCKED:'Blocked',CLOSED:'Closed',CANCELLED_BEFORE_START:'Cancelled before start',
}
const protections:Record<string,string>={STOP:'Stopped',PAUSE:'Paused',IMPORT_PROTECTED:'Import protected'}
export function runStateLabel(state:string,suspension=''){
  return (suspension==='STOP'||suspension==='PAUSE'?protections[suspension]:runStates[state])||'Unknown'
}
export function runProtection(suspension:string){return suspension==='IMPORT_PROTECTED'?protections[suspension]:null}
export function useEvaluations(projectId:string){return useQuery({queryKey:['closures',projectId],queryFn:()=>api<{evaluations:Evaluation[]}>('closures?'+new URLSearchParams({project_id:projectId})),refetchInterval:5000})}
export function SessionActions({projectId,runId,evaluation}:{projectId:string;runId:string;evaluation?:Evaluation}){
  const client=useQueryClient();const dialog=useRef<HTMLDialogElement>(null);const [view,setView]=useState<Evaluation>();const [pending,setPending]=useState(false);const [error,setError]=useState('');const [reason,setReason]=useState('');const [authorized,setAuthorized]=useState(false)
  const request=useRef(newRequestId())
  useEffect(()=>{if(view&&!dialog.current?.open)dialog.current?.showModal()},[view])
  async function refresh(){await client.invalidateQueries({queryKey:['closures',projectId]});await client.invalidateQueries({queryKey:['session-archives']})}
  async function recheck(){setPending(true);setError('');try{const result=await api<Evaluation>('command',{name:'run.reevaluate',data:{project_id:projectId,run_id:runId}});setView(result);setAuthorized(false);await refresh()}catch(e){setError(e instanceof Error?e.message:'Réévaluation impossible.');setView(evaluation||{run_id:runId,action:'blocked',state:'',suspension:'',reasons:[],archive_allowed:false})}finally{setPending(false)}}
  async function closeHistorical(){if(!view?.archive_path||!view.evidence_digest)return;setPending(true);setError('');try{await api('command',{name:'run.close_historical',data:{project_id:projectId,run_id:runId,archive_path:view.archive_path,evidence_digest:view.evidence_digest,receipt_id:'WEB-HISTORY-'+request.current,developer_authorized:authorized,authorization:'Confirmation explicite de l’administrateur dans l’interface CAB pour ce RUN et ses preuves.',reason}});setView(await api<Evaluation>('command',{name:'run.reevaluate',data:{project_id:projectId,run_id:runId}}));await refresh()}catch(e){setError(e instanceof Error?e.message:'Clôture refusée.')}finally{setPending(false)}}
  async function archive(){if(!evaluation?.evaluation_digest)return;setPending(true);setError('');try{await api('command',{name:'session.archive',data:{project_id:projectId,run_id:runId,evaluation_digest:evaluation.evaluation_digest,request_id:'WEB-ARCHIVE-'+request.current}});await refresh()}catch(e){setError(e instanceof Error?reasonText(e.message):'Archivage refusé.');setView(evaluation)}finally{setPending(false)}}
  const tone=evaluation?.action==='historical'?'historical':evaluation&&(['close','normalize','closed'].includes(evaluation.action))?'ready':'blocked'
  const hint=evaluation?.reasons.map(reasonText).join(' ')||'Réévaluer les preuves et clôturer si les conditions sont réunies.'
  return <div className="session-actions"><button type="button" className={'lifecycle-icon '+tone} disabled={pending} aria-label={'Réévaluer/clôturer '+runId} title={hint} onClick={()=>void recheck()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M20 7V3l-3 3a8 8 0 1 0 3 9M8 12l3 3 5-6"/></svg></button>{evaluation?.archive_allowed&&<button type="button" className="lifecycle-icon ready" disabled={pending} aria-label={'Archiver la session '+runId} title="Archiver cette session clôturée" onClick={()=>void archive()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M4 8h16v12H4zM3 4h18v4H3zM9 12h6"/></svg></button>}
    <SessionTrash projectId={projectId} runId={runId}/><dialog ref={dialog} className="lifecycle-dialog" onClose={()=>setView(undefined)}><h2>Réévaluer / clôturer</h2><p><strong>{runId}</strong> · {view&&runStateLabel(view.state,view.suspension)}</p>{view&&runProtection(view.suspension)&&<p>{runProtection(view.suspension)}</p>}{view?.reasons.map(r=><p key={r}>{reasonText(r)}</p>)}{view?.archive_index?.state==='OPEN'&&<p>Index Git n° {view.archive_index.id} · <code>{view.archive_index.state}</code></p>}{view?.archive_path&&<p>Archive : <code>{view.archive_path}</code></p>}{view?.action==='closed'&&<p>La clôture est prouvée. La session peut être archivée si le bouton est disponible.</p>}{view?.action==='historical'&&<><p>Cette régularisation ne reconstitue aucune acceptation normale et ne rejoue aucun travail.</p><label>Justification<textarea value={reason} onChange={event=>setReason(event.target.value)} minLength={10} maxLength={4000}/></label><label className="historical-consent"><input type="checkbox" checked={authorized} onChange={event=>setAuthorized(event.target.checked)}/>J’autorise explicitement cette régularisation historique sur les preuves présentées.</label><button type="button" disabled={pending||!authorized||reason.trim().length<10} onClick={()=>void closeHistorical()}>Confirmer la clôture historique</button></>}{error&&<p role="alert">{error}</p>}<button type="button" onClick={()=>dialog.current?.close()}>Fermer</button></dialog>
  </div>
}
type DeletePreview={allowed:boolean;allowed_without_closure:boolean;reasons:string[];deletion_digest:string;shared:{kind:string;label:string;preserved:boolean;runs:{project:string;run_id:string}[]}[]}
export function SessionTrash({projectId,runId}:{projectId:string;runId:string}){
  const client=useQueryClient();const dialog=useRef<HTMLDialogElement>(null);const request=useRef(newRequestId())
  const [preview,setPreview]=useState<DeletePreview>();const [pending,setPending]=useState(false);const [error,setError]=useState('');const [confirmed,setConfirmed]=useState(false);const [sharedConfirmed,setSharedConfirmed]=useState(false)
  const [withoutClosure,setWithoutClosure]=useState(false)
  const canRemove=preview&&confirmed&&(!preview.shared.length||sharedConfirmed)
    && (preview.allowed || (preview.allowed_without_closure&&withoutClosure))
  async function open(){
    setPending(true);setError('');setConfirmed(false);setSharedConfirmed(false);setWithoutClosure(false)
    try{setPreview(await api<DeletePreview>('command',{name:'session.delete_preview',data:{project_id:projectId,run_id:runId}}))}
    catch(e){setPreview(undefined);setError(e instanceof Error?reasonText(e.message):'Vérification impossible.')}
    finally{setPending(false);dialog.current?.showModal()}
  }
  async function remove(){
    if(!preview||!canRemove)return
    setPending(true);setError('')
    try{
      await api('command',{name:'session.delete',data:{
        project_id:projectId,run_id:runId,request_id:'WEB-DELETE-'+request.current,
        expected_deletion_digest:preview.deletion_digest,confirm_irreversible:confirmed,
        confirm_shared:sharedConfirmed,confirm_without_closure:withoutClosure,
      }})
      dialog.current?.close()
      await client.invalidateQueries({queryKey:['closures',projectId]})
      await client.invalidateQueries({queryKey:['session-archives']})
      await client.invalidateQueries({queryKey:['sessions',projectId]})
    }catch(e){setError(e instanceof Error?reasonText(e.message):'Suppression refusée.')}
    finally{setPending(false)}
  }
  return <>
    <button type="button" className="lifecycle-icon danger session-trash" disabled={pending} title="Supprimer définitivement cette session de CAB" aria-label={'Supprimer définitivement '+runId} onClick={()=>void open()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/></svg></button>
    <dialog ref={dialog} className="lifecycle-dialog deletion-dialog">
      <h2>Suppression définitive</h2>
      <p><strong>{runId}</strong></p>
      <p className="deletion-warning">Attention : cette action est irréversible. La session et ses données propres seront supprimées de CAB.</p>
      <p>Le projet, ses fichiers et les ressources partagées seront conservés.</p>
      {preview?.reasons.map(reason=><p role="alert" key={reason}>{reasonText(reason)}</p>)}
      {!!preview?.shared.length&&<section className="shared-warning">
        <h3>Attention : ressources CAB partagées</h3>
        <p>Vérifiez les liens avec les autres sessions.</p>
        {preview.shared.map(group=><details key={group.kind}><summary>{group.label} · {group.runs.length} autre(s) RUN</summary>
          {!!group.runs.length&&<ul>{group.runs.map(row=><li key={row.project+row.run_id}><Link to="/projects/$projectId/runs/$runId" params={{projectId:row.project,runId:row.run_id}}>{row.project} / {row.run_id}</Link></li>)}</ul>}
        </details>)}
        <label className="historical-consent"><input type="checkbox" checked={sharedConfirmed} onChange={e=>setSharedConfirmed(e.target.checked)}/>J’ai vérifié les liens et les ressources partagées indiqués.</label>
      </section>}
      <label className="historical-consent"><input type="checkbox" checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/>Je comprends que cette suppression est irréversible.</label>
      {preview?.allowed_without_closure&&<label className="historical-consent"><input type="checkbox" checked={withoutClosure} onChange={e=>setWithoutClosure(e.target.checked)}/>J’autorise la suppression de cette session sans preuve de clôture.</label>}
      {error&&<p role="alert">{error}</p>}
      <div className="deletion-buttons">
        <button type="button" disabled={pending} onClick={()=>dialog.current?.close()}>Annuler</button>
        <button type="button" className="danger" disabled={pending||!canRemove} onClick={()=>void remove()}>Supprimer définitivement</button>
      </div>
    </dialog>
  </>
}
export type SessionCycleTotals={duration_seconds?:number|null;duration_complete?:boolean;total_cost?:string|null}
export function readSessionCycleTotals(value:unknown):SessionCycleTotals|undefined{
  return value&&typeof value==='object'?value as SessionCycleTotals:undefined
}
export type SessionStageProgress={completed:number|null;total:number;last_stage:string}

export function readSessionStageProgress(value:unknown):SessionStageProgress|undefined{
  if(!value||typeof value!=='object')return undefined
  const {completed,total,last_stage}=value as Partial<SessionStageProgress>
  if(typeof total!=='number'||!Number.isInteger(total)||total<1||typeof last_stage!=='string')return undefined
  if(completed!==null&&(typeof completed!=='number'||!Number.isInteger(completed)||completed<0||completed>total))return undefined
  return {completed,total,last_stage}
}

export function sessionStageCount(progress?:SessionStageProgress){
  return progress?.completed==null?'Non renseigné':`${progress.completed}/${progress.total}`
}

export function SessionStageCell({progress}:{progress?:SessionStageProgress}){
  return <td data-label="Étape"><span>{sessionStageCount(progress)}</span><small>{progress?.last_stage||'—'}</small></td>
}

export function sessionProfileLabel(mode?:string){
  return mode==='service'?'Service':mode==='piloted'?'Pilotée':mode==='direct'?'Directe':'—'
}
export function sessionTasksLabel(mode:string|undefined,done:number|null|undefined,total:number|null|undefined){
  return mode==='service'?'Sans objet':total==null||done==null?'—':`${done}/${total}`
}
export function SessionTableHeader({showProject,archived=false,pinned=false}:{
  showProject:boolean;archived?:boolean;pinned?:boolean
}){
  const columns=['RUN / Session','Change','Profil','État','Étape','Tâches réalisées',
    pinned?'Actualisation / Archivage':archived?'Archivage':'Actualisations','Durée','Coût','Actions']
  return <thead><tr>{showProject&&<th scope="col"><span>Projets</span></th>}
    <SessionPinHeader/>{columns.map(label=><th key={label} scope="col"><span>{label}</span></th>)}
  </tr></thead>
}
export function SessionCycleCells({totals}:{totals?:SessionCycleTotals}){
  return <><td data-label="Durée">{cycleDuration(totals?.duration_seconds,totals?.duration_complete)}</td>
    <td data-label="Coût">{formatCostValue(totals?.total_cost)||'—'}</td></>
}
export type ArchivedSession={replacement?:{run_id:string}|null;project_id:string;run_id:string;session_id:string;change:string;state:string;suspension?:string;mode?:string;stage:number|null;cycle_steps?:number;cycle_profile?:string;tasks_done?:number|null;tasks_total?:number|null;cycle_totals?:SessionCycleTotals;stage_progress?:SessionStageProgress;archived_at:string}
type ArchivePage={sessions:ArchivedSession[];page:number;total_pages:number;total:number;has_next:boolean}
export function SessionArchives({projectId,routeId,projects=[]}:{projectId?:string;routeId?:string;projects?:Project[]}){
  const pageSize=useTablePageSize('archives')
  const navigation=useTableSearch()
  const {page,setPage}=navigation
  const search=navigation.query.trim()
  const [liveError,setLiveError]=useState('');const client=useQueryClient()
  const [liveMetrics,setLiveMetrics]=useState(new Map<string,{
    totals?:SessionCycleTotals;progress?:SessionStageProgress
  }>())
  const query=useQuery({queryKey:['session-archives',projectId||null,page,pageSize,search],networkMode:'always',queryFn:()=>{const params=new URLSearchParams({page:String(page),page_size:String(pageSize)});if(projectId)params.set('project_id',projectId);if(search)params.set('search',search);return api<ArchivePage>('session-archives?'+params)},refetchInterval:5000})
  useEffect(()=>setPage(1),[projectId])
  useEffect(()=>{if(query.data&&query.data.page!==page)setPage(query.data.page)},[query.data?.page,page])
  useEffect(()=>{
    const controller=new AbortController();setLiveMetrics(new Map())
    const stream=new ShapeStream({url:new URL(projectId?'/api/v1/sync/sessions':'/api/v1/sync/project-archives',location.origin).href,params:projectId?{project_id:projectId}:undefined,signal:controller.signal,onError:()=>{setLiveError('Suivi temporairement indisponible · reconnexion en cours');return {}}})
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(({rows})=>{
      const metrics=new Map<string,{totals?:SessionCycleTotals;progress?:SessionStageProgress}>()
      for(const row of rows){
        metrics.set(JSON.stringify([row.project_id,row.run_id]),{
          totals:readSessionCycleTotals(row.cycle_totals),
          progress:readSessionStageProgress(row.stage_progress),
        })
      }
      setLiveMetrics(metrics);setLiveError('')
      void client.invalidateQueries({queryKey:['session-archives',projectId||null]}).catch(()=>setLiveError('Actualisation des archives temporairement indisponible.'))
    })
    return ()=>{unsubscribe();controller.abort()}
  },[projectId,client])
  const current=query.data?.page||page,pages=query.data?.total_pages||1
  return <section><p className="eyebrow">SESSIONS CONSERVÉES</p>{query.error&&<p role="alert">{query.error.message}</p>}{liveError&&<p role="status">{liveError}</p>}<div className="table-wrap"><table className="monitor-table"><SessionTableHeader showProject={!projectId} archived/><tbody>{query.data?.sessions.map(row=>{
    const project=projects.find(project=>project.id===row.project_id)
    const key=JSON.stringify([row.project_id,row.run_id])
    const metrics=liveMetrics.get(key)
    return <ArchivedSessionRow key={key} row={row}
      project={project} routeId={routeId} showProject={!projectId}
      totals={metrics?.totals} progress={metrics?.progress}/>
  })}
    <TableFiller count={query.data?.sessions.length??0} columns={projectId?11:12}
      empty={query.data?(search?'Aucun résultat.':'Aucune session archivée.'):undefined}/>
    </tbody></table></div>
    <TableNavigation {...navigation} label="Pagination des archives" searchLabel="Rechercher dans les archives"
      current={current} pages={pages} total={query.data?.total} busy={query.isFetching||!query.data}/>
  </section>
}

export function ArchivedSessionRow({row,project,routeId,showProject,totals,progress}:{
  row:ArchivedSession;project?:Project;routeId?:string;showProject:boolean;totals?:SessionCycleTotals;progress?:SessionStageProgress
}){
    const id=row.project_id,route=routeId||project?.identifier||id
    return <tr key={`${id}:${row.run_id}`}>
      {showProject&&<td data-label="Projets"><Link className="text-button" to="/projects/$projectId" params={{projectId:route}}>{project?.identifier||id}</Link></td>}
      <SessionPinCell projectId={id} runId={row.run_id}/>
      <td data-label="RUN / Session"><Link className="text-button" to="/projects/$projectId/runs/$runId" params={{projectId:route,runId:row.run_id}}>{row.run_id}</Link><small>{row.session_id}</small></td>
      <td data-label="Change">{row.change}</td>
      <td data-label="Profil">{sessionProfileLabel(row.mode)}</td>
      <td data-label="État"><span className="badge">{runStateLabel(row.state,row.suspension)}</span>{runProtection(row.suspension||'')&&<small className="protection-label">{runProtection(row.suspension||'')}</small>}{row.replacement&&<small><Link to="/projects/$projectId/runs/$runId" params={{projectId:route,runId:row.replacement.run_id}}>Replacement</Link></small>}</td>
      <SessionStageCell progress={progress??readSessionStageProgress(row.stage_progress)}/>
      <td data-label="Tâches réalisées">{sessionTasksLabel(row.mode,row.tasks_done,row.tasks_total)}</td>
      <td data-label="Archivage">{new Date(row.archived_at).toLocaleString('fr-FR')}</td>
      <SessionCycleCells totals={totals??row.cycle_totals}/>
      <td data-label="Actions"><div className="session-actions"><SessionTrash projectId={id} runId={row.run_id}/></div></td>
    </tr>
}
