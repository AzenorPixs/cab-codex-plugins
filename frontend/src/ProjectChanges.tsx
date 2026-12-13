import {useEffect,useState} from 'react'
import {useQuery} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {Shape,ShapeStream} from '@electric-sql/client'
import {api,ApiError} from './api'
import {PinCell,SessionPinHeader} from './SessionPins'
import {filterTableRows,TableFiller,TableNavigation,tablePage,tablePageLimit,useTableSearch} from './TableNavigation'

export type ChangeRow={
  source:string
  pin_identity?:string
  identifier:string
  title:string|null
  tasks_done:number|null
  tasks_total:number|null
  changed_at:string
  archived:boolean
  archived_at:string|null
}
type RecordRow={id:string;catalogue:unknown}
type ListedChange=ChangeRow&{id:string;pin_identity:string}
export type ChangeStatus='open'|'archived'|'pinned'
type ChangePins={keys:Set<string>;ready:boolean}
const pinKey=(id:string,source:string)=>JSON.stringify([id,source])

function rowsFrom(records:RecordRow[]):ListedChange[]{
  return records.flatMap(record=>{
    if(!Array.isArray(record.catalogue))return []
    return record.catalogue.flatMap((row:Partial<ChangeRow>|null)=>{
      if(!row||typeof row.source!=='string'||typeof row.identifier!=='string'
        ||typeof row.archived!=='boolean'||typeof row.changed_at!=='string'
        ||!Number.isFinite(Date.parse(row.changed_at)))return []
      return [{
        id:record.id,source:row.source,pin_identity:typeof row.pin_identity==='string'?row.pin_identity:row.source,identifier:row.identifier,archived:row.archived,changed_at:row.changed_at,
        title:typeof row.title==='string'?row.title:null,
        tasks_done:typeof row.tasks_done==='number'?row.tasks_done:null,
        tasks_total:typeof row.tasks_total==='number'?row.tasks_total:null,
        archived_at:typeof row.archived_at==='string'&&Number.isFinite(Date.parse(row.archived_at))?row.archived_at:null,
      }]
    })
  })
}

function ChangeTable({rows,status,projectId,routeId,reload,pins}:{
  rows:ListedChange[];status:ChangeStatus;projectId:string;routeId:string;reload:()=>Promise<unknown>;pins:ChangePins
}){
  const navigation=useTableSearch()
  const showArchive=status!=='open'
  const [pending,setPending]=useState<Set<string>>(new Set())
  const [message,setMessage]=useState('')
  const matching=filterTableRows(rows,navigation.query,row=>[row.identifier,row.title])
  const {rows:visible,current,pages}=tablePage(matching,navigation.page,tablePageLimit)
  async function refresh(row:ListedChange){
    setPending(previous=>new Set(previous).add(row.id))
    setMessage('')
    try{
      await api('projects/'+encodeURIComponent(projectId)+'/changes/'+encodeURIComponent(row.id)+'/refresh',{})
      setMessage('Change actualisé.')
    }catch(error){
      const unavailable=error instanceof ApiError&&error.code==='change-catalogue-unavailable'
      setMessage(unavailable||!(error instanceof Error)?'Lecture des fichiers OpenSpec temporairement indisponible.':error.message)
      return
    }finally{
      setPending(previous=>{const next=new Set(previous);next.delete(row.id);return next})
    }
    try{
      await reload()
    }catch{
      setMessage('Change actualisé. La liste est temporairement indisponible.')
    }
  }
  return <>
    <div className="table-wrap"><table className="monitor-table">
      <thead><tr>
        <SessionPinHeader/>
        <th scope="col"><span>Identifiant</span></th>
        <th scope="col"><span>Titre</span></th>
        <th scope="col"><span>Tâches</span></th>
        <th scope="col"><span>Dernière modification</span></th>
        {showArchive&&<th scope="col"><span>Archivage</span></th>}
        <th scope="col"><span>Actions</span></th>
      </tr></thead>
      <tbody>{visible.map(row=>{
        const pinned=pins.keys.has(pinKey(row.id,row.pin_identity))
        return <tr key={row.source}>
        <PinCell pinned={pinned} ready={pins.ready} identity={row.identifier}
          pinLabel="Épingler le change" unpinLabel="Désépingler le change"
          onToggle={()=>api('projects/'+encodeURIComponent(projectId)+'/changes/'+encodeURIComponent(row.id)+'/pin',
                            {source:row.source,pinned:!pinned})}/>
        <td data-label="Identifiant">
          <Link className="text-button" to="/projects/$projectId/changes/$changeId"
            params={{projectId:routeId,changeId:row.identifier}} search={row.archived?{source:row.source}:{}}>
            {row.identifier}
          </Link>
        </td>
        <td data-label="Titre">{row.title||'—'}</td>
        <td data-label="Tâches">{row.tasks_done===null||row.tasks_total===null?'—':row.tasks_done+'/'+row.tasks_total}</td>
        <td data-label="Dernière modification"><time dateTime={row.changed_at}>{new Date(row.changed_at).toLocaleString('fr-FR')}</time></td>
        {showArchive&&<td data-label="Archivage">{row.archived_at?<time dateTime={row.archived_at}>{new Date(row.archived_at).toLocaleDateString('fr-FR',{timeZone:'UTC'})}</time>:'—'}</td>}
        <td data-label="Actions"><button type="button"
          className={'lifecycle-icon catalog-refresh'+(pending.has(row.id)?' catalog-refreshing':'')}
          disabled={pending.has(row.id)} aria-busy={pending.has(row.id)}
          aria-label={'Actualiser '+row.identifier} title={pending.has(row.id)?'Actualisation en cours':'Actualiser '+row.identifier}
          onClick={()=>void refresh(row)}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
            <path d="M20 10a8 8 0 1 0-2 7M20 4v6h-6"/>
          </svg>
        </button></td>
      </tr>})}
      <TableFiller columns={showArchive?7:6} count={visible.length}
        empty={navigation.query.trim()?'Aucun résultat.':status==='pinned'?'Aucun change épinglé.':
          status==='archived'?'Aucun change archivé.':'Aucun change ouvert.'}/>
      </tbody>
    </table></div>
    <TableNavigation {...navigation} label="Pagination des changes" searchLabel="Rechercher dans les changes"
      current={current} pages={pages} total={matching.length}/>
    {message&&<p role="status">{message}</p>}
  </>
}

function useChangePins(projectId:string){
  const [result,setResult]=useState<ChangePins>({keys:new Set(),ready:false})
  const [error,setError]=useState(false)
  useEffect(()=>{
    const controller=new AbortController()
    setResult({keys:new Set(),ready:false})
    setError(false)
    const stream=new ShapeStream({
      url:new URL('/api/v1/sync/change-pins',location.origin).href,
      params:{project_id:projectId},
      signal:controller.signal,
      onError:()=>{
        if(controller.signal.aborted)return
        setError(true)
        setResult(previous=>({...previous,ready:false}))
        return {}
      },
    })
    const shape=new Shape(stream)
    const update=()=>{
      if(controller.signal.aborted||shape.isLoading())return
      const keys=new Set<string>()
      for(const row of shape.currentRows){
        if(typeof row.change_id==='string'&&typeof row.source==='string')keys.add(pinKey(row.change_id,row.source))
      }
      setResult({keys,ready:true})
      setError(false)
    }
    const unsubscribe=shape.subscribe(update)
    update()
    return ()=>{unsubscribe();controller.abort()}
  },[projectId])
  return {pins:result,pinError:error}
}

export function ProjectChanges({projectId,routeId,status}:{
  projectId:string;routeId:string;status:ChangeStatus
}){
  const {pins,pinError}=useChangePins(projectId)
  const [live,setLive]=useState<{rows:ListedChange[];receivedAt:number}|null>(null)
  const [warning,setWarning]=useState('')
  const query=useQuery({
    queryKey:['project-changes',projectId],
    networkMode:'always',
    queryFn:()=>api<{changes:RecordRow[]}>('projects/'+encodeURIComponent(projectId)+'/changes'),
  })
  useEffect(()=>{
    const controller=new AbortController()
    const stream=new ShapeStream({
      url:new URL('/api/v1/sync/project-changes',location.origin).href,
      params:{project_id:projectId},
      signal:controller.signal,
      onError:()=>{
        if(controller.signal.aborted)return
        setWarning('Suivi temporairement indisponible · reconnexion en cours')
        return {}
      },
    })
    const shape=new Shape(stream)
    const update=()=>{
      if(controller.signal.aborted||shape.isLoading())return
      setLive({
        rows:rowsFrom(shape.currentRows.map(row=>({id:String(row.id),catalogue:row.catalogue}))),
        receivedAt:Date.now(),
      })
      setWarning('')
    }
    const unsubscribe=shape.subscribe(update)
    update()
    return ()=>{unsubscribe();controller.abort()}
  },[projectId])
  const snapshot=query.data?rowsFrom(query.data.changes):null
  const source=warning&&query.dataUpdatedAt>(live?.receivedAt??0)?snapshot:(live?.rows??snapshot)
  const rows=source?.filter(row=>status==='pinned'
    ?pins.keys.has(pinKey(row.id,row.pin_identity))
    :row.archived===(status==='archived')).sort((left,right)=>
    Date.parse(right.changed_at)-Date.parse(left.changed_at)||left.source.localeCompare(right.source))
  return <>
    <nav className="table-tabs" aria-label="État des changes">
      <Link to="/projects/$projectId/changes" params={{projectId:routeId}} search={{status:'open'}} aria-current={status==='open'?'page':undefined}>Ouverts</Link>
      <Link to="/projects/$projectId/changes" params={{projectId:routeId}} search={{status:'archived'}} aria-current={status==='archived'?'page':undefined}>Archivés</Link>
      <Link to="/projects/$projectId/changes" params={{projectId:routeId}} search={{status:'pinned'}} aria-current={status==='pinned'?'page':undefined}>Épinglés</Link>
    </nav>
    {warning&&<p role="status">{warning}</p>}
    {pinError&&<p role="status">Synchronisation des épingles temporairement indisponible.</p>}
    {status==='pinned'&&!pins.ready
      ?(!pinError&&<p role="status">Chargement des épingles…</p>)
      :rows?<ChangeTable key={status} rows={rows} status={status} projectId={projectId} routeId={routeId} reload={query.refetch} pins={pins}/>:
      query.error?<p role="alert">{query.error.message}</p>:<p role="status">Chargement des changes…</p>}
  </>
}
