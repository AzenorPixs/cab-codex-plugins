import {useEffect,useRef,useState} from 'react'
import {api} from './api'
import {actionMessage} from './ForgeActionOverview'
import {newRequestId} from './requestId'

type Choice='KEEP'|'REMOVE'|'MERGE_REMOVE'|'REMOVE_PURGE'
type FileChange={path:string;status:string}
type Entry={branch?:string;worktree?:string;reason?:string;orphan_candidate?:boolean}
type Inventory={branch_count:number;worktree_count:number;inventory:Entry[]}
type OrphanProof={change:string;run_id:string;delivery:number}
type Plan={
  branch:string;checkout:string;tip:string;primary:string;digest:string;merge_tree:string|null;
  commits:number;branch_files:FileChange[];merge_files:FileChange[];local_files:FileChange[];
  patch?:string;truncated?:boolean;orphan?:OrphanProof
}
type Recovery={id:string;verified:boolean;worktree?:string}
type Receipt={
  branch:string;digest:string;choice:Choice;state:string;error?:string;backup?:Recovery;backup_purged?:boolean;
  plan:{checkout:string;tip:string}
}

const choices:Record<Choice,string>={
  KEEP:'Conserver',
  MERGE_REMOVE:'Fusionner et supprimer',
  REMOVE:'Supprimer sans fusion',
  REMOVE_PURGE:'Supprimer sans fusion, sauvegarde incluse',
}
const errors:Record<string,string>={
  'git-alignment-guided-other-receipt':'Un autre reçu est ouvert pour cette branche. Reprenez ce reçu.',
  'git-alignment-recovery-purge-divergent':'La sauvegarde a changé. Sa purge reste suspendue.',
  'git-alignment-orphan-successor-unverified':'La livraison du RUN successeur n’est pas vérifiée.',
  'git-alignment-orphan-delta-unverified':'L’archive livrée ne prouve pas la reprise complète du change.',
  'git-alignment-orphan-change-open':'Un change ouvert protège cette copie.',
  'git-alignment-guided-stale':'L’état a changé. Rechargez la comparaison avant de décider.',
  'git-alignment-guided-protected':'La branche ou son worktree est protégé. Vérifiez le change, la session ou le rattachement.',
  'git-alignment-guided-merge-conflict':'La fusion proposée contient des conflits.',
  'git-alignment-primary-local-content':'La copie principale est occupée ou contient des modifications locales.',
  'git-alignment-worktree-removal-unconfirmed':'Le retrait doit être réconcilié. La sauvegarde reste disponible.',
}
const fileLabels:Record<string,string>={A:'Ajout',D:'Suppression',M:'Modification',T:'Type modifié',
  '??':'Non suivi','!!':'Ignoré'}
const states:Record<string,string>={BACKED_UP:'Sauvegarde vérifiée',MERGE_READY:'Fusion préparée',
  REMOVAL_READY:'Retrait préparé',PURGE_PENDING:'Branche retirée, purge en attente',
  PROTECTED:'En attente',COMPLETED:'Décision terminée'}

function message(reason:unknown,fallback:string){
  const text=actionMessage(reason,fallback)
  return errors[text]??text
}

export function GitBranchAlignmentOverview({projectId,close}:{projectId:string;close:(count:number|undefined)=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const generation=useRef(0)
  const [inventory,setInventory]=useState<Inventory>()
  const [receipts,setReceipts]=useState<Receipt[]>([])
  const [branch,setBranch]=useState('')
  const [plan,setPlan]=useState<Plan>()
  const [choice,setChoice]=useState<Choice>()
  const [patch,setPatch]=useState<{path:string;text:string;truncated?:boolean}>()
  const [recovery,setRecovery]=useState<string>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [lookup,setLookup]=useState('')
  const [orphanChange,setOrphanChange]=useState('')
  const [successorRun,setSuccessorRun]=useState('')
  const storageKey='git-guided-alignment:'+projectId
  const [requestId,setRequestId]=useState(()=>sessionStorage.getItem(storageKey)||newRequestId())
  const git='projects/'+encodeURIComponent(projectId)+'/git/'
  const receiptPath=git+'alignment-guided/'+encodeURIComponent(requestId)
  const previewPath=git+'alignment-guided-preview'
  const selected=receipts.find(row=>row.branch===branch)

  useEffect(()=>{
    dialog.current?.showModal()
  },[])

  useEffect(()=>{
    let active=true
    void Promise.all([api<Inventory>(git+'alignment-preview'),api<{receipts:Receipt[]}>(receiptPath)])
      .then(([next,results])=>{
        if(!active)return
        setInventory(next)
        setReceipts(results.receipts)
      })
      .catch(reason=>{if(active)setError(message(reason,'Impossible de lire l’inventaire.'))})
    return ()=>{active=false;generation.current+=1}
  },[git,receiptPath])

  useEffect(()=>{
    if(!busy)return
    let active=true
    const timer=window.setInterval(()=>{
      void api<{receipts:Receipt[]}>(receiptPath).then(value=>{if(active)setReceipts(value.receipts)}).catch(()=>{})
    },1500)
    return ()=>{active=false;window.clearInterval(timer)}
  },[busy,receiptPath])

  async function inspect(name:string,orphan?:{change:string;run_id:string}){
    if(name!==branch){
      setOrphanChange('')
      setSuccessorRun('')
    }
    const sequence=++generation.current
    setBranch(name)
    setPlan(undefined)
    setError('')
    setPatch(undefined)
    setRecovery(undefined)
    setChoice(undefined)
    if(receipts.some(receipt=>receipt.branch===name&&
      (receipt.state==='COMPLETED'||receipt.state==='PURGE_PENDING')))return
    const query=new URLSearchParams({branch:name})
    if(orphan){
      query.set('orphan_change',orphan.change)
      query.set('successor_run',orphan.run_id)
    }
    try{
      const data=await api<Plan>(previewPath+'?'+query)
      if(sequence===generation.current)setPlan(data)
    }catch(reason){
      if(sequence===generation.current)setError(message(reason,'Impossible de comparer cette branche.'))
    }
  }

  async function readPatch(path:string,local:boolean){
    const sequence=generation.current
    const query=new URLSearchParams({branch,file:path,local:String(local)})
    if(plan?.orphan){
      query.set('orphan_change',plan.orphan.change)
      query.set('successor_run',plan.orphan.run_id)
    }
    try{
      const result=await api<Plan>(previewPath+'?'+query)
      if(sequence===generation.current)setPatch({path,text:result.patch??'',truncated:result.truncated})
    }catch(reason){
      if(sequence===generation.current)setError(message(reason,'Impossible de lire la différence.'))
    }
  }

  async function apply(action:Choice,digest:string){
    setBusy(true)
    setError('')
    sessionStorage.setItem(storageKey,requestId)
    try{
      const proof=plan?.orphan
      const request=proof?{branch,choice:action,digest,orphan_change:proof.change,successor_run:proof.run_id}:
        {branch,choice:action,digest}
      const receipt=await api<Receipt>(receiptPath,request)
      setReceipts(previous=>[receipt,...previous.filter(item=>item.branch!==receipt.branch)])
      setChoice(undefined)
      if(receipt.error)setError(errors[receipt.error]??receipt.error)
      if(receipt.state==='COMPLETED'||receipt.state==='PURGE_PENDING'){
        setPlan(undefined)
        setInventory(await api<Inventory>(git+'alignment-preview'))
      }
    }catch(reason){
      setError(message(reason,'Impossible de confirmer le résultat. Relisez le reçu.'))
      try{setReceipts((await api<{receipts:Receipt[]}>(receiptPath)).receipts)}catch{}
    }finally{
      setBusy(false)
    }
  }

  async function restore(){
    setBusy(true)
    setError('')
    try{
      const result=await api<Recovery>(receiptPath+'/restore?'+new URLSearchParams({branch}),{})
      setRecovery(result.worktree)
    }catch(reason){
      setError(message(reason,'Impossible de restaurer la sauvegarde.'))
    }finally{
      setBusy(false)
    }
  }

  function openReceipt(id:string){
    generation.current+=1
    setBranch('')
    setPlan(undefined)
    setPatch(undefined)
    setChoice(undefined)
    setRecovery(undefined)
    setError('')
    setReceipts([])
    setLookup('')
    setOrphanChange('')
    setSuccessorRun('')
    sessionStorage.setItem(storageKey,id)
    setRequestId(id)
  }

  function files(label:string,items:FileChange[],openPatch?:((file:string)=>void)){
    return <details>
      <summary>{label} ({items.length})</summary>
      <ul>{items.map(file=><li key={file.path}>
        <code>{file.path}</code> · {fileLabels[file.status]??file.status}
        {openPatch&&<button type="button" onClick={()=>openPatch(file.path)}>Voir la différence</button>}
      </li>)}</ul>
    </details>
  }

  const eligibleOrphan=inventory?.inventory.some(row=>row.branch===branch&&row.orphan_candidate)
  const branches=[...new Set([...(inventory?.inventory??[]).flatMap(row=>row.branch?[row.branch]:[]),
    ...receipts.map(row=>row.branch)])]
  return <dialog ref={dialog} className="lifecycle-dialog agent-config-dialog"
    aria-label="Alignement des branches" onClose={()=>close(inventory?.branch_count)}>
    <h2>Alignement des branches</h2>
    {inventory&&<p>{inventory.branch_count} branches locales · {inventory.worktree_count} worktrees secondaires</p>}
    <details><summary>Reçu d’alignement</summary>
      <p><code>{requestId}</code></p>
      <label>Identifiant du reçu <input value={lookup} onChange={event=>setLookup(event.target.value)} /></label>
      <button type="button" disabled={busy||!lookup.trim()} onClick={()=>openReceipt(lookup.trim())}>Ouvrir le reçu</button>
      <button type="button" disabled={busy} onClick={()=>openReceipt(newRequestId())}>Nouveau parcours</button>
    </details>
    <label>Branche à traiter <select value={branch} disabled={busy} onChange={event=>void inspect(event.target.value)}>
      <option value="">Sélectionner une branche</option>
      {branches.map(name=><option key={name}>{name}</option>)}
    </select></label>
    {eligibleOrphan&&!plan&&!selected&&<fieldset>
      <legend>Vérifier la livraison du successeur</legend>
      <label>Change repris <input value={orphanChange} onChange={event=>setOrphanChange(event.target.value)} /></label>
      <label>RUN successeur <input value={successorRun} onChange={event=>setSuccessorRun(event.target.value)} /></label>
      <button type="button" disabled={busy||!orphanChange.trim()||!successorRun.trim()}
        onClick={()=>void inspect(branch,{change:orphanChange.trim(),run_id:successorRun.trim()})}>Vérifier le successeur</button>
    </fieldset>}
    {error&&<p role="alert">{error}</p>}
    {busy&&<p role="status">Décision en cours…</p>}
    {selected&&<p role="status">{states[selected.state]??selected.state} · {choices[selected.choice]}</p>}
    {selected?.backup?.verified&&!selected.backup_purged&&selected.state!=='PURGE_PENDING'&&<p>Sauvegarde vérifiée · <code>{selected.backup.id}</code></p>}
    {selected?.backup_purged&&<p role="status">Sauvegarde du reçu supprimée.</p>}
    {(selected?.state==='COMPLETED'||selected?.state==='PURGE_PENDING')&&selected.choice!=='KEEP'&&<p>
      Branche supprimée. {selected.plan.checkout&&<>Dossier retiré <code>{selected.plan.checkout}</code>.</>}
    </p>}
    {plan&&<section aria-label="Comparaison de la branche">
      <h3>{plan.branch}</h3>
      {plan.checkout&&<p>Dossier du worktree <code>{plan.checkout}</code></p>}
      <p>{plan.commits} commits hors de la principale · <code>{plan.tip.slice(0,12)}</code></p>
      {plan.orphan&&<p>Livraison {plan.orphan.delivery} vérifiée pour <code>{plan.orphan.run_id}</code>.</p>}
      {files('Fichiers apportés par les commits',plan.branch_files,path=>void readPatch(path,false))}
      {files('Fichiers modifiés par la fusion proposée',plan.merge_files)}
      {files('Écarts locaux du worktree',plan.local_files,path=>void readPatch(path,true))}
      {!plan.orphan&&!plan.merge_tree&&<p>La fusion présente des conflits. Le retrait sans fusion reste possible après sauvegarde.</p>}
      {patch&&<details open><summary>{patch.path}{patch.truncated?' · extrait':''}</summary>
        <pre>{patch.text||'Aucune différence textuelle disponible.'}</pre></details>}
      {!selected&&<div className="form-actions">
        {!plan.orphan&&<button type="button" disabled={busy} onClick={()=>setChoice('KEEP')}>{choices.KEEP}</button>}
        {!plan.orphan&&!!plan.merge_tree&&<button type="button" disabled={busy} onClick={()=>setChoice('MERGE_REMOVE')}>{choices.MERGE_REMOVE}</button>}
        <button type="button" disabled={busy} onClick={()=>setChoice('REMOVE')}>{choices.REMOVE}</button>
        {!plan.orphan&&<button type="button" disabled={busy}
          onClick={()=>setChoice('REMOVE_PURGE')}>{choices.REMOVE_PURGE}</button>}
      </div>}
      {choice&&<section aria-label="Confirmation du choix">
        <p>{choices[choice]} <strong>{plan.branch}</strong> ?</p>
        {choice!=='KEEP'&&<p>CAB vérifiera la restauration avant de supprimer la référence et le dossier associé.</p>}
        {choice==='REMOVE'&&<p>Les {plan.commits} commits hors principale resteront dans la sauvegarde. La principale ne sera pas modifiée.</p>}
        {choice==='REMOVE_PURGE'&&<p>Après le retrait, CAB effacera définitivement la sauvegarde de ce reçu.
          Les fichiers locaux et les {plan.commits} commits hors principale ne seront plus restaurables depuis cette copie.</p>}
        <button type="button" disabled={busy} onClick={()=>void apply(choice,plan.digest)}>Confirmer le choix</button>
        <button type="button" disabled={busy} onClick={()=>setChoice(undefined)}>Annuler</button>
      </section>}
    </section>}
    <div className="form-actions">
      {branch&&!selected&&<button type="button" disabled={busy} onClick={()=>void inspect(branch)}>Actualiser la comparaison</button>}
      {!!selected&&selected.state!=='COMPLETED'&&<button type="button" disabled={busy}
        onClick={()=>void apply(selected.choice,selected.digest)}>
        {selected.state==='PURGE_PENDING'?'Reprendre la purge':'Reprendre sur le même reçu'}</button>}
      {selected?.backup?.verified&&!selected.backup_purged&&selected.state!=='PURGE_PENDING'&&<button type="button" disabled={busy} onClick={()=>void restore()}>Restaurer dans une nouvelle copie</button>}
      <button type="button" disabled={busy} onClick={()=>dialog.current?.close()}>Fermer</button>
    </div>
    {recovery&&<p role="status">Copie restaurée <code>{recovery}</code></p>}
  </dialog>
}
