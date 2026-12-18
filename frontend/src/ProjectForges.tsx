import {GitStageModified} from './GitStageModified'
import {ForgeSync} from './ForgeSync'
import {ForgeActionError,ForgeActionOverview} from './ForgeActionOverview'
import {GitHistoryOverview} from './GitHistoryOverview'
import {GitCommitRemove} from './GitCommitRemove'
import {GitTagEditor} from './GitTagEditor'
import {ForgePush} from './ForgePush'
import {ForgeAuthOverview} from './ForgeAuthOverview'
import {ForgeRefresh} from './ForgeRefresh'
import {PublishedArtifactRows,PublishForgeArtifacts,useForgeArtifacts} from './ForgeArtifacts'
import {ForgeComparisonOverview} from './ForgeComparisonOverview'
import {newRequestId} from './requestId'
import {useGitVersion} from './CabVersion'
import {GitBranchesOverview} from './GitBranchesOverview'
import {GitFilesOverview} from './GitFilesOverview'
import {GitChangesOverview} from './GitChangesOverview'
import {GitCommitOverview,GitMetadataFields,type Draft} from './GitCommitOverview'
import {ProjectConfigurationEditor} from './ProjectConfigurationEditor'
import {useQuery,useQueryClient} from '@tanstack/react-query'
import {useEffect,useRef,useState} from 'react'
import {api,streamGitCommit} from './api'
import {ForgeEditor} from './ForgeEditor'
import {type ForgeRepository,type Project} from './Projects'

// Logos Simple Icons, CC0 1.0.
const forgeIcons:Record<string,string>={FORGEJO:'M16.7773 0c1.6018 0 2.9004 1.2986 2.9004 2.9005s-1.2986 2.9004-2.9004 2.9004c-1.0854 0-2.0315-.596-2.5288-1.4787H12.91c-2.3322 0-4.2272 1.8718-4.2649 4.195l-.0007 2.1175a7.0759 7.0759 0 0 1 4.148-1.4205l.1176-.001 1.3385.0002c.4973-.8827 1.4434-1.4788 2.5288-1.4788 1.6018 0 2.9004 1.2986 2.9004 2.9005s-1.2986 2.9004-2.9004 2.9004c-1.0854 0-2.0315-.596-2.5288-1.4787H12.91c-2.3322 0-4.2272 1.8718-4.2649 4.195l-.0007 2.319c.8827.4973 1.4788 1.4434 1.4788 2.5287 0 1.602-1.2986 2.9005-2.9005 2.9005-1.6018 0-2.9004-1.2986-2.9004-2.9005 0-1.0853.596-2.0314 1.4788-2.5287l-.0002-9.9831c0-3.887 3.1195-7.0453 6.9915-7.108l.1176-.001h1.3385C14.7458.5962 15.692 0 16.7773 0ZM7.2227 19.9052c-.6596 0-1.1943.5347-1.1943 1.1943s.5347 1.1943 1.1943 1.1943 1.1944-.5347 1.1944-1.1943-.5348-1.1943-1.1944-1.1943Zm9.5546-10.4644c-.6596 0-1.1944.5347-1.1944 1.1943s.5348 1.1943 1.1944 1.1943c.6596 0 1.1943-.5347 1.1943-1.1943s-.5347-1.1943-1.1943-1.1943Zm0-7.7346c-.6596 0-1.1944.5347-1.1944 1.1943s.5348 1.1943 1.1944 1.1943c.6596 0 1.1943-.5347 1.1943-1.1943s-.5347-1.1943-1.1943-1.1943Z',GITHUB:'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12',GITLAB:'m23.6004 9.5927-.0337-.0862L20.3.9814a.851.851 0 0 0-.3362-.405.8748.8748 0 0 0-.9997.0539.8748.8748 0 0 0-.29.4399l-2.2055 6.748H7.5375l-2.2057-6.748a.8573.8573 0 0 0-.29-.4412.8748.8748 0 0 0-.9997-.0537.8585.8585 0 0 0-.3362.4049L.4332 9.5015l-.0325.0862a6.0657 6.0657 0 0 0 2.0119 7.0105l.0113.0087.03.0213 4.976 3.7264 2.462 1.8633 1.4995 1.1321a1.0085 1.0085 0 0 0 1.2197 0l1.4995-1.1321 2.4619-1.8633 5.006-3.7489.0125-.01a6.0682 6.0682 0 0 0 2.0094-7.003z'}
const forges=[['FORGEJO','Forgejo'],['GITHUB','GitHub'],['GITLAB','GitLab']] as const
type RepositoryStatus={state:'absent'|'empty'|'populated'|'unknown';diagnostic?:string;creation?:string}
const repositoryLabels:Record<RepositoryStatus['state'],string>={
  absent:'Dépôt absent',empty:'Dépôt existant et vide',populated:'Dépôt contenant des références',unknown:'État non vérifiable',
}
const forgeLabels:Record<string,string>={BASE_URL:'URL',OWNER:'Utilisateur',TOKEN:'Token',REPOSITORY:'Dépôt',NAME:'Nom',BRANCH:'Branche'}
function forgeTagLabel(repository?:ForgeRepository & {versions_available?:boolean}){
  if(!repository?.versions)return 'Indisponible'
  const tags=repository.versions
  const label=tags.length?tags.join(', '):'Aucun tag'
  if(repository.versions_available===false||!repository.available)return label+' (lecture indisponible)'
  return label
}
function forgeRepositoryUrl(values:Record<string,string>,forge:string){
  const base=values[`REMOTE_${forge}_BASE_URL`],owner=values[`REMOTE_${forge}_OWNER`],repo=values[`REMOTE_${forge}_REPOSITORY`]
  if(!base||!owner||!repo||repo.includes('/')||repo==='.'||repo==='..')return undefined
  const parts=owner.split('/');if(parts.some(part=>!part||part==='.'||part==='..'))return undefined
  try{const url=new URL(base);if(!['http:','https:'].includes(url.protocol)||url.username||url.password||url.search||url.hash)return undefined;return `${base.replace(/\/+$/,'')}/${parts.map(encodeURIComponent).join('/')}/${encodeURIComponent(repo)}`}catch{return undefined}
}
function localCommitDate(){
  const now=new Date(),offset=-now.getTimezoneOffset(),absolute=Math.abs(offset),pad=(value:number)=>String(value).padStart(2,'0')
  return new Date(now.getTime()+offset*60000).toISOString().slice(0,19)+(offset>=0?'+':'-')+pad(Math.floor(absolute/60))+':'+pad(absolute%60)
}
function commitTime(value?:string){
  if(!value)return '—'
  const date=new Date(value);if(Number.isNaN(date.getTime()))return '—'
  const pad=(number:number)=>String(number).padStart(2,'0')
  return `${pad(date.getDate())}.${pad(date.getMonth()+1)}.${pad(date.getFullYear()%100)} ${pad(date.getHours())}.${pad(date.getMinutes())}`
}
function objectSize(value?:number){
  if(value===undefined)return '—'
  if(value<1024)return `${value} octet${value===1?'':'s'}`
  const units=['Kio','Mio','Gio','Tio'];let size=value/1024;let unit=0
  while(size>=1024&&unit<units.length-1){size/=1024;unit++}
  return `${size.toLocaleString('fr-FR',{maximumFractionDigits:2})} ${units[unit]}`
}
export function ProjectForges({project}:{project:Project}){
  const published=useForgeArtifacts(project.id)
  const [error,setError]=useState('');const snapshot=project.public_metadata;const values=snapshot?.values||{};const client=useQueryClient();const gitVersion=useGitVersion();const [gitBusy,setGitBusy]=useState(false);const [gitRefreshBusy,setGitRefreshBusy]=useState(false);const [gitAutoBusy,setGitAutoBusy]=useState(true);const [forgeRefreshReady,setForgeRefreshReady]=useState('')
  useEffect(()=>{let active=true;setError('');setForgeRefreshReady('');api(`projects/${project.id}/refresh`,{}).catch(()=>{if(active)setError('La relecture de project.env est temporairement indisponible.')}).finally(()=>{if(active)setForgeRefreshReady(project.id)});return ()=>{active=false}},[project.id])
  useEffect(()=>{let active=true;setGitAutoBusy(true);void api(`projects/${project.id}/git/status/refresh`,{}).catch(()=>{if(active)setError('La lecture de l’état Git est temporairement indisponible.')}).finally(()=>{if(active)setGitAutoBusy(false)});return ()=>{active=false}},[project.id])
  const [commitMessageEdited,setCommitMessageEdited]=useState(false)
  const [gitCommitBusy,setGitCommitBusy]=useState(false);const [gitCommitResult,setGitCommitResult]=useState('');const [commitOpen,setCommitOpen]=useState(false);const [commitMetadata,setCommitMetadata]=useState<Draft>({author:'',email:'',date:'',message:'',tag_name:'',new_tag:'',tag_description:''});const [commitError,setCommitError]=useState('');const [tagConflict,setTagConflict]=useState('');const [commitRequest,setCommitRequest]=useState('');const [commitFinished,setCommitFinished]=useState('');const [commitStarted,setCommitStarted]=useState(false);const [commitLog,setCommitLog]=useState('');const commitConsole=useRef<HTMLPreElement>(null);const commitDialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{if(commitOpen)commitDialog.current?.showModal();else commitDialog.current?.close()},[commitOpen])
  const [commitChange,setCommitChange]=useState('')
  const commitChanges=useQuery({
    queryKey:['project-changes',project.id],
    queryFn:()=>api<{changes:{id:string;identifier:string}[]}>(`projects/${project.id}/changes`),
    enabled:commitOpen&&!commitStarted,
  })
  const commitStages:Record<string,string>={waiting:'En attente du dépôt Git…',checking:'Vérification du tag…',initializing:'Initialisation du dépôt…',identity:'Configuration de l’identité Git…',staging:'Indexation des modifications…',committing:'Création du commit…',tagging:'Création ou déplacement du tag…',refreshing:'Actualisation de l’état Git…','initializing-forges':'Initialisation des forges configurées…',completed:'Commit créé.',unchanged:'Aucune modification à enregistrer.',failed:'Le commit a échoué ou son résultat est incertain.'}
  useEffect(()=>{if(commitConsole.current)commitConsole.current.scrollTop=commitConsole.current.scrollHeight},[commitLog])
  const commitGit=async(expectedTag='')=>{const requestId=newRequestId();setCommitRequest(requestId);setCommitFinished('');setCommitStarted(true);setCommitLog('');setGitCommitBusy(true);setCommitError('');setError('');setGitCommitResult('');try{const result=await streamGitCommit<{created:boolean;tag_conflict?:string}>(`projects/${project.id}/git/commit-stream`,{tag:commitMetadata.new_tag,description:commitMessageEdited?commitMetadata.message:'',author:commitMetadata.author,email:commitMetadata.email,date:commitMetadata.date,tag_description:commitMetadata.tag_description,change:commitChange,expected_tag:expectedTag,request_id:requestId},text=>setCommitLog(old=>(old+text).slice(-131072)));if(result.tag_conflict){setTagConflict(result.tag_conflict);return}const message=result.created?'Commit créé.':'Aucune modification à enregistrer.';setGitCommitResult(message);setCommitFinished(message);await client.invalidateQueries({queryKey:['projects']})}catch(reason){setTagConflict('');setCommitError(reason instanceof Error?reason.message:'Le commit Git a échoué.')}finally{setGitCommitBusy(false)}}
  const [gitFailure,setGitFailure]=useState<{title:string;error:unknown}|null>(null)
  const [gitCleanBusy,setGitCleanBusy]=useState(false)
  const cleanGit=async()=>{setGitCleanBusy(true);setError('');try{await api(`projects/${project.id}/git/clean`,{});await client.invalidateQueries({queryKey:['projects']})}catch(error){setGitFailure({title:'Nettoyage Git',error})}finally{setGitCleanBusy(false)}}
  const refreshGit=async()=>{setGitRefreshBusy(true);setError('');try{
    const result=await api<{git_status:{available?:boolean}|null}>(`projects/${project.id}/git/status/refresh/manual`,{})
    if(result.git_status===null||result.git_status?.available===false)throw new Error('CAB n’a pas pu lire l’état du dépôt Git local.')
    await client.invalidateQueries({queryKey:['projects']})
  }catch(error){setGitFailure({title:'Rafraîchissement de Git',error})}finally{setGitRefreshBusy(false)}}
  const initializeGit=async()=>{setGitBusy(true);setError('');try{await api(`projects/${project.id}/git/initialize`,{});await client.invalidateQueries({queryKey:['projects']})}catch(error){setGitFailure({title:'Initialisation de Git',error})}finally{setGitBusy(false)}}
  return <section className="project-forges-content"><p className="eyebrow">DEPÔTS DU PROJET</p>{error&&<p role="alert">{error}</p>}{gitFailure&&<ForgeActionOverview title={`Overview · ${gitFailure.title}`} close={()=>setGitFailure(null)}><ForgeActionError error={gitFailure.error} fallback="L’action Git a échoué."/></ForgeActionOverview>}<dialog ref={commitDialog} className={`lifecycle-dialog forge-editor${commitStarted?" git-commit-console-dialog":""}`} style={commitStarted?undefined:{width:'min(60rem,95vw)',maxHeight:'90dvh',overflowY:'auto'}} aria-label="Commit Git" onCancel={event=>{if(gitCommitBusy)event.preventDefault();else setCommitOpen(false)}} onClose={()=>setCommitOpen(false)}><h2>{commitStarted?"Suivi du commit Git":"Commit Git"}</h2>{!commitStarted&&(snapshot?.git_initialized===0||snapshot?.git_status?.initial_commit)&&<p>Le premier commit initialise en privé les dépôts absents des forges configurées.</p>}{!commitStarted&&<GitMetadataFields value={commitMetadata} tags={[]} disabled={gitCommitBusy} messageLimit={2000} onChange={(key,value)=>{if(key==='message')setCommitMessageEdited(true);setCommitMetadata(previous=>({...previous,[key]:value}));setTagConflict('')}} onTagChange={()=>{}}/>}{!commitStarted&&<label>Change OpenSpec<select value={commitChange} disabled={gitCommitBusy||commitChanges.isPending||commitChanges.isError} onChange={event=>setCommitChange(event.target.value)}><option value="">Aucun change</option>{[...(commitChanges.data?.changes??[])].sort((a,b)=>a.identifier.localeCompare(b.identifier)).map(change=><option key={change.id} value={change.identifier}>{change.identifier}</option>)}</select>{commitChanges.isError&&<span role="alert">La liste des changes est temporairement indisponible.</span>}</label>}{commitStarted&&<pre ref={commitConsole} className="git-commit-console" aria-label="Console Git">{commitLog||"Préparation du commit…"}</pre>}{gitCommitBusy&&<p role="status" aria-live="polite">{snapshot?.git_commit_progress?.request_id===commitRequest?commitStages[snapshot.git_commit_progress.stage]||"Commit en cours…":"Préparation du commit…"}</p>}{commitFinished&&<p role="status">{commitFinished}</p>}{commitError&&<p role="alert">{commitError}</p>}{commitFinished||commitError?<div className="form-actions"><button type="button" onClick={()=>setCommitOpen(false)}>Fermer</button></div>:tagConflict?<><p role="alert">Le tag « {commitMetadata.new_tag} » existe déjà. Voulez-vous le déplacer vers le nouveau commit local ?</p><div className="form-actions"><button type="button" onClick={()=>void commitGit(tagConflict)} disabled={gitCommitBusy}>Oui, déplacer</button><button type="button" onClick={()=>setCommitOpen(false)} disabled={gitCommitBusy}>Non, annuler</button></div></>:<div className="form-actions"><button type="button" onClick={()=>void commitGit()} disabled={gitCommitBusy}>Commit</button><button type="button" onClick={()=>setCommitOpen(false)} disabled={gitCommitBusy}>Annuler</button></div>}</dialog><div className="agents-grid project-forges"><article className="agent-card forge-card project-git-card"><div className="forge-heading"><div className="forge-heading-main"><h2><svg className="forge-logo project-git-logo" viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 10.9 13.1.5a1.7 1.7 0 0 0-2.4 0L8.5 2.7l2.8 2.8a2 2 0 0 1 2.5 2.5l2.7 2.7a2 2 0 1 1-1.2 1.2l-2.5-2.5v6.6a2 2 0 1 1-1.7 0V9.2a2 2 0 0 1-1.1-2.6L7.2 3.9.5 10.7a1.7 1.7 0 0 0 0 2.4l10.4 10.4a1.7 1.7 0 0 0 2.4 0L23.5 13a1.7 1.7 0 0 0 0-2.1Z"/></svg>Git{gitVersion&&<span className="project-git-version">{gitVersion}</span>}</h2><span className="agent-title-separator" aria-hidden="true">|</span><button type="button" className={`forge-edit git-refresh${gitRefreshBusy||gitAutoBusy?" is-loading":""}`} aria-label="Rafraîchir l’état Git" aria-busy={gitRefreshBusy||gitAutoBusy} title="Rafraîchir l’état Git" disabled={gitRefreshBusy} onClick={()=>void refreshGit()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M20 7v5h-5M4 17v-5h5"/><path d="M6.2 9a7 7 0 0 1 11.4-2L20 12M4 12l2.4 5a7 7 0 0 0 11.4-2"/></svg></button><button type="button" className={`forge-edit git-commit${gitCommitBusy?" is-loading":""}`} aria-label="Créer un commit local" title="Créer un commit local" aria-busy={gitCommitBusy} disabled={gitCommitBusy} onClick={()=>{setCommitMetadata({author:values.GIT_USER_NAME||'',email:values.GIT_USER_EMAIL||'',date:localCommitDate(),message:snapshot?.git_initialized===0||snapshot?.git_status?.initial_commit?'Initialisation du projet':'',tag_name:'',new_tag:values.PROJECT_VERSION||'',tag_description:''});setCommitMessageEdited(false);setCommitError('');setTagConflict('');setCommitRequest('');setCommitFinished('');setCommitStarted(false);setCommitLog('');setCommitChange('');setCommitOpen(true)}}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v4M6 3v18h6M15 3v5h4"/><path d="m13 17 2.5 2.5L21 14"/></svg></button>{snapshot?.git_initialized===0&&<button type="button" className="forge-edit" aria-label="Initialiser Git" title="Initialiser Git" disabled={gitBusy} onClick={()=>void initializeGit()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v10M7 12h10"/></svg></button>}</div><div className="git-heading-actions"><ProjectConfigurationEditor project={project} metadataRevision={snapshot?.revision||0} git/></div></div><div className="forge-card-content">{gitCommitResult&&<p role="status">{gitCommitResult}</p>}<dl>{([["GIT_USER_NAME","Utilisateur"],["GIT_USER_EMAIL","Courriel"]] as const).filter(([key])=>values[key]).map(([key,label])=><div key={key}><dt>{label}</dt><dd>{values[key]}</dd></div>)}{snapshot?.git_status&&<div><dt>Commits</dt><dd>{typeof snapshot.git_status.commit_count==="number"?<GitHistoryOverview projectId={project.id} count={snapshot.git_status.commit_count}/>:"—"}</dd></div>}{values.LOCAL_DEFAULT_BRANCH&&<div><dt>Branche</dt><dd><GitBranchesOverview projectId={project.id} branch={values.LOCAL_DEFAULT_BRANCH} count={snapshot?.git_status&&"branch_count" in snapshot.git_status&&typeof snapshot.git_status.branch_count==="number"?snapshot.git_status.branch_count:undefined}/></dd></div>}</dl>{snapshot?.git_status&&<dl>{[["État",snapshot.git_status.available===false?"Indisponible":(snapshot.git_status.modified||snapshot.git_status.staged||snapshot.git_status.untracked||snapshot.git_status.conflicts)?"Modifications":"Propre"],["Dernier commit",snapshot.git_status.commit?.slice(0,12)||"—"],["Horodatage",commitTime(snapshot.git_status.commit_time)],["Tag",snapshot.git_status.commit_tags?.join(", ")||"—"],["Suivis",snapshot.git_status.tracked],["Modifiés",snapshot.git_status.modified],["Indexés",snapshot.git_status.staged],["Ignorés",snapshot.git_status.ignored],["Non suivis",snapshot.git_status.untracked],["Conflits",snapshot.git_status.conflicts],["Objets libres",snapshot.git_status.object_stats?.["count"]??"—"],["Taille des objets libres",objectSize(snapshot.git_status.object_stats?.["size"])],["Objets compactés",snapshot.git_status.object_stats?.["in-pack"]??"—"],["Packs",snapshot.git_status.object_stats?.["packs"]??"—"],["Taille des packs",objectSize(snapshot.git_status.object_stats?.["size-pack"])],["Objets à nettoyer",snapshot.git_status.object_stats?.["prune-packable"]??"—"],["Fichiers inutiles",snapshot.git_status.object_stats?.["garbage"]??"—"],["Taille des fichiers inutiles",objectSize(snapshot.git_status.object_stats?.["size-garbage"])]].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{label==="Tag"&&snapshot?.git_status?.commit?(snapshot.git_status.commit_tags?.length?<>{snapshot.git_status.commit_tags.map((name,index)=><span key={name}>{index>0&&", "}<GitTagEditor projectId={project.id} name={name}/></span>)}</>:<GitTagEditor projectId={project.id} name="" commit={snapshot.git_status.commit} defaultTag={values.PROJECT_VERSION||''}/>):label==="Dernier commit"&&snapshot?.git_status?.commit?<span className="git-commit-inline"><GitCommitOverview projectId={project.id} commit={snapshot.git_status.commit}/><GitCommitRemove projectId={project.id} commit={snapshot.git_status.commit}/></span>:label==="État"&&value==="Modifications"?<GitChangesOverview projectId={project.id}/>:label==="Modifiés"&&typeof value==="number"?<span className="git-clean-value"><GitChangesOverview projectId={project.id} count={value}/>{value>0&&<GitStageModified projectId={project.id}/>}</span>:typeof value==="number"&&({"Suivis":"tracked","Indexés":"staged","Ignorés":"ignored","Non suivis":"untracked","Conflits":"conflicts"} as Record<string,string>)[String(label)]?<GitFilesOverview projectId={project.id} label={String(label)} kind={({"Suivis":"tracked","Indexés":"staged","Ignorés":"ignored","Non suivis":"untracked","Conflits":"conflicts"} as Record<string,string>)[String(label)]} count={value}/>:label==="Objets à nettoyer"&&typeof value==="number"?<span className="git-clean-value"><span>{value}</span>{value>0&&<button type="button" className="forge-edit" aria-label="Nettoyer les objets Git déjà compactés" title="Nettoyer les objets Git déjà compactés" disabled={gitCleanBusy} onClick={()=>void cleanGit()}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M4 7h16M10 4h4M6 7l1 13h10l1-13M10 11v5M14 11v5"/></svg></button>}</span>:value??"—"}</dd></div>)}</dl>}{snapshot?.git_status?.available===false&&<p role="status">État Git indisponible</p>}</div></article>{forges.map(([key,label])=>{
    const configuredUrl=forgeRepositoryUrl(values,key)
    const activation=(snapshot as (typeof snapshot&{forge_activation?:Record<string,boolean>}))?.forge_activation
    const active=activation?.[key]??(values[`REMOTE_${key}_ENABLED`]!=='0'&&snapshot?.forge_auth?.[key]===true)
    const repositoryUrl=active?configuredUrl:null
    const repository=active?snapshot?.forge_repositories?.[key]:undefined
    const repositoryStatus=(repository as (typeof repository&{repository_status?:RepositoryStatus}))?.repository_status
    const metadata=(suffix:string)=>{
      const value=values[`REMOTE_${key}_${suffix}`]
      if(!value)return null
      return <div key={suffix}><dt>{forgeLabels[suffix]}</dt><dd>{suffix==='BASE_URL'&&repositoryUrl?<a href={value} target="_blank" rel="noreferrer">{value}</a>:value}</dd></div>
    }
    return <article className={`agent-card forge-card forge-card-${key.toLowerCase()}${active?'':' forge-card-disabled'}`} key={key}>
      <div className="forge-heading">
        <div className="forge-heading-main">
          <h2><svg className={'forge-logo forge-logo-'+key.toLowerCase()} viewBox="0 0 24 24" aria-hidden="true"><path d={forgeIcons[key]}/></svg>{repositoryUrl?<a href={repositoryUrl} target="_blank" rel="noreferrer">{label}</a>:label}</h2>
          {repositoryUrl&&<>
            <span className="agent-title-separator" aria-hidden="true">|</span>
            <ForgeAuthOverview projectId={project.id} forge={key} label={label} state={snapshot?.forge_auth?.[key]}/>
            <span className="forge-actions">
              <ForgeRefresh projectId={project.id} forge={key} label={label} ready={forgeRefreshReady===project.id} shared={snapshot?.forge_refresh?.[key]} onError={setError}/>
              <ForgePush projectId={project.id} forge={key} label={label}/>
              <ForgeSync projectId={project.id} forge={key} label={label}/>
              <PublishForgeArtifacts key={project.id} state={published} forge={key} label={label} values={values}/>
            </span>
          </>}
        </div>
        <ForgeEditor projectId={project.id} forge={key} label={label} metadataRevision={snapshot?.revision||0}/>
      </div>
      <div className="forge-card-content">
        {!active&&<p className="forge-disabled-state" role="status">{configuredUrl?'0 · Désactivée':'0 · Non configurée'}</p>}
        <dl>
          {metadata('BASE_URL')}
          {metadata('OWNER')}
          {repositoryUrl&&<div><dt>Commits</dt><dd>{repository?.commit_count??'—'}</dd></div>}
          {metadata('BRANCH')}
          {repositoryUrl&&<>
            <div><dt>Dépôt distant</dt><dd>{repositoryLabels[repositoryStatus?.state??'unknown']}</dd></div>
            <div><dt>Comparaison</dt><dd><ForgeComparisonOverview projectId={project.id} forge={key} comparison={snapshot?.forge_comparisons?.[key]} local={snapshot?.git_status?.available?snapshot.git_status.commit:undefined} remote={repository?.available?repository.commit:undefined}/></dd></div>
            <div><dt>Dernier commit</dt><dd>{repository?.commit?<GitCommitOverview projectId={project.id} forge={key} commit={repository.commit}/>:'—'}</dd></div>
            <div><dt>Horodatage</dt><dd>{commitTime(repository?.commit_time||undefined)}</dd></div>
            <div><dt>Tag</dt><dd>{forgeTagLabel(repository)}</dd></div>
            <PublishedArtifactRows state={published} forge={key} values={values}/>
          </>}
          {metadata('REPOSITORY')}
          {metadata('NAME')}
          {repositoryUrl&&<div><dt>Taille du dépôt</dt><dd>{objectSize(repository?.repository_size??undefined)}</dd></div>}
        </dl>
        {repositoryUrl&&!repositoryStatus&&repository?.available===false&&<p role="status">État distant indisponible · dernières valeurs connues</p>}
        {repositoryUrl&&repositoryStatus?.state==='unknown'&&<p role="status">Vérifier le namespace, le jeton et ses droits.</p>}
        {repositoryStatus?.creation==='COMPLETE'&&<p role="status">Dépôt créé par CAB.</p>}
        {repositoryStatus?.creation==='REJECTED'&&<p role="status">Création refusée. Vérifier le namespace, les droits et la visibilité.</p>}
        {repositoryStatus?.creation==='UNKNOWN'&&<p role="status">Création à vérifier depuis la synchronisation.</p>}
      </div>
    </article>
  })}</div></section>
}
