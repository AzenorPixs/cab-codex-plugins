import {useEffect,useRef,useState} from 'react'
import {api,ApiError} from './api'
import {ForgeActionError} from './ForgeActionOverview'

export function canVerifyForgeOperation(error:unknown){
  return error instanceof ApiError&&['forge-push-pending','forge-push-result-unknown','forge-sync-local-unconfirmed'].includes(error.code)
}

type Divergence={branch:string;expected:string;observed:string;tag_count:number;tags:{ref:string;before:string;after:string}[];confirmation:string}
export function VerifyForgeOperation({path,busy,onBusy,onVerified,onPrepare}:{path:string;busy:boolean;onBusy:(value:boolean)=>void;onVerified:()=>void;onPrepare:()=>void}){
  const [notice,setNotice]=useState('')
  const [error,setError]=useState<unknown>(null)
  const [divergence,setDivergence]=useState<Divergence|null>(null)
  const verify=async(confirmation?:string)=>{
    onBusy(true);setError(null);setDivergence(null)
    try{
      const result=await api<{closed_unconfirmed?:boolean;creation_observed?:boolean}>(`${path}/reconcile`,confirmation?{confirmation}:{})
      setNotice(result.closed_unconfirmed?'Tentative close. Son résultat reste incertain dans l’historique.':result.creation_observed?'Dépôt observé. Vérifier le nouvel aperçu avant envoi.':'L’état cible est confirmé.')
      onVerified()
    }catch(reason){
      const details=reason instanceof ApiError?reason.details as Divergence|undefined:undefined
      if(details?.confirmation&&Array.isArray(details.tags))setDivergence(details)
      setError(reason)
    }finally{onBusy(false)}
  }
  if(notice)return <><p role="status">{notice}</p><button type="button" onClick={onPrepare}>Préparer un nouvel aperçu</button></>
  return <>
    <ForgeActionError error={error} fallback="La vérification est indisponible."/>
    {divergence&&<div>
      <p>Branche <strong>{divergence.branch}</strong><br/>Commit attendu <code>{divergence.expected.slice(0,12)}</code><br/>Commit observé <code>{divergence.observed.slice(0,12)||'Branche absente'}</code></p>
      {divergence.tag_count>0&&<><p>{divergence.tag_count} écart(s) de tags</p><ul className="agent-config-content" style={{maxHeight:'35vh',overflow:'auto'}}>
        {divergence.tags.map(tag=><li key={tag.ref}><code>{tag.ref.slice('refs/tags/'.length)}</code> · attendu {tag.before.slice(0,12)||'absent'} · observé {tag.after.slice(0,12)||'absent'}</li>)}
      </ul>{divergence.tag_count>divergence.tags.length&&<p>Liste limitée à {divergence.tags.length} tags.</p>}</>}
      <button type="button" onClick={()=>void verify(divergence.confirmation)} disabled={busy}>Clore la tentative incertaine</button>
    </div>}
    <button type="button" onClick={()=>void verify()} disabled={busy}>Vérifier l’opération précédente</button>
  </>
}

type Preview={nonce:string;branch:string;local_branch:string;head:string;remote:string|null;dirty:boolean;tags?:{name:string;remote:boolean;before?:string;after?:string}[]}
export function ForgePush({projectId,forge,label}:{projectId:string;forge:string;label:string}){
  const [open,setOpen]=useState(false);const [busy,setBusy]=useState(false);const [preview,setPreview]=useState<Preview|null>(null);const [error,setError]=useState<unknown>(null);const [finished,setFinished]=useState(false);const dialog=useRef<HTMLDialogElement>(null)
  const [canVerify,setCanVerify]=useState(false)
  const [attempt,setAttempt]=useState(0)
  const path=`projects/${encodeURIComponent(projectId)}/forges/${encodeURIComponent(forge)}`
  useEffect(()=>{
    if(!open){dialog.current?.close();return}
    if(!dialog.current?.open)dialog.current?.showModal()
    let active=true;setPreview(null);setError(null);setFinished(false);setCanVerify(false);setBusy(true)
    api<Preview>(`${path}/push-prepare`,{}).then(result=>{if(active)setPreview(result)}).catch(reason=>{if(active){setCanVerify(canVerifyForgeOperation(reason));setError(reason)}}).finally(()=>{if(active)setBusy(false)})
    return ()=>{active=false}
  },[open,path,attempt])
  const send=async()=>{if(!preview)return;setBusy(true);setError(null);try{await api(`${path}/push`,{nonce:preview.nonce});setFinished(true);setPreview(null)}catch(reason){setCanVerify(canVerifyForgeOperation(reason));setError(reason);setPreview(null)}finally{setBusy(false)}}
  return <><button type="button" className={`forge-edit git-commit forge-push-action${busy?' is-loading':''}`} aria-label={`Envoyer vers ${label}`} title={`Envoyer vers ${label}`} aria-busy={busy} disabled={busy} onClick={()=>setOpen(true)}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 16V4m-4 4 4-4 4 4"/><path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/></svg></button><dialog ref={dialog} className="lifecycle-dialog" aria-label={`Envoyer vers ${label}`} onCancel={event=>{if(busy)event.preventDefault();else setOpen(false)}} onClose={()=>setOpen(false)}><h2>Envoyer vers {label}</h2>{busy&&<p role="status">{preview?'Envoi en cours…':canVerify?'Vérification des références distantes…':'Lecture de la branche et des tags…'}</p>}{preview&&<><p>Branche locale : <strong>{preview.local_branch}</strong><br/>Branche distante : <strong>{preview.branch}</strong><br/>Commit à envoyer : <code>{preview.head.slice(0,12)}</code><br/>Commit distant observé : <code>{preview.remote?.slice(0,12)||'Branche absente'}</code></p><p>L’envoi aligne le commit et ses tags en une seule opération.</p>{preview.tags?.length?<ul aria-label="Tags du commit">{preview.tags.map(tag=><li key={tag.name}>
  <code>{tag.name}</code> · {tag.before&&tag.after?<>Remplacer <code>{tag.before.slice(0,12)}</code> par <code>{tag.after.slice(0,12)}</code></>:
    tag.remote?'Déjà aligné':'À envoyer'}
</li>)}</ul>:null}{preview.dirty&&<p>Les modifications locales non commitées ne seront pas envoyées.</p>}</>}{finished&&<p role="status">Envoi confirmé.</p>}<ForgeActionError error={error} fallback="L’envoi est indisponible."/><div className="form-actions">{open&&canVerify&&<VerifyForgeOperation path={path} busy={busy} onBusy={setBusy} onVerified={()=>setError(null)} onPrepare={()=>setAttempt(value=>value+1)}/>}{preview&&<button type="button" onClick={()=>void send()} disabled={busy}>Envoyer</button>}<button type="button" onClick={()=>setOpen(false)} disabled={busy}>{preview?'Annuler':'Fermer'}</button></div></dialog></>
}
