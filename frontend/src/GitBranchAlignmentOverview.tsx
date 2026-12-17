import {useEffect,useRef,useState} from 'react'
import {api} from './api'
import {actionMessage} from './ForgeActionOverview'

type Outcome = 'COMPLETED'|'WARNING'|'FAILED'
type Step = {label:string;state:Outcome;branch?:string;worktree?:string;reason?:string;branch_count?:number}
type FileDecision = {path:string;status:string;reason:string}
type Entry = {
  relation:string;branch?:string;worktree?:string;commit?:string;reason?:string;action?:'RETIRE_MERGED_REF';
  files?:FileDecision[];file_count?:number;attested_count?:number;decision_digest?:string;decision?:'DEFERRED'|'STALE'
}
type Inventory = {branch_count:number;worktree_count:number;inventory:Entry[]}
type Receipt = Partial<Inventory> & {state:'PENDING'|'RUNNING'|Outcome;steps:Step[];revision?:number;converged?:boolean}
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
  'git-alignment-worktree-local-content':'Intégrer les fichiers locaux ou les mettre à l’abri dans un emplacement approuvé, puis reprendre.',
  'git-alignment-worktree-index-protected':'L’index du worktree contient une révision locale à préserver.',
  'git-alignment-fast-forward-unavailable':'La branche a divergé. Préparer et qualifier son intégration avant de reprendre.',
  'git-alignment-branch-not-integrated':'Les commits de la branche restent à intégrer.',
  'git-worktree-remove-refused':'Git a refusé le retrait du worktree. Vérifiez son état avant toute reprise.',
  'git-alignment-session-active':'Ce worktree reste nécessaire à une session active ou en pause.',
  'git-alignment-change-open':'Ce worktree reste nécessaire à un change ouvert.',
  'git-alignment-worktree-authority-unproven':'Rapprocher le worktree et son propriétaire CAB avant de poursuivre.',
  'git-alignment-worktree-identity-changed':'Vérifier la nouvelle identité et le chemin du worktree.',
  'git-alignment-worktree-registration-protected':'Réconcilier le chemin et son rattachement Git avec son propriétaire.',
  'git-alignment-external-worktree':'Demander au propriétaire de libérer ce worktree ou de le rattacher à CAB.',
  'git-alignment-external-branch':'Branche locale extérieure aux sessions CAB.',
  'git-alignment-recheck-required':'Relire le dépôt pour reprendre ce candidat.',
}


const relations:Record<string,string>={
  INTEGRATED:'Commits intégrés',
  FAST_FORWARD:'Avance rapide possible',
  DIVERGENT:'Branche divergente',
  WORKTREE:'Worktree hors branche de session',
  REGISTRY_ONLY:'Rattachement CAB à vérifier',
  OUTSIDE_SCOPE:'Branche extérieure',
}

export function GitBranchAlignmentOverview({projectId,close}:{projectId:string;close:(count:number|undefined)=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const [receipt,setReceipt]=useState<Receipt>()
  const [preview,setPreview]=useState<Inventory>()
  const [decision,setDecision]=useState<Entry>()
  const [selected,setSelected]=useState<Record<string,string>>({})
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const storageKey='git-alignment:'+projectId
  const [requestId]=useState(()=>sessionStorage.getItem(storageKey)||crypto.randomUUID())
  const projectPath='projects/'+encodeURIComponent(projectId)+'/git/'
  const receiptPath=projectPath+'alignment/'+encodeURIComponent(requestId)

  useEffect(()=>{dialog.current?.showModal()},[])
  useEffect(()=>{
    let active=true
    if(sessionStorage.getItem(storageKey)){
      void api<Receipt>(receiptPath).then(value=>{if(active)setReceipt(value)})
        .catch(reason=>{if(active)setError(actionMessage(reason,'Impossible de lire le reçu.'))})
    }else{
      void api<Inventory>(projectPath+'alignment-preview').then(value=>{if(active)setPreview(value)})
        .catch(reason=>{if(active)setError(actionMessage(reason,'Impossible de lire l’inventaire.'))})
    }
    return ()=>{active=false}
  },[projectPath,receiptPath,storageKey])

  useEffect(()=>{
    if(receipt?.state!=='RUNNING'&&receipt?.state!=='PENDING')return
    let active=true
    let timer:number
    const refresh=()=>{
      void api<Receipt>(receiptPath).then(value=>{
        if(!active)return
        setReceipt(value)
        setError('')
      }).catch(reason=>{
        if(!active)return
        setError(actionMessage(reason,'Le suivi du reçu est temporairement indisponible.'))
        timer=window.setTimeout(refresh,3000)
      })
    }
    timer=window.setTimeout(refresh,1000)
    return ()=>{active=false;window.clearTimeout(timer)}
  },[receipt,receiptPath])

  async function align(entry?:Entry,defer?:Record<string,string>){
    setBusy(true)
    setError('')
    sessionStorage.setItem(storageKey,requestId)
    const params=new URLSearchParams()
    if(receipt?.state==='WARNING')params.set('resume',String(receipt.revision??1))
    if(entry?.branch&&entry.commit){
      params.set('retire_branch',entry.branch)
      params.set('expected_commit',entry.commit)
    }
    try{
      const value=await api<Receipt>(receiptPath+'?'+params,defer?{defer}:{})
      setReceipt(value)
      setDecision(undefined)
      setSelected({})
      if(value.state==='COMPLETED')sessionStorage.removeItem(storageKey)
    }catch(reason){
      setError(actionMessage(reason,'Le lancement ou la décision n’a pas pu être confirmé.'))
      try{setReceipt(await api<Receipt>(receiptPath))}
      catch{setReceipt({state:'PENDING',steps:[]})}
    }finally{
      setBusy(false)
    }
  }

  const entries=receipt?.inventory??preview?.inventory??[]
  const waiting=busy||receipt?.state==='RUNNING'||receipt?.state==='PENDING'
  const inventory=receipt?.inventory?receipt:preview
  const group=entries.filter(item=>item.branch&&item.decision_digest&&item.decision!=='DEFERRED')
  function toggle(entry:Entry){
    const {branch,decision_digest}=entry
    if(!branch||!decision_digest)return
    setSelected(previous=>{
      const next={...previous}
      if(next[branch])delete next[branch]
      else next[branch]=decision_digest
      return next
    })
  }
  return <dialog ref={dialog} className="lifecycle-dialog agent-config-dialog" aria-label="Alignement des branches" onClose={()=>close(inventory?.branch_count)}>
    <h2>Alignement des branches</h2>
    {waiting&&<p role="status">Suivi de l’alignement…</p>}
    {error&&<p role="alert">{error}</p>}
    {!waiting&&receipt?.state==='WARNING'&&<p role="status">Alignement terminé. Des décisions restent à prendre.</p>}
    {receipt?.state==='FAILED'&&<p role="alert">Alignement interrompu. Consultez le reçu avant de reprendre.</p>}
    {inventory&&<p>{inventory.branch_count} branches locales · {inventory.worktree_count} worktrees secondaires</p>}
    {receipt?.converged&&<p role="status">Convergence vérifiée. Les worktrees restants sont protégés.</p>}
    {!!group.length&&receipt?.state==='WARNING'&&<div className="form-actions">
      <button type="button" disabled={waiting} onClick={()=>setSelected(Object.fromEntries(
        group.slice(0,128).flatMap(item=>item.branch&&item.decision_digest?[[item.branch,item.decision_digest]]:[])
      ))}>Sélectionner les worktrees à préserver</button>
      <button type="button" disabled={waiting||!Object.keys(selected).length||Object.keys(selected).length>128}
        onClick={()=>void align(undefined,selected)}>Confirmer la préservation des {Object.keys(selected).length} worktrees</button>
    </div>}
    {!!entries.length&&<ul aria-label="Branches et worktrees">
      {entries.map((entry,index)=><li key={index}>
        <strong>{entry.branch??entry.worktree}</strong> · {relations[entry.relation]??entry.relation}
        {entry.branch&&entry.worktree&&<p><code>{entry.worktree}</code></p>}
        {entry.reason&&<p>{reasons[entry.reason]??entry.reason}</p>}
        {entry.decision==='DEFERRED'&&<p>Préservation consignée pour cette révision.</p>}
        {entry.decision==='STALE'&&<p>Le contenu a changé. Vérifiez la décision pour cette copie.</p>}
        {entry.branch&&entry.decision_digest&&entry.decision!=='DEFERRED'&&receipt?.state==='WARNING'&&
          <label><input type="checkbox" checked={Boolean(selected[entry.branch])} disabled={waiting}
            onChange={()=>toggle(entry)}/> Préserver ce worktree</label>}
        {!!entry.files?.length&&<details>
          <summary>{entry.file_count} écarts à traiter · {entry.attested_count??0} attestés</summary>
          <ul>{entry.files.map(file=><li key={file.path}><code>{file.path}</code> · {file.reason.replaceAll('-',' ')}</li>)}</ul>
          {(entry.file_count??0)>entry.files.length&&<p>Affichage limité aux {entry.files.length} premiers chemins.</p>}
        </details>}
        {entry.action==='RETIRE_MERGED_REF'&&receipt?.state==='WARNING'&&
          <button type="button" disabled={waiting} onClick={()=>setDecision(entry)}>Examiner le retrait de la branche</button>}
      </li>)}
    </ul>}
    {decision&&<section aria-label="Décision de retrait">
      <p>Retirer la branche locale <strong>{decision.branch}</strong> à la révision <code>{decision.commit}</code> ? Ses commits sont intégrés et aucun worktree ne lui est rattaché.</p>
      <button type="button" disabled={waiting} onClick={()=>void align(decision)}>Confirmer le retrait</button>
      <button type="button" onClick={()=>setDecision(undefined)}>Annuler</button>
    </section>}
    {!!receipt?.steps.length&&<details><summary>Étapes de l’alignement</summary>
      <ol>{receipt.steps.map((step,index)=><li key={index}>
        <strong><span aria-hidden="true">{symbols[step.state]} </span>{step.label}{step.branch&&' · '+step.branch}</strong>
        <span> · {labels[step.state]}</span>
        {step.reason&&<p>{reasons[step.reason]??step.reason}</p>}
        {step.worktree&&<p><code>{step.worktree}</code></p>}
      </li>)}</ol>
    </details>}
    <div className="form-actions">
      {!receipt&&preview&&<button type="button" disabled={waiting} onClick={()=>void align()}>Aligner</button>}
      {receipt?.state==='WARNING'&&<button type="button" disabled={waiting} onClick={()=>void align()}>Reprendre après résolution</button>}
      <button type="button" onClick={()=>dialog.current?.close()}>Fermer</button>
    </div>
  </dialog>
}
