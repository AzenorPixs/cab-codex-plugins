import {useEffect,useRef,useState} from 'react'
import {api} from './api'
import {actionMessage} from './ForgeActionOverview'
import {GitBranchAlignmentOverview} from './GitBranchAlignmentOverview'

type Branches = {content:string;branch_count:number;can_align:boolean}

export function GitBranchesOverview({projectId,branch,count}:{projectId:string;branch:string;count?:number}){
  const [open,setOpen]=useState(false)
  const [details,setDetails]=useState<Branches>()
  const [observedCount,setObservedCount]=useState<number>()
  const [alignment,setAlignment]=useState(false)
  const [error,setError]=useState('')
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>setObservedCount(count),[count,projectId])
  useEffect(()=>{
    if(!open){dialog.current?.close();return}
    dialog.current?.showModal()
    let active=true
    setDetails(undefined)
    setError('')
    api<Branches>(`projects/${encodeURIComponent(projectId)}/git/branches`).then(result=>{
      if(!active)return
      setDetails(result)
      setObservedCount(result.branch_count)
    }).catch(reason=>{
      if(active)setError(actionMessage(reason,'Les informations des branches sont temporairement indisponibles.'))
    })
    return ()=>{active=false}
  },[open,projectId])
  function finishAlignment(value:number|undefined){
    setAlignment(false)
    if(value===undefined)return
    setObservedCount(value)
    void api<Branches>(`projects/${encodeURIComponent(projectId)}/git/branches`).then(
      result=>setDetails(result),
      reason=>setError(actionMessage(reason,'Impossible de relire la liste des branches Git.')),
    )
  }
  const label=observedCount===undefined?branch:`${branch} (${observedCount})`
  return <>
    <button type="button" className="agent-config-link" onClick={()=>setOpen(true)} aria-label={`Afficher les branches Git : ${label}`}>{label}</button>
    <dialog ref={dialog} className="lifecycle-dialog agent-config-dialog" aria-label="Branches et dépôts Git" onCancel={()=>setOpen(false)} onClose={()=>setOpen(false)}>
      <h2>Branches et dépôts Git</h2>
      {!details&&!error&&<p role="status">Chargement…</p>}
      {error&&<p role="alert">{error}</p>}
      {details&&<pre className="agent-config-content git-commit-content">{details.content}</pre>}
      <div className="form-actions">
        {details?.can_align&&<button type="button" onClick={()=>setAlignment(true)}>Alignement des branches</button>}
        <button type="button" onClick={()=>setOpen(false)}>Fermer</button>
      </div>
    </dialog>
    {alignment&&<GitBranchAlignmentOverview projectId={projectId} close={finishAlignment}/>}
  </>
}
