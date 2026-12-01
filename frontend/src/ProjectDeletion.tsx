import {useEffect,useRef,useState,type ReactNode} from 'react'
import {useNavigate} from '@tanstack/react-router'
import {useQueryClient} from '@tanstack/react-query'
import {api,ApiError} from './api'
import {type Project} from './Projects'

type Preview={
  name:string
  root:string
  delete_files:boolean
  deletion_digest:string
  counts:{changes:number;sessions:number;runs:number}
}

const messages:Record<string,string>={
  'administrator-required':'La suppression d’un projet est réservée à l’administration.',
  'project-deletion-not-found':'Ce projet a déjà été retiré du catalogue. Actualisez la liste des projets.',
  'project-deletion-busy':'Une session, une opération ou une déclaration du projet reste à traiter dans CAB.',
  'project-deletion-shared-data':'Des données du projet sont encore référencées par un autre projet.',
  'project-deletion-root-shared':'Le dossier chevauche celui d’un autre projet enregistré.',
  'project-deletion-root-unsafe':'Le dossier doit appartenir au projet, se trouver sous la racine configurée dans CAB et être accessible sans traverser de lien ou de montage.',
  'project-deletion-preview-stale':'Les données du projet ont changé. Rouvrez la corbeille pour vérifier la sélection.',
  'project-deletion-unconfirmed':'Le résultat de l’effacement doit être vérifié avant toute nouvelle demande.',
}

function errorMessage(error:unknown,fallback:string){
  return error instanceof ApiError?messages[error.code]||fallback:fallback
}

function DeletionDialog({title,busy,close,children}:{title:string;busy:boolean;close:()=>void;children:ReactNode}){
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{
    const node=dialog.current
    node?.showModal()
    return ()=>{node?.close()}
  },[])
  return <dialog ref={dialog} className="lifecycle-dialog deletion-dialog" aria-label={title} onCancel={event=>{
    event.preventDefault()
    if(!busy)close()
  }}>
    <h2>{title}</h2>
    {children}
  </dialog>
}

export function ProjectDeletion({project}:{project:Project}){
  const client=useQueryClient()
  const navigate=useNavigate()
  const [open,setOpen]=useState(false)
  const [purge,setPurge]=useState(false)
  const [files,setFiles]=useState(false)
  const [preview,setPreview]=useState<Preview>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const endpoint=`projects/${project.id}/deletion`

  function show(){
    setPurge(false)
    setFiles(false)
    setPreview(undefined)
    setError('')
    setOpen(true)
  }

  async function review(){
    if(!purge||busy)return
    setBusy(true)
    setError('')
    try{
      setPreview(await api<Preview>(`${endpoint}/preview`,{delete_files:files}))
    }catch(error){
      setError(errorMessage(error,'La prévisualisation de la suppression est indisponible.'))
    }finally{
      setBusy(false)
    }
  }

  async function remove(){
    if(!preview||!purge||busy||error)return
    setBusy(true)
    try{
      await api(endpoint,{
        purge_cab:purge,
        delete_files:preview.delete_files,
        confirm:true,
        deletion_digest:preview.deletion_digest,
      })
      setOpen(false)
      client.setQueryData<{projects:Project[]}>(['projects'],old=>old&&({projects:old.projects.filter(item=>item.id!==project.id)}))
      await navigate({to:'/projects',replace:true})
      await client.invalidateQueries()
    }catch(error){
      setError(errorMessage(error,'Résultat de la suppression indisponible. Actualisez la liste des projets pour vérifier son état.'))
    }finally{
      setBusy(false)
    }
  }

  return <>
    <button type="button" className="lifecycle-icon danger" title="Supprimer le projet" aria-label="Supprimer le projet" onClick={show}>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
        <path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/>
      </svg>
    </button>
    {open&&!preview&&<DeletionDialog key="selection" title="Supprimer le projet" busy={busy} close={()=>setOpen(false)}>
      <p><strong>{project.public_metadata?.values.PROJECT_NAME||project.name}</strong></p>
      <label className="historical-consent"><input type="checkbox" checked={purge} disabled={busy} onChange={event=>setPurge(event.target.checked)}/>Supprimer toutes les données du projet dans CAB (obligatoire)</label>
      <label className="historical-consent"><input type="checkbox" checked={files} disabled={busy} onChange={event=>setFiles(event.target.checked)}/>Supprimer aussi le dossier du projet et tout son contenu</label>
      {error&&<p role="alert">{error}</p>}
      <div className="form-actions">
        <button type="button" disabled={!purge||busy} onClick={()=>void review()}>Valider</button>
        <button type="button" className="secondary-button" disabled={busy} onClick={()=>setOpen(false)}>Annuler</button>
      </div>
    </DeletionDialog>}
    {open&&preview&&<DeletionDialog key="confirmation" title="Confirmer la suppression du projet" busy={busy} close={()=>setOpen(false)}>
      <p><strong>{preview.name}</strong></p>
      <p className="deletion-warning">Cette action est irréversible.</p>
      <ul>
        <li>Toutes les données du projet dans CAB, dont {preview.counts.changes} change(s), {preview.counts.sessions} session(s) et {preview.counts.runs} RUN.</li>
        <li>{preview.delete_files?<>Suppression du dossier <code>{preview.root}</code> et de tout son contenu.</>:<>Le dossier du projet sera conservé.</>}</li>
      </ul>
      {error&&<p role="alert">{error}</p>}
      {busy&&<p role="status">Suppression en cours…</p>}
      <div className="form-actions">
        <button type="button" disabled={busy||!!error} onClick={()=>void remove()}>Supprimer définitivement</button>
        <button type="button" className="secondary-button" disabled={busy} autoFocus onClick={()=>setOpen(false)}>Annuler</button>
      </div>
    </DeletionDialog>}
  </>
}
