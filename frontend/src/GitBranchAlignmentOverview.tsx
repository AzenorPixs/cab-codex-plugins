import {useEffect,useRef,useState} from 'react'
import {api} from './api'
import {actionMessage} from './ForgeActionOverview'

type Outcome = 'COMPLETED'|'WARNING'|'FAILED'
type Step = {label:string;state:Outcome;branch?:string;worktree?:string;reason?:string;branch_count?:number}
type Receipt = {state:'PENDING'|'RUNNING'|Outcome;steps:Step[];branch_count?:number}
const symbols:Record<Outcome,string>={COMPLETED:'✅',WARNING:'⚠️',FAILED:'❌'}
const labels:Record<Outcome,string>={COMPLETED:'Réussi',WARNING:'Avertissement',FAILED:'Échec'}
const reasons:Record<string,string>={
  'git-alignment-session-not-eligible':'CAB ne retrouve pas de session terminée pour cette branche.',
  'git-alignment-archive-unverified':'L’archive du change n’a pas pu être vérifiée.',
  'git-alignment-session-pending':'Une opération de la session reste en attente ou indéterminée.',
  'git-alignment-branches-remain':'Des branches locales restent à examiner.',
  'git-alignment-qualification-unproven':'CAB ne dispose pas d’une qualification attestée de cette révision.',
  'git-alignment-primary-unavailable':'La branche principale configurée est indisponible.',
  'git-alignment-project-in-use':'Une session CAB est encore active sur ce projet.',
  'git-alignment-worktree-in-use':'Un autre RUN utilise ce worktree.',
  'git-alignment-primary-local-content':'La branche principale contient des modifications locales.',
  'git-alignment-worktree-local-content':'Le worktree contient des fichiers ou des modifications à préserver.',
  'git-alignment-worktree-index-protected':'L’index du worktree contient une révision locale à préserver.',
  'git-alignment-fast-forward-unavailable':'La branche principale a divergé. L’intégration demande une résolution.',
  'git-alignment-branch-not-integrated':'Les commits de la branche restent à intégrer.',
  'git-worktree-remove-refused':'Git a refusé le retrait du worktree.',
}

export function GitBranchAlignmentOverview({projectId,close}:{projectId:string;close:(count:number|undefined)=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const [receipt,setReceipt]=useState<Receipt>()
  const [error,setError]=useState('')
  const [requestId]=useState(()=>sessionStorage.getItem(`git-alignment:${projectId}`)||crypto.randomUUID())
  const issued=useRef(false)

  useEffect(()=>{dialog.current?.showModal()},[])
  useEffect(()=>{
    let active=true
    let timer:number|undefined
    const base=`projects/${encodeURIComponent(projectId)}/git/alignment/${encodeURIComponent(requestId)}`
    const storageKey=`git-alignment:${projectId}`
    const observe=(result:Receipt)=>{
      if(!active)return
      setReceipt(result)
      if(result.state==='PENDING'||result.state==='RUNNING'){
        timer=window.setTimeout(read,1000)
      }else{
        sessionStorage.removeItem(storageKey)
        setError('')
      }
    }
    const read=()=>{
      if(!active)return
      void api<Receipt>(base).then(observe).catch(reason=>{
        if(!active)return
        setError(actionMessage(reason,'Le suivi de l’alignement est temporairement indisponible.'))
        timer=window.setTimeout(read,3000)
      })
    }
    if(!issued.current&&!sessionStorage.getItem(storageKey)){
      issued.current=true
      sessionStorage.setItem(storageKey,requestId)
      void api<Receipt>(base,{}).then(result=>{
        if(!active)return
        if(timer!==undefined)window.clearTimeout(timer)
        observe(result)
      }).catch(reason=>{
        if(active)setError(actionMessage(reason,'Impossible de confirmer le lancement. Le reçu reste à vérifier.'))
      })
    }
    read()
    return ()=>{
      active=false
      if(timer!==undefined)window.clearTimeout(timer)
    }
  },[projectId,requestId])

  const busy=!receipt||receipt.state==='RUNNING'||receipt.state==='PENDING'
  return <dialog ref={dialog} className="lifecycle-dialog agent-config-dialog" aria-label="Alignement des branches" onClose={()=>close(typeof receipt?.branch_count==='number'?receipt.branch_count:undefined)}>
    <h2>Alignement des branches</h2>
    {busy&&<p role="status">Alignement en cours…</p>}
    {error&&<p role="alert">{error}</p>}
    {!!receipt?.steps.length&&<ol aria-label="Étapes de l’alignement">
      {receipt.steps.map((step,index)=><li key={index}>
        <strong><span aria-hidden="true">{symbols[step.state]} </span>{step.label}{step.branch&&` · ${step.branch}`}</strong>
        <span> · {labels[step.state]}</span>
        {step.branch_count!==undefined&&<span> · {step.branch_count} {step.branch_count===1?'branche locale':'branches locales'}</span>}
        {step.reason&&<p>{reasons[step.reason]??step.reason}</p>}
        {step.worktree&&<p><code>{step.worktree}</code></p>}
      </li>)}
    </ol>}
    <div className="form-actions"><button type="button" onClick={()=>dialog.current?.close()}>Fermer</button></div>
  </dialog>
}
