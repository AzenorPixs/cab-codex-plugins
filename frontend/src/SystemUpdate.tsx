import {newRequestId} from './requestId'
import {useEffect,useLayoutEffect,useRef,useState,type ReactNode,type RefObject} from 'react'
import {createPortal} from 'react-dom'
import {Link} from '@tanstack/react-router'
import {ActionIcon} from './Actions'
import {ArtifactLogo} from './ProjectConfiguration'
import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {api} from './api'
import {useCabVersion} from './CabVersion'
import {DeveloperModeToggle} from './Appearance'
import {version as buildVersion} from '../package.json'

type UpdateState={request_id:string;state:string;version?:string;error?:string;package_state?:string;connectors?:{agent:string;uid:number;state:string;loaded_version:string|null;catalog_version:string|null;reason:string}[]}
type Availability={current_version:string;latest_version:string|null;update_available:boolean;checked_at:string|null;next_check_at:string|null;error:string|null}

function useSystemUpdate(){
  const client=useQueryClient()
  const available=useQuery({queryKey:['update-availability'],queryFn:()=>api<Availability>('updates/availability'),refetchInterval:5000})
  const request=useQuery({queryKey:['system-update-request'],queryFn:async()=>sessionStorage.getItem('cab-system-update')||'',initialData:()=>sessionStorage.getItem('cab-system-update')||'',enabled:false})
  const requestId=request.data||''
  const start=useMutation({mutationFn:(data:{request_id:string;version:string})=>api<UpdateState>('command',{name:'system.update',data}),onSuccess:value=>client.setQueryData(['system-update',value.request_id],value),onError:error=>{if(['Connectez-vous à votre compte CAB.','actor-authorization-required','update-already-active','update-version-invalid','update-admission-conflict'].includes(error.message)){sessionStorage.removeItem('cab-system-update');client.setQueryData(['system-update-request'],'')}}})
  const update=useQuery({queryKey:['system-update',requestId],queryFn:()=>api<UpdateState>('command',{name:'system.update.status',data:{request_id:requestId}}),enabled:!!requestId,refetchInterval:query=>['OK','FAILED','UNKNOWN'].includes(query.state.data?.state||'')?false:2000})
  const state=update.data?.state;const pending=!!requestId&&!['OK','FAILED'].includes(state||'')
  useEffect(()=>{
    if(state==='OK'){
      sessionStorage.removeItem('cab-system-update');client.invalidateQueries({queryKey:['update-availability']})
      const shown=buildVersion
      if(shown&&update.data?.version&&shown!==update.data.version)location.reload()
    }
  },[state,update.data?.version,client])
  function begin(version=available.data?.latest_version||''){const id='web-update-'+newRequestId();sessionStorage.setItem('cab-system-update',id);client.setQueryData(['system-update-request'],id);start.mutate({request_id:id,version})}
  return {available,update,start,pending,state,begin}
}

export function HomeVersionCheck(){
  const client=useQueryClient()
  useEffect(()=>{api('command',{name:'system.update.check',data:{}}).then(()=>client.invalidateQueries({queryKey:['update-availability']})).catch(()=>{/* Le contrôle ne bloque pas le rendu ni la navigation. */})},[client])
  return null
}


const catalogUrl='devops/package-updates'
const engines=['apt','github','flatpak'] as const
type Engine=typeof engines[number]
const engineName={apt:'APT',github:'GitHub',flatpak:'Flatpak'} as const
type Refresh={state:'idle'|'pending'|'completed'|'failed';attempted_at:string|null;next_at:string|null}
type CatalogStatus={admin:boolean;counts:Record<Engine,number>;refresh:Record<Engine,Refresh>}
type PackageUpdate={id:string;name:string;local:string;target:string;local_commit?:string;target_commit?:string}
type CatalogPlan={digest:string;updates:PackageUpdate[];changes:{action:string;package:string;version:string|null}[]}
type Batch={id:string;results:{id:string;state:string;error?:string|null}[]}
const updateIcon='M12 15V3m-5 5 5-5 5 5M4 16v5h16v-5'
const refreshIcon='M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5'
const batchStates:Record<string,string>={
  pending:'En attente',running:'En cours',completed:'Terminé',failed:'Échec',
  unknown:'Effet à vérifier',downloading:'Téléchargement',verifying:'Vérification',installing:'Installation',
}
const activeBatchStates=['pending','running','downloading','verifying','installing']

function useCatalogStatus(){
  return useQuery({
    queryKey:[catalogUrl],
    queryFn:async()=>{
      const data=await api<CatalogStatus>(catalogUrl)
      if(typeof data?.admin!=='boolean'||!engines.every(engine=>
        Number.isSafeInteger(data.counts?.[engine])&&typeof data.refresh?.[engine]?.state==='string')){
        throw new Error('Disponibilité des catalogues invalide.')
      }
      return data
    },
    refetchInterval:5000,retry:false,
  })
}

function UpdateOverview({title,close,children,busy=false}:{
  title:string;close:()=>void;children:ReactNode;busy?:boolean
}){
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{
    const node=dialog.current
    node?.showModal()
    return ()=>node?.close()
  },[])
  return <dialog ref={dialog} className="lifecycle-dialog package-update-overview" aria-label={title}
    onCancel={event=>{event.preventDefault();if(!busy)close()}}>
    <h2>{title}</h2>
    {children}
    <p><button className="secondary-button" type="button" disabled={busy} onClick={close}>Fermer</button></p>
  </dialog>
}

function useCatalogBatch(engine:Engine){
  const client=useQueryClient()
  const key='cab-package-update-'+engine
  const active=useQuery({
    queryKey:[catalogUrl,engine,'receipt-id'],
    queryFn:async()=>sessionStorage.getItem(key)||'',
    initialData:()=>sessionStorage.getItem(key)||'',enabled:false,
  })
  const id=active.data||''
  const receipt=useQuery({
    queryKey:[catalogUrl,engine,'receipt',id],
    queryFn:()=>api<Batch>(catalogUrl+'/'+engine+'/operations/'+encodeURIComponent(id)),
    enabled:!!id,
    refetchInterval:query=>query.state.data?.results.some(item=>activeBatchStates.includes(item.state))?2000:false,
  })
  useEffect(()=>{
    if(receipt.data&&!receipt.data.results.some(item=>activeBatchStates.includes(item.state))){
      void client.invalidateQueries({queryKey:[catalogUrl],exact:true})
      void client.invalidateQueries({queryKey:['devops/'+engine+'-packages']})
    }
  },[client,engine,receipt.data])
  function remember(value:Batch){
    sessionStorage.setItem(key,value.id)
    client.setQueryData([catalogUrl,engine,'receipt',value.id],value)
    client.setQueryData([catalogUrl,engine,'receipt-id'],value.id)
  }
  return {receipt,remember}
}

function CatalogUpdateOverview({engine,close,resultsOnly=false}:{
  engine:Engine;close:()=>void;resultsOnly?:boolean
}){
  const {receipt,remember}=useCatalogBatch(engine)
  const [submitted,setSubmitted]=useState(false)
  const [requestId,setRequestId]=useState(newRequestId)
  const pending=receipt.data?.results.some(item=>activeBatchStates.includes(item.state))??false
  const showResults=resultsOnly||submitted||pending
  const url=catalogUrl+'/'+engine
  const preview=useQuery({
    queryKey:[catalogUrl,engine,'plan'],
    queryFn:async()=>{
      const plan=await api<CatalogPlan>(url+'/plan')
      if(typeof plan?.digest!=='string'||!Array.isArray(plan.updates)||!Array.isArray(plan.changes)){
        throw new Error('Plan de mise à jour invalide.')
      }
      return plan
    },
    enabled:!showResults,staleTime:0,refetchOnWindowFocus:false,
  })
  const submit=useMutation({
    mutationFn:(digest:string)=>api<Batch>(url+'/operations',{request_id:requestId,digest}),
    onSuccess:value=>{remember(value);setSubmitted(true)},
  })
  const plan=preview.data
  return <UpdateOverview title={'Mise à jour '+engineName[engine]} close={close} busy={submit.isPending}>
    {showResults?<>
      {receipt.isError&&<p role="alert">{receipt.error.message}</p>}
      {receipt.isPending&&<p role="status">Lecture du résultat…</p>}
      <ul className="package-update-results">{receipt.data?.results.map(item=><li key={item.id}>
        <strong>{plan?.updates.find(row=>row.id===item.id)?.name??item.id}</strong>
        <span>{batchStates[item.state]??item.state}{item.error?' · '+item.error:''}</span>
      </li>)}</ul>
    </>:<>
      {preview.isFetching&&<p role="status">Préparation du plan…</p>}
      {preview.isError&&<p role="alert">{preview.error.message}</p>}
      {plan&&!plan.updates.length&&<p>Aucune mise à jour disponible.</p>}
      {!!plan?.updates.length&&<>
        <ul className="package-update-results">{plan.updates.map(item=><li key={item.id}>
          <strong>{item.name} <small>{item.id}</small></strong>
          <span>{item.local} → {item.target}
            {item.target_commit&&<small>Révision {item.local_commit?.slice(0,12)} → {item.target_commit.slice(0,12)}</small>}
          </span>
        </li>)}</ul>
        {!!plan.changes.filter(change=>!plan.updates.some(item=>item.id===change.package)).length&&<>
          <h3>Dépendances prévues par APT</h3>
          <ul>{plan.changes.filter(change=>!plan.updates.some(item=>item.id===change.package))
            .map(change=><li key={change.package}>{change.package} · {change.version}</li>)}</ul>
        </>}
        <button type="button" disabled={submit.isPending||preview.isFetching}
          onClick={()=>submit.mutate(plan.digest)}>Confirmer la mise à jour</button>
      </>}
      {submit.isError&&<p role="alert">{submit.error.message} <button type="button" className="text-button"
        onClick={()=>{submit.reset();setRequestId(newRequestId());void preview.refetch()}}>Recharger le plan</button></p>}
    </>}
  </UpdateOverview>
}

export function PackageUpdateIndicator({open}:{open:()=>void}){
  return <button type="button" className="lifecycle-icon package-update-indicator"
    aria-label="Mise à jour disponible" title="Mise à jour disponible" onClick={open}>
    <ActionIcon path={updateIcon}/>
  </button>
}

export function PackageCatalogActions({engine,compactTarget,disabled=false,beforeRefresh,afterUpdate}:{
  engine:Engine;compactTarget?:RefObject<HTMLDivElement|null>;disabled?:boolean;beforeRefresh?:ReactNode;afterUpdate?:ReactNode
}){
  const client=useQueryClient()
  const status=useCatalogStatus()
  const {receipt}=useCatalogBatch(engine)
  const marker=useRef<HTMLSpanElement>(null)
  const [heading,setHeading]=useState<Element|null>(null)
  const [view,setView]=useState<'plan'|'receipt'>()
  const refresh=useMutation({
    mutationFn:()=>api<Refresh>(catalogUrl+'/'+engine+'/refresh',{}),
    onSuccess:value=>{
      client.setQueryData<CatalogStatus>([catalogUrl],previous=>previous&&({
        ...previous,refresh:{...previous.refresh,[engine]:value},
      }))
      void client.invalidateQueries({queryKey:[catalogUrl],exact:true})
    },
  })
  useLayoutEffect(()=>{
    setHeading(compactTarget?.current??marker.current?.previousElementSibling?.querySelector('.section-heading')??null)
  },[compactTarget])
  const refreshState=status.data?.refresh[engine]
  const refreshLabel=refreshState?.state==='pending'?'Actualisation demandée…':
    refreshState?.state==='failed'?'Actualisation incomplète. Le dernier relevé disponible est conservé.':''
  const refreshButton=<button className="secondary-button" type="button" onClick={()=>refresh.mutate()}
      aria-label={compactTarget?'Actualiser':undefined} title={compactTarget?'Actualiser':undefined}
      disabled={disabled||refresh.isPending||refreshState?.state==='pending'}>
      <ActionIcon path={refreshIcon}/>{!compactTarget&&'Actualiser'}
    </button>
  const controls=status.data?.admin&&<div className={compactTarget?'package-catalog-actions package-catalog-actions-compact':'package-catalog-actions'}
    style={afterUpdate?{flexWrap:'nowrap',whiteSpace:'nowrap'}:undefined}>
    {beforeRefresh?<span style={{display:'inline-flex',alignItems:'center',gap:'inherit'}}>
      {beforeRefresh}{refreshButton}
    </span>:refreshButton}
    <button type="button" disabled={disabled||!status.data.counts[engine]} onClick={()=>setView('plan')}
      aria-label={compactTarget?'Mise à jour':undefined} title={compactTarget?'Mise à jour':undefined}>
      <ActionIcon path={updateIcon}/>{!compactTarget&&'Mettre à jour'}
    </button>
    {afterUpdate}
  </div>
  return <>{!compactTarget&&<span ref={marker} hidden/>}
    {heading?createPortal(controls,heading):controls}
    {(refreshLabel||refresh.isError||receipt.data)&&status.data?.admin&&<div className="package-catalog-feedback">
      {refreshLabel&&<p role="status">{refreshLabel}</p>}
      {refresh.isError&&<p role="alert">{refresh.error.message}</p>}
      {receipt.data&&<button type="button" className="text-button" onClick={()=>setView('receipt')}>Résultat de la dernière mise à jour</button>}
    </div>}
    {view&&<CatalogUpdateOverview engine={engine} resultsOnly={view==='receipt'} close={()=>setView(undefined)}/>}
  </>
}

// Logos Simple Icons. Marque Flatpak © Flatpak Team, CC BY 3.0 (https://flatpak.org/press/).
const updateLogos={
  github:'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12',
  flatpak:'M12 0c-.556 0-1.111.144-1.61.432l-7.603 4.39a3.217 3.217 0 0 0-1.61 2.788v8.78c0 1.151.612 2.212 1.61 2.788l7.603 4.39a3.217 3.217 0 0 0 3.22 0l7.603-4.39a3.217 3.217 0 0 0 1.61-2.788V7.61a3.217 3.217 0 0 0-1.61-2.788L13.61.432A3.218 3.218 0 0 0 12 0Zm0 2.358c.15 0 .299.039.431.115l7.604 4.39c.132.077.24.187.315.316L12 12v9.642a.863.863 0 0 1-.431-.116l-7.604-4.39a.866.866 0 0 1-.431-.746V7.61c0-.153.041-.302.116-.43L12 12Z',
} as const

export function UpdateBadge(){
  const {available,update,start,pending,state,begin}=useSystemUpdate()

  const status=useCatalogStatus()
  const [opened,setOpened]=useState(false)
  const [engine,setEngine]=useState<Engine>()
  const cabAvailable=available.data?.update_available||pending||state==='FAILED'
  const availableEngines=engines.filter(key=>Boolean(status.data?.counts[key]))
  if(!cabAvailable&&!availableEngines.length&&!engine)return null
  const cabStatus=state==='RELOAD_REQUIRED'?'Reconnexion MCP requise':state==='RECONNECTING'?'Reconnexion MCP…':
    state==='UNKNOWN'?'Vérification requise':pending?'Mise à jour en cours…':
    state==='FAILED'?(update.data?.error||'Échec de mise à jour'):'CAB dispose d’une nouvelle version'
  return <span className="cab-update-control">
    <button type="button" onClick={()=>setOpened(true)} aria-haspopup="dialog">Mise à jour</button>
    {start.error&&<small role="alert">{start.error.message}</small>}
    {opened&&<UpdateOverview title="Mise à jour" close={()=>setOpened(false)}>
      <ul className="package-update-menu">
        {cabAvailable&&<li>
          {pending||state==='FAILED'?<Link className="package-update-option" to="/administration/update">
            <span className="package-update-wordmark" aria-hidden="true">CAB</span>
            <span><strong>Mise à jour de CAB</strong><small>{cabStatus}</small></span>
          </Link>:<button className="package-update-option secondary-button" type="button" onClick={()=>{setOpened(false);begin()}}>
            <span className="package-update-wordmark" aria-hidden="true">CAB</span>
            <span><strong>Mise à jour de CAB</strong><small>{cabStatus}</small></span>
          </button>}
        </li>}
        {availableEngines.map(key=><li key={key}><button className="package-update-option secondary-button" type="button"
          disabled={!status.data?.admin} onClick={()=>{setOpened(false);setEngine(key)}}>
          {key==='apt'?<ArtifactLogo kind="debian"/>:<svg className={'forge-logo devops-system-logo-'+key}
            viewBox="0 0 24 24" aria-hidden="true"><path d={updateLogos[key]}/></svg>}
          <span><strong>Mise à jour {engineName[key]}</strong>
            <small>Le catalogue {engineName[key]} dispose de mises à jour</small></span>
        </button></li>)}
      </ul>
    </UpdateOverview>}
    {engine&&<CatalogUpdateOverview engine={engine} close={()=>setEngine(undefined)}/>}
  </span>
}

export function SystemUpdatePage({login}:{login:ReactNode}){
  const cabVersion=useCabVersion()
  const client=useQueryClient();const access=useQuery({queryKey:['service-configuration'],queryFn:()=>api('administration/configuration')})
  const {available,update,start,pending,state,begin}=useSystemUpdate()
  const check=useMutation({mutationFn:()=>api<Availability>('command',{name:'system.update.check',data:{force:true}}),onSuccess:value=>client.setQueryData(['update-availability'],value)})
  const admitted=access.isSuccess
  useEffect(()=>{if(admitted)check.mutate()},[admitted])
  if(access.isPending)return <p role="status">Connexion à l’administration…</p>
  if(access.error)return login
  return <section className="administration system-update-page"><h1>Mise à jour de CAB</h1><DeveloperModeToggle/><div className="update-versions"><article className="agent-card"><h2>Version locale</h2><strong>{cabVersion||'Chargement…'}</strong></article><article className="agent-card"><h2>Version en ligne</h2><strong>{available.data?.latest_version||'Non vérifiée'}</strong>{available.data?.checked_at&&<p>Vérifiée le {new Date(available.data.checked_at).toLocaleString('fr-FR')}</p>}{available.data?.error&&<p role="status">GitHub est temporairement indisponible ; dernière valeur connue conservée.</p>}</article></div><p>La vérification GitHub est demandée à chaque ouverture de cette page, en arrière-plan.</p><button type="button" onClick={()=>begin('')} disabled={pending}>{pending?'Mise à jour en cours…':'Mettre à jour CAB'}</button>{pending&&<p role="status">{state||'Demande en cours'} · CAB conduit la mise à jour. Vous pouvez continuer à naviguer.</p>}{state==='RELOAD_REQUIRED'&&<p role="alert">Le paquet est installé et le service vérifié. Un ancien connecteur nécessite une reconnexion MCP depuis son client natif. Les sessions et reçus sont conservés ; ne relancez pas l’installation.</p>}{state==='RECONNECTING'&&<p role="status">Installation vérifiée. CAB attend une frontière sûre et la relecture du catalogue MCP par les clients.</p>}{update.data?.connectors&&update.data.connectors.length>0&&<section><h2>Connecteurs MCP</h2><ul>{update.data.connectors.map((item,index)=><li key={index}>{item.agent} · UID {item.uid} · {item.state} · moteur {item.loaded_version||'ancien non vérifié'} · catalogue {item.catalog_version||'à recharger'}</li>)}</ul></section>}{state==='OK'&&<p role="status">OK · Version {update.data?.version} activée et vérifiée.</p>}{state==='FAILED'&&<p role="alert">La mise à jour a échoué : {update.data?.error}</p>}{state==='UNKNOWN'&&<p role="alert">Le résultat doit être réconcilié. Aucune nouvelle installation n’est émise.</p>}{start.error&&<p role="alert">{start.error.message}</p>}{check.error&&<p role="status">La vérification n’a pas pu être demandée ; l’affichage reste disponible.</p>}</section>
}
