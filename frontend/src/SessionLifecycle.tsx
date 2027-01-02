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
  'session-worktree-retirement-pending':'Le worktree est encore présent dans Git.',
  'session-archive-retained-worktree-unproven':'La conservation du worktree ne dispose pas de preuves concordantes.',
  'recovery-replay-installation-unproven':'Aucun reçu d’installation vérifié ne correspond de façon unique à la livraison.',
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
export type RunReplacement = {run_id:string;disposition?:string}
export function runStateLabel(state:string,suspension='',replacement?:RunReplacement|null){
  if(state==='CANCELLED_BEFORE_START'&&replacement?.disposition==='superseded-before-implementation')return 'Replaced'
  return (suspension==='STOP'||suspension==='PAUSE'?protections[suspension]:runStates[state])||'Unknown'
}
export function runProtection(suspension:string){return suspension==='IMPORT_PROTECTED'?protections[suspension]:null}
export function useEvaluations(projectId:string){return useQuery({queryKey:['closures',projectId],queryFn:()=>api<{evaluations:Evaluation[]}>('closures?'+new URLSearchParams({project_id:projectId})),refetchInterval:5000})}
const refreshSections = [
  ['binding', 'Rattachement natif'],
  ['stages', 'Étapes du RUN'],
  ['measurements', 'Durée et coût'],
  ['tasks', 'Tâches du change'],
  ['reconcile', 'Réconciliation Git'],
  ['lifecycle', 'Archivage'],
] as const

type RefreshResult = {
  status: 'success' | 'warning' | 'error'
  summary: string
  detail: string
  observed_at?: string
  evaluation?: Evaluation
  identity?: {change:string;session_id:string}
  evidence?: {reference:string;sha256:string}
}

const refreshStatuses = {
  success: {icon: '✓', label: 'Réussi'},
  warning: {icon: '⚠', label: 'Avertissement'},
  error: {icon: '✕', label: 'Échec'},
} as const

export function SessionActions({projectId,runId,evaluation}:{projectId:string;runId:string;evaluation?:Evaluation}){
  const client=useQueryClient()
  const overview=useRef<HTMLDialogElement>(null)
  const detailDialog=useRef<HTMLDialogElement>(null)
  const [results,setResults]=useState<Partial<Record<(typeof refreshSections)[number][0],RefreshResult>>>({})
  const [detail,setDetail]=useState<{title:string;result:RefreshResult}>()
  const [incident,setIncident]=useState<{id:string;summary:string;saved?:boolean}>()
  const [incidentPending,setIncidentPending]=useState(false)
  const [incidentError,setIncidentError]=useState('')
  const [view,setView]=useState<Evaluation>()
  const [pending,setPending]=useState(false)
  const [error,setError]=useState('')
  const [reason,setReason]=useState('')
  const [authorized,setAuthorized]=useState(false)
  const request=useRef(newRequestId())

  useEffect(()=>{
    if((detail||incident)&&!detailDialog.current?.open)detailDialog.current?.showModal()
  },[detail,incident])

  async function refresh(){
    await Promise.all([
      client.invalidateQueries({queryKey:['closures',projectId]}),
      client.invalidateQueries({queryKey:['session-archives']}),
      client.invalidateQueries({queryKey:['run',projectId,runId]}),
      client.invalidateQueries({queryKey:['stage-metrics',projectId,runId]}),
      client.invalidateQueries({queryKey:['finalization',projectId,runId]}),
    ])
  }

  function showOverview(){
    if(!overview.current?.open)overview.current?.showModal()
  }

  async function recheck(){
    setPending(true)
    setResults({})
    setView(undefined)
    setAuthorized(false)
    setError('')
    showOverview()
    try{
      for(const [section] of refreshSections){
        let response:RefreshResult
        try{
          response=await api<RefreshResult>('command',{name:'run.refresh_session',data:{project_id:projectId,run_id:runId,section}})
        }catch(failure){
          response={status:'error',summary:'Contrôle indisponible',detail:failure instanceof Error?reasonText(failure.message):'CAB n’a pas répondu à ce contrôle.'}
        }
        setResults(previous=>({...previous,[section]:response}))
        if(response.evaluation)setView(response.evaluation)
      }
      await refresh()
    }finally{
      setPending(false)
    }
  }

  async function closeHistorical(){
    if(!view?.archive_path||!view.evidence_digest)return
    setPending(true)
    setError('')
    try{
      await api('command',{name:'run.close_historical',data:{project_id:projectId,run_id:runId,archive_path:view.archive_path,evidence_digest:view.evidence_digest,receipt_id:'WEB-HISTORY-'+request.current,developer_authorized:authorized,authorization:'Confirmation explicite de l’administrateur dans l’interface CAB pour ce RUN et ses preuves.',reason}})
      const next=await api<Evaluation>('command',{name:'run.reevaluate',data:{project_id:projectId,run_id:runId}})
      setView(next)
      await refresh()
    }catch(failure){
      setError(failure instanceof Error?reasonText(failure.message):'Clôture refusée.')
    }finally{
      setPending(false)
    }
  }

  async function archive(retainWorktree=false){
    if(!retainWorktree&&!evaluation?.evaluation_digest)return
    setPending(true)
    setError('')
    let proof=evaluation
    try{
      const data={project_id:projectId,run_id:runId,...(retainWorktree?{retain_worktree:true}:{})}
      if(retainWorktree)proof=await api<Evaluation>('command',{name:'run.reevaluate',data})
      if(!proof?.archive_allowed||!proof.evaluation_digest){
        throw new Error(proof?.reasons.map(reasonText).join(' ')||'Preuves d’archivage indisponibles.')
      }
      await api('command',{name:'session.archive',data:{...data,evaluation_digest:proof.evaluation_digest,
        request_id:(retainWorktree?'WEB-ARCHIVE-RETAIN-':'WEB-ARCHIVE-')+request.current}})
      await refresh()
    }catch(failure){
      setError(failure instanceof Error?reasonText(failure.message):'Archivage refusé.')
      setView(proof)
      showOverview()
    }finally{
      setPending(false)
    }
  }

  const outcomes=Object.values(results)
  const identity=outcomes.find(item=>item.identity)?.identity
  const failures=outcomes.filter(item=>item.status==='error')
  const evidence=outcomes.flatMap(item=>item.evidence?[item.evidence]:[])

  function prepareIncident(){
    setIncidentError('')
    setIncident({id:'CCAB-REFRESH-'+newRequestId(),summary:[
      'RUN '+runId,
      ...(identity?.change?['Change '+identity.change]:[]),
      ...(identity?.session_id?['Session de codage '+identity.session_id]:[]),
      ...failures.map(item=>item.detail),
    ].join('\n').slice(0,4000)})
  }

  async function reportIncident(){
    if(!incident||incident.saved||!incident.summary.trim()||!evidence.length)return
    setIncidentPending(true)
    setIncidentError('')
    try{
      await api('command',{name:'incident.report',data:{
        project_id:projectId,incident_id:incident.id,category:'session-refresh',
        summary:incident.summary.trim(),evidence,
      }})
      setIncident({...incident,saved:true})
    }catch(failure){
      setIncidentError(failure instanceof Error?reasonText(failure.message):'Déclaration refusée.')
    }finally{
      setIncidentPending(false)
    }
  }

  const tone=evaluation?.action==='historical'?'historical':evaluation&&(['close','normalize','closed'].includes(evaluation.action))?'ready':'blocked'
  const hint=evaluation?.reasons.map(reasonText).join(' ')||'Réactualiser les preuves de cette session.'
  return <div className="session-actions">
    <button type="button" className={'lifecycle-icon '+tone} disabled={pending} aria-label={'Réactualiser '+runId} title={hint} onClick={()=>void recheck()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M20 7V3l-3 3a8 8 0 1 0 3 9M8 12l3 3 5-6"/></svg></button>
    {evaluation?.archive_allowed&&<button type="button" className="lifecycle-icon ready" disabled={pending} aria-label={'Archiver la session '+runId} title="Archiver cette session clôturée" onClick={()=>void archive()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M4 8h16v12H4zM3 4h18v4H3zM9 12h6"/></svg></button>}
    {evaluation?.state==='CLOSED'&&evaluation.reasons.includes('session-worktree-retirement-pending')&&
      <button type="button" className="lifecycle-icon" disabled={pending}
        aria-label={'Archiver la session en conservant le worktree '+runId}
        title="Archiver et conserver le worktree" onClick={()=>void archive(true)}>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M4 8h16v12H4zM3 4h18v4H3zM9 12h6"/></svg>
      </button>}
    <SessionTrash projectId={projectId} runId={runId}/>
    <dialog ref={overview} className="lifecycle-dialog session-refresh-overview" aria-label="Réactualisation de la session">
      <h2>Réactualisation de la session</h2>
      <p><strong>{runId}</strong>{view&&<> · {runStateLabel(view.state,view.suspension)}</>}</p>
      {identity&&<dl className="session-refresh-identity">
        <dt>Change</dt><dd>{identity.change||'Non renseigné'}</dd>
        <dt>Session de codage</dt><dd>{identity.session_id||'Non renseignée'}</dd>
      </dl>}
      <ol className="session-refresh-checks" aria-live="polite">
        {refreshSections.map(([section,title])=>{
          const response=results[section]
          const status=response&&refreshStatuses[response.status]
          return <li key={section}><span className={'session-refresh-status '+(response?.status??'pending')} aria-label={status?.label??'En attente'}>{status?.icon??'…'}</span>
            <span>{title}</span>
            {response?<button type="button" className="text-button" onClick={()=>setDetail({title,result:response})}>{response.summary}</button>:<span>En attente</span>}
          </li>
        })}
      </ol>
      {view?.action==='historical'&&<>
        <label>Justification<textarea value={reason} onChange={event=>setReason(event.target.value)} minLength={10} maxLength={4000}/></label>
        <label className="historical-consent"><input type="checkbox" checked={authorized} onChange={event=>setAuthorized(event.target.checked)}/>J’autorise cette régularisation historique sur les preuves présentées.</label>
        <button type="button" disabled={pending||!authorized||reason.trim().length<10} onClick={()=>void closeHistorical()}>Confirmer la clôture historique</button>
      </>}
      {error&&<p role="alert">{error}</p>}
      <div className="session-refresh-footer">
        {failures.length>0&&<button type="button" disabled={pending} onClick={prepareIncident}>Déclarer un incident CCAB</button>}
        <button type="button" onClick={()=>overview.current?.close()}>OK</button>
      </div>
    </dialog>
    <dialog ref={detailDialog} className="lifecycle-dialog session-refresh-detail" aria-label={incident?'Déclaration CCAB':detail?.title??'Détail du contrôle'} onClose={()=>{setDetail(undefined);setIncident(undefined)}}>
      {detail&&<>
        <h2>{detail.title}</h2>
        <p>{detail.result.detail}</p>
        {detail.result.evaluation?.reasons.map(code=><p key={code}>{reasonText(code)}</p>)}
        {detail.result.evaluation?.archive_index&&<p>Index Git n° {detail.result.evaluation.archive_index.id} · <code>{detail.result.evaluation.archive_index.state}</code></p>}
        {detail.result.observed_at&&<p><time dateTime={detail.result.observed_at}>{new Date(detail.result.observed_at).toLocaleString('fr-FR')}</time></p>}
      </>}
      {incident&&<>
        <h2>Déclaration CCAB</h2>
        {incident.saved?<p role="status">Incident {incident.id} enregistré.</p>:<>
          <label>Résumé<textarea value={incident.summary} maxLength={4000} disabled={incidentPending}
            onChange={event=>setIncident({...incident,summary:event.target.value})}/></label>
          {!evidence.length&&<p role="status">Aucune preuve CAB disponible pour enregistrer la déclaration.</p>}
          {incidentError&&<p role="alert">{incidentError}</p>}
          <button type="button" disabled={incidentPending||!evidence.length||!incident.summary.trim()} onClick={()=>void reportIncident()}>Enregistrer la déclaration</button>
        </>}
      </>}
      <div className="session-refresh-footer"><button type="button" onClick={()=>detailDialog.current?.close()}>OK</button></div>
    </dialog>
  </div>
}
type DeletePreview={allowed:boolean;allowed_without_closure:boolean;reasons:string[];deletion_digest:string;private_git?:{state:string;branch?:string};shared:{kind:string;label:string;preserved:boolean;runs:{project:string;run_id:string}[]}[]}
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
      <p>Les fichiers du dépôt principal et les ressources partagées seront conservés.</p>
      {preview?.private_git?.state==='eligible'&&<p>La branche privée <code>{preview.private_git.branch}</code> et sa copie de travail seront retirées après vérification.</p>}
      {preview?.private_git?.state==='preserved'&&<p>La copie Git privée est protégée et sera conservée.</p>}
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
  return <td data-label="Étapes validées"><span>{sessionStageCount(progress)}</span><small>{progress?.last_stage||'—'}</small></td>
}

export function sessionProfileLabel(mode?:string){
  return mode==='service'?'Service':mode==='piloted'?'Pilotée':mode==='direct'?'Directe':'—'
}
export function sessionTasksLabel(mode:string|undefined,done:number|null|undefined,total:number|null|undefined){
  return mode==='service'?'Sans objet':total==null||done==null?'—':`${done}/${total}`
}
const sessionColumns=[
  ['RUN','Session'],['Lot'],['Change'],['Profil'],['État'],['Étapes','validées'],
  ['Tâches','validées'],['Horodatage'],['Durée'],['Coût'],['Actions'],
]

export function sessionTableColumnCount(showProject:boolean){
  return sessionColumns.length+1+Number(showProject)
}

export function SessionTableHeader({showProject}:{showProject:boolean}){
  return <thead><tr>{showProject&&<th scope="col"><span>Projets</span></th>}
    <SessionPinHeader/>{sessionColumns.map(([first,second])=>
      <th key={first} scope="col"><span>{first}{second&&<><br/>{second}</>}</span></th>)}
  </tr></thead>
}

export function SessionLotCell({code}:{code?:string|null}){
  return <td data-label="Lot">{code}</td>
}

export function SessionTimestampCell({value}:{value:string}){
  const date=new Date(value)
  return <td data-label="Horodatage">{Number.isNaN(date.getTime())?'—':
    <time dateTime={value}>
      {date.toLocaleDateString('fr-FR',{year:'numeric',month:'2-digit',day:'2-digit'})}
      <br/>
      {date.toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit',second:'2-digit'})}
    </time>}
  </td>
}
export function SessionCycleCells({totals}:{totals?:SessionCycleTotals}){
  return <><td data-label="Durée">{cycleDuration(totals?.duration_seconds,totals?.duration_complete)}</td>
    <td data-label="Coût">{formatCostValue(totals?.total_cost)||'—'}</td></>
}
export type ArchivedSession={replacement?:RunReplacement|null;project_id:string;run_id:string;session_id:string;change:string;lot_code?:string|null;state:string;suspension?:string;mode?:string;stage:number|null;cycle_steps?:number;cycle_profile?:string;tasks_done?:number|null;tasks_total?:number|null;cycle_totals?:SessionCycleTotals;stage_progress?:SessionStageProgress;archived_at:string}
type ArchivePage={sessions:ArchivedSession[];page:number;total_pages:number;total:number;has_next:boolean}
export function SessionArchives({projectId,routeId,projects=[]}:{projectId?:string;routeId?:string;projects?:Project[]}){
  const pageSize=useTablePageSize('archives')
  const navigation=useTableSearch()
  const {page,setPage}=navigation
  const search=navigation.query.trim()
  const [liveError,setLiveError]=useState('');const client=useQueryClient()
  const [liveMetrics,setLiveMetrics]=useState(new Map<string,{
    totals?:SessionCycleTotals;progress?:SessionStageProgress;lotCode:string|null
  }>())
  const query=useQuery({queryKey:['session-archives',projectId||null,page,pageSize,search],networkMode:'always',queryFn:()=>{const params=new URLSearchParams({page:String(page),page_size:String(pageSize)});if(projectId)params.set('project_id',projectId);if(search)params.set('search',search);return api<ArchivePage>('session-archives?'+params)},refetchInterval:5000})
  useEffect(()=>setPage(1),[projectId])
  useEffect(()=>{if(query.data&&query.data.page!==page)setPage(query.data.page)},[query.data?.page,page])
  useEffect(()=>{
    const controller=new AbortController();setLiveMetrics(new Map())
    const stream=new ShapeStream({url:new URL(projectId?'/api/v1/sync/sessions':'/api/v1/sync/project-archives',location.origin).href,params:projectId?{project_id:projectId}:undefined,signal:controller.signal,onError:()=>{setLiveError('Suivi temporairement indisponible · reconnexion en cours');return {}}})
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(({rows})=>{
      const metrics=new Map<string,{totals?:SessionCycleTotals;progress?:SessionStageProgress;lotCode:string|null}>()
      for(const row of rows){
        metrics.set(JSON.stringify([row.project_id,row.run_id]),{
          totals:readSessionCycleTotals(row.cycle_totals),
          progress:readSessionStageProgress(row.stage_progress),
          lotCode:typeof row.lot_code==='string'?row.lot_code:null,
        })
      }
      setLiveMetrics(metrics);setLiveError('')
      void client.invalidateQueries({queryKey:['session-archives',projectId||null]}).catch(()=>setLiveError('Actualisation des archives temporairement indisponible.'))
    })
    return ()=>{unsubscribe();controller.abort()}
  },[projectId,client])
  const current=query.data?.page||page,pages=query.data?.total_pages||1
  return <section><p className="eyebrow">SESSIONS CONSERVÉES</p>{query.error&&<p role="alert">{query.error.message}</p>}{liveError&&<p role="status">{liveError}</p>}<div className="table-wrap"><table className="monitor-table"><SessionTableHeader showProject={!projectId}/><tbody>{query.data?.sessions.map(row=>{
    const project=projects.find(project=>project.id===row.project_id)
    const key=JSON.stringify([row.project_id,row.run_id])
    const metrics=liveMetrics.get(key)
    return <ArchivedSessionRow key={key} row={row}
      project={project} routeId={routeId} showProject={!projectId}
      totals={metrics?.totals} progress={metrics?.progress} lotCode={metrics?metrics.lotCode:row.lot_code}/>
  })}
    <TableFiller count={query.data?.sessions.length??0} columns={sessionTableColumnCount(!projectId)}
      empty={query.data?(search?'Aucun résultat.':'Aucune session archivée.'):undefined}/>
    </tbody></table></div>
    <TableNavigation {...navigation} label="Pagination des archives" searchLabel="Rechercher dans les archives"
      current={current} pages={pages} total={query.data?.total} busy={query.isFetching||!query.data}/>
  </section>
}

export function ArchivedSessionRow({row,project,routeId,showProject,totals,progress,lotCode=row.lot_code}:{
  row:ArchivedSession;project?:Project;routeId?:string;showProject:boolean;totals?:SessionCycleTotals;progress?:SessionStageProgress;lotCode?:string|null
}){
    const id=row.project_id,route=routeId||project?.identifier||id
    return <tr key={`${id}:${row.run_id}`}>
      {showProject&&<td data-label="Projets"><Link className="text-button" to="/projects/$projectId" params={{projectId:route}}>{project?.identifier||id}</Link></td>}
      <SessionPinCell projectId={id} runId={row.run_id}/>
      <td data-label="RUN Session"><Link className="text-button" to="/projects/$projectId/runs/$runId" params={{projectId:route,runId:row.run_id}}>{row.run_id}</Link><small>{row.session_id}</small></td>
      <SessionLotCell code={lotCode}/>
      <td data-label="Change">{row.change}</td>
      <td data-label="Profil">{sessionProfileLabel(row.mode)}</td>
      <td data-label="État"><span className="badge">{runStateLabel(row.state,row.suspension,row.replacement)}</span>{runProtection(row.suspension||'')&&<small className="protection-label">{runProtection(row.suspension||'')}</small>}{row.replacement&&<small><Link to="/projects/$projectId/runs/$runId" params={{projectId:route,runId:row.replacement.run_id}}>Replacement</Link></small>}</td>
      <SessionStageCell progress={progress??readSessionStageProgress(row.stage_progress)}/>
      <td data-label="Tâches validées">{sessionTasksLabel(row.mode,row.tasks_done,row.tasks_total)}</td>
      <SessionTimestampCell value={row.archived_at}/>
      <SessionCycleCells totals={totals??row.cycle_totals}/>
      <td data-label="Actions"><SessionActions projectId={id} runId={row.run_id}/></td>
    </tr>
}
