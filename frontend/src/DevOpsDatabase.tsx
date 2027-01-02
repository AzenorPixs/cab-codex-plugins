import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {useEffect,useState,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {api,ApiError} from './api'
import {Confirmation,Dialog,Receipts,RepositoryDetails,RepositoryLogo,endpoint,message,
  type Action,type Catalog,type Package} from './DevOpsAptPackages'
import {LicenseOverview} from './Templates'
import {DatabaseEditButton,DatabaseInstanceLink,InstanceEditor,diagnostic,instanceUrl,instancesEndpoint,
  useDatabaseInstances,type Instance} from './DevOpsDatabaseDetails'

type Variant=Package & {id:string;postgresql:NonNullable<Package['postgresql']> & {protected_clusters?:string[]}}
type Family=Variant['postgresql']['source']
const familyName:Record<Family,string>={debian:'Debian',pgdg:'PGDG'}
const refreshIcon='M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5'
const fieldLinkStyle={color:'var(--accent-text)'}
const cardLinkStyle={...fieldLinkStyle,fontSize:'calc(17px * var(--font-scale))'}
function Field({label,children}:{label:string;children:ReactNode}){
  return <div style={{gridTemplateColumns:'min(8ch,30%) minmax(0,1fr)'}}>
    <dt>{label}</dt><dd style={{overflowWrap:'anywhere',minInlineSize:0}}>{children}</dd>
  </div>
}
function isVariant(row:Package):row is Variant{
  return Boolean(row.postgresql&&typeof row.id==='string'&&typeof row.postgresql.major==='string'&&
    Object.hasOwn(familyName,row.postgresql.source)&&Array.isArray(row.postgresql.clusters))
}
function compareMajors(a:string,b:string){
  return a.localeCompare(b,'fr',{numeric:true})
}
function Card({variants,catalog,instance,instances,groupSize,packageActions}:{
  variants:Variant[];catalog:Catalog;instance:Instance;instances:Instance[];groupSize:number;packageActions:boolean
}){
  const first=variants[0]
  const {major,local_source:localSource,binary,observed,supported}=first.postgresql
  const local=first.local
  const title='PostgreSQL '+major+(groupSize>1?' · '+instance.name:'')
  const titleId='pg-title-'+major+'-'+instance.name
  const [editing,setEditing]=useState(false)
  const [showProtection,setShowProtection]=useState(false)
  const [dialog,setDialog]=useState<{target:string;action?:Action}|null>(null)
  const [showRepository,setShowRepository]=useState(false)
  const [showLicence,setShowLicence]=useState(false)
  const client=useQueryClient()
  const currentSource=variants.find(row=>row.postgresql.source===localSource)
  const variant=currentSource??first
  const online=instance.status.startsWith('online')
  const service=useMutation({
    mutationFn:()=>api(instanceUrl(instance.major,instance.name)+'/service',{active:!online}),
    onSettled:()=>client.invalidateQueries({queryKey:[instancesEndpoint]}),
  })
  const repository=catalog.repositories.find(row=>row.id===variant.repository)
  const target=variants.find(row=>row.id===dialog?.target)
  const selectedAction=dialog?.action&&target?.actions.includes(dialog.action)?dialog.action:target?.actions.find(
    action=>action==='prepare-source'||action==='install'||action==='switch-source'||action==='downgrade-source')
  const refresh=useMutation({
    mutationFn:()=>api('devops/apt-actions/postgresql/'+encodeURIComponent(variant.id)+'/operations',{
      action:'refresh-package',confirmed:true,request_id:crypto.randomUUID(),
    }),
    onSuccess:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const currentReceipt=variant.operations[0]
  const refreshing=refresh.isPending||(currentReceipt?.action==='refresh-package'&&
    ['pending','running'].includes(currentReceipt.state))
  const blocked=!catalog.admin||catalog.busy||!observed
  const protectedInstance=instance.protected||Boolean(first.postgresql.protected_clusters?.includes(instance.name))
  const protectedPackage=Boolean(first.postgresql.protected_clusters?.length)||
    instances.some(cluster=>cluster.major===major&&cluster.protected)
  const unknown=Boolean(local&&!localSource)
  const sources=variants.length>1?{
    options:variants.map(row=>({id:row.id,label:row.repository_name??familyName[row.postgresql.source]})),
    current:currentSource?.id??'',
    disabled:blocked||protectedPackage||unknown,
    select:(id:string)=>{setEditing(false);setDialog({target:id})},
  }:undefined
  const titleContent=<span style={local?{background:'color-mix(in srgb,var(--accent-text) 18%,var(--surface))',
    color:'var(--accent-text)',borderRadius:4,paddingInline:5}:undefined}>{title}</span>
  return <article className="agent-card forge-card devops-system-card"
    aria-labelledby={titleId}
    style={variant.outdated?{borderColor:'var(--accent-text)',background:'color-mix(in srgb,var(--accent-text) 12%,var(--surface))'}:undefined}>
    <div className="forge-heading" style={{flexWrap:'wrap'}}>
      <div className="forge-heading-main">
        <h2 id={titleId} style={{display:'inline-flex',alignItems:'center',gap:10}}>
          <a href={'https://www.postgresql.org/docs/'+major+'/'} target="_blank" rel="noreferrer"
            aria-label={'Documentation PostgreSQL '+major}><RepositoryLogo name="PostgreSQL"/></a>
          {titleContent}
        </h2>
        {!supported&&<span className="muted">Fin de support</span>}
        {packageActions&&variant.outdated&&<button type="button" className="cab-update-control"
          disabled={blocked||!variant.actions.includes('update')}
          onClick={()=>setDialog({target:variant.id,action:'update'})}>Mise à jour</button>}
      </div>
      <div className="catalog-provider-actions">
        {packageActions&&local&&<button type="button" className={'forge-edit git-refresh'+(refreshing?' is-loading':'')}
          disabled={blocked||refreshing||!variant.actions.includes('refresh-package')}
          title={'Actualiser '+title} aria-label={'Actualiser '+title} aria-busy={refreshing}
          onClick={()=>refresh.mutate()}><ActionIcon path={refreshIcon}/></button>}
        <button type="button" className="forge-activation-switch" role="switch" aria-checked={online}
          aria-label={'Service PostgreSQL '+major+' · '+instance.name}
          disabled={!protectedInstance&&(!catalog.admin||catalog.busy||service.isPending)}
          onClick={()=>protectedInstance?setShowProtection(true):service.mutate()}><span>0</span><span>1</span></button>
        <DatabaseEditButton label={'Éditer l’instance '+title}
          disabled={!protectedInstance&&(!catalog.admin||!instance.settings)}
          open={()=>setEditing(true)}/>
      </div>
    </div>
    {packageActions&&unknown&&<p id={major==='17'?'pg-source-unknown':undefined} role="status">Provenance locale indéterminée</p>}
    {refresh.isError&&<p role="alert">{message(refresh.error)}</p>}
    {service.isError&&<p role="alert">{diagnostic(service.error)}</p>}
    {currentReceipt?.error&&<p role="status">{message(currentReceipt.error)}</p>}
    <div className="forge-card-content">
      <dl className="project-configuration-values">
        <Field label="Type"><Link className="text-button" style={fieldLinkStyle} to="/devops/system/packages/apt">APT</Link></Field>
        <Field label="Paquet">{variant.package}</Field>
        <Field label="Source">{repository?<button type="button" className="text-button"
          onClick={()=>setShowRepository(true)}>{repository.name}</button>:familyName[variant.postgresql.source]}</Field>
        <Field label="Binaire"><code style={{display:'block',whiteSpace:'nowrap',overflowX:'auto'}}>{binary}</code></Field>
        <Field label="Version">{local??variant.candidate??'—'}</Field>
        <Field label="Licence"><button type="button" className="text-button" style={cardLinkStyle}
          onClick={()=>setShowLicence(true)}>PostgreSQL</button></Field>
        <Field label="Instance(s)"><DatabaseInstanceLink instance={instance} instances={instances}
          className="text-button" style={cardLinkStyle}/></Field>
      </dl>
    </div>
    {editing&&<InstanceEditor instance={{...instance,protected:protectedInstance}}
      sources={sources} close={()=>setEditing(false)}/>}
    {showProtection&&<Dialog title="Instance PostgreSQL protégée" close={()=>setShowProtection(false)}>
      <p>L’instance {instance.name} héberge la base applicative de CAB.
        Son service et sa source APT sont protégés pour garder CAB disponible.</p>
    </Dialog>}
    {showLicence&&<LicenseOverview name="PostgreSQL" onClose={()=>setShowLicence(false)}/>}
    {showRepository&&repository&&<Dialog title={repository.name} close={()=>setShowRepository(false)}>
      <RepositoryDetails repository={repository}/>
    </Dialog>}
    {dialog&&target&&<Dialog title={title+' · '+familyName[target.postgresql.source]} close={()=>setDialog(null)}>
      <>
        <p>Source sélectionnée · {target.repository_name??familyName[target.postgresql.source]}</p>
        <p>Version disponible · {target.candidate??'Index en attente'}</p>
        {Object.entries(target.postgresql.checked_links).map(([name,value])=>
          <p key={name}>psql · {name} · {value.local??'—'} → {value.candidate??'—'}</p>)}
      </>
      <Receipts items={target.operations.filter(operation=>String(operation.action)!=='create-instance')}/>
      {selectedAction&&catalog.admin&&<Confirmation key={target.id+selectedAction}
        busy={catalog.busy} selection={{kind:'postgresql',name:target.id,action:selectedAction}}/>}
    </Dialog>}
  </article>
}
const instanceTabs=[
  {id:'docker',label:'Docker'},
  {id:'mariadb',label:'MariaDB'},
  {id:'postgresql',label:'PostgreSQL'},
] as const

export function DevOpsDatabase(){
  const [selected,setSelected]=useState<(typeof instanceTabs)[number]['id']>('postgresql')
  return <>
    <nav className="table-tabs apt-catalog-tabs" role="tablist" aria-label="Catégories d’instances">
      {instanceTabs.map(({id,label},index)=><button key={id} type="button" role="tab" id={'instance-tab-'+id}
        aria-controls={'instance-panel-'+id} aria-selected={selected===id} tabIndex={selected===id?0:-1}
        onClick={()=>setSelected(id)} onKeyDown={event=>{
          const last=instanceTabs.length-1
          let targetIndex:number
          switch(event.key){
            case 'Home': targetIndex=0; break
            case 'End': targetIndex=last; break
            case 'ArrowLeft': targetIndex=index===0?last:index-1; break
            case 'ArrowRight': targetIndex=index===last?0:index+1; break
            default: return
          }
          event.preventDefault()
          const target=instanceTabs[targetIndex].id
          setSelected(target)
          document.getElementById('instance-tab-'+target)?.focus()
        }}>{label}</button>)}
    </nav>
    {instanceTabs.map(({id})=><section key={id} role="tabpanel" id={'instance-panel-'+id}
      aria-labelledby={'instance-tab-'+id} tabIndex={0} hidden={selected!==id}>
      {id==='postgresql'?<PostgreSQLInstances/>:<p>Inventaire non disponible</p>}
    </section>)}
  </>
}

function PostgreSQLInstances(){
  const query=useQuery({queryKey:[endpoint],queryFn:async()=>{
    const result=await api<Catalog>(endpoint)
    if(!result||!Array.isArray(result.packages)||!Array.isArray(result.repositories)||typeof result.admin!=='boolean'){
      throw new Error('Catalogue APT invalide')
    }
    return result
  },refetchInterval:5000})
  const instances=useDatabaseInstances()
  const [adding,setAdding]=useState(false)
  if(query.isPending||instances.isPending) return <p role="status">Lecture des instances PostgreSQL…</p>
  if(query.isError) return <p role="alert">Impossible de lire le catalogue APT.</p>
  const variants=new Map<string,Variant[]>()
  for(const entry of query.data.packages.filter(isVariant)){
    const major=entry.postgresql.major
    variants.set(major,[...(variants.get(major)??[]),entry])
  }
  const inventory=instances.data??[]
  const groups=[...variants.keys()].sort(compareMajors).map(major=>({
    variants:variants.get(major)??[],clusters:inventory.filter(instance=>instance.major===major),
  }))
  return <>
    {query.data.admin&&<div style={{display:'flex',justifyContent:'flex-end',marginBlockEnd:12}}>
      <button type="button" onClick={()=>setAdding(true)}>Ajouter une instance de base de donnée</button>
    </div>}
    {query.data.error&&<p role="alert">{message(query.data.error)}</p>}
    {instances.isError&&<p role="alert">Inventaire des instances indisponible.</p>}
    {!instances.isError&&groups.every(group=>!group.clusters.length)&&<p>Aucune instance PostgreSQL installée.</p>}
    <div className="agents-grid project-forges">
      {groups.flatMap(({variants:available,clusters})=>clusters.map((instance,index)=>
        <Card key={instance.id} variants={available} catalog={query.data} instance={instance}
          instances={inventory} groupSize={clusters.length} packageActions={index===0}/>))}
    </div>
    {adding&&<AddInstance catalog={query.data} variants={variants} close={()=>setAdding(false)}/>}
  </>
}

type CreationPlan={digest:string;plan:{
  server_package:string;links:string[];instance:{name:string;server:string;port:number}
  packages:{changes:{action:string;package:string;version:string|null}[]}|null
  preparation:{activation:unknown}
}}
type CreationReceipt={id:string;state:string;error:string|null}

function createDiagnostic(error:unknown){
  const code=error instanceof ApiError?error.code:typeof error==='string'?error:''
  return code.startsWith('database-instance-')?diagnostic(new Error(code)):message(error)
}

function AddInstance({catalog,variants,close}:{
  catalog:Catalog;variants:Map<string,Variant[]>;close:()=>void
}){
  const [major,setMajor]=useState('17')
  const [selected,setSelected]=useState('')
  const [name,setName]=useState('')
  const [server,setServer]=useState('127.0.0.1')
  const [port,setPort]=useState<string>()
  const [requestId,setRequestId]=useState('')
  const client=useQueryClient()
  const defaults=useQuery({queryKey:[instancesEndpoint,'defaults'],
    queryFn:()=>api<{server:string;port:number}>(instancesEndpoint+'/defaults')})
  const choices=variants.get(major)??[]
  const target=choices.find(row=>row.id===selected)??choices.find(row=>row.postgresql.source===row.postgresql.local_source)??choices[0]
  const path='devops/apt-actions/postgresql/'+encodeURIComponent(target?.id??'')
  const fields={name,server,port:Number(port??defaults.data?.port)}
  const preview=useMutation({
    mutationFn:()=>api<CreationPlan>(path+'/plan',{action:'create-instance',instance:fields}),
    onSuccess:()=>setRequestId(crypto.randomUUID()),
  })
  const addition=useMutation({
    mutationFn:()=>api<CreationReceipt>(path+'/operations',{action:'create-instance',instance:fields,
      confirmed:true,digest:preview.data?.digest,request_id:requestId}),
    onSettled:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const receipt=target?.operations.find(operation=>operation.id===requestId)??addition.data
  const completed=receipt?.state==='completed'
  useEffect(()=>{
    if(completed)void client.invalidateQueries({queryKey:[instancesEndpoint]})
  },[client,completed])
  const plan=preview.data?.plan
  const locked=Boolean(plan)||preview.isPending||addition.isPending
  return <Dialog title="Ajouter une instance de base de donnée" close={close} saving={addition.isPending}>
    <form onSubmit={event=>{event.preventDefault();if(!locked&&target&&!catalog.busy)preview.mutate()}}>
      <label>Instance<select value={major} disabled={locked} onChange={event=>{setMajor(event.target.value);setSelected('')}}>
        {['16','17','18','19'].map(version=><option key={version} value={version}>PostgreSQL {version}</option>)}
      </select></label>
      <label>Type<select value="APT" disabled={locked} onChange={()=>{}}><option value="APT">APT</option></select></label>
      <label>Paquet<input readOnly value={target?.package??'postgresql-'+major}/></label>
      {choices.length>1
        ?<label>Source<select value={target?.id??''} disabled={locked} onChange={event=>setSelected(event.target.value)}>
          {choices.map(row=><option key={row.id} value={row.id}>{row.repository_name??familyName[row.postgresql.source]}</option>)}
        </select></label>
        :<label>Source<input readOnly value={target?(target.repository_name??familyName[target.postgresql.source]):'Indisponible'}/></label>}
      <label>Nom<input required maxLength={63} pattern="[A-Za-z0-9_][A-Za-z0-9_.]*" value={name}
        disabled={locked} onChange={event=>setName(event.target.value)}/></label>
      <label>Serveur<input required value={server} disabled={locked} onChange={event=>setServer(event.target.value)}/></label>
      <label>Port<input required type="number" min={1} max={65535} value={port??defaults.data?.port??''}
        disabled={locked} onChange={event=>setPort(event.target.value)}/></label>
      {defaults.isError&&port===undefined&&<p role="alert">{createDiagnostic(defaults.error)}</p>}
      {!target&&<p role="status">Aucune source APT disponible pour cette majeure.</p>}
      {!plan&&<button type="submit" disabled={!target||catalog.busy||preview.isPending}>Préparer l’ajout</button>}
    </form>
    {preview.isError&&<p role="alert">{createDiagnostic(preview.error)}</p>}
    {plan&&<section aria-label="Plan d’ajout de l’instance">
      <p>Paquet {plan.server_package}{plan.links.length?' · Liés '+plan.links.join(', '):''}</p>
      {Boolean(plan.preparation.activation)&&<p>Le dépôt sera activé et ses index signés seront actualisés.</p>}
      {!!plan.packages?.changes.length&&<ul>{plan.packages.changes.map(change=>
        <li key={change.package}>{change.package} {change.version}</li>)}</ul>}
      {!receipt&&<>
        <button type="button" disabled={catalog.busy||addition.isPending} onClick={()=>addition.mutate()}>Confirmer l’ajout</button>
        <button type="button" disabled={addition.isPending} onClick={()=>{addition.reset();preview.reset()}}>Modifier</button>
      </>}
      {receipt&&<p role="status">{completed?'Instance créée et démarrée.':
        receipt.state==='failed'?'Ajout en échec.':
        receipt.state==='unknown'?'Effet à vérifier.':'Installation et création en cours.'} Reçu {receipt.id}</p>}
      {receipt?.error&&<p role="alert">{createDiagnostic(receipt.error)}</p>}
      {addition.isError&&<p role="alert">{createDiagnostic(addition.error)}</p>}
    </section>}
  </Dialog>
}
