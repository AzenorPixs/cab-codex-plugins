import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {useState,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {api} from './api'
import {Confirmation,Dialog,Receipts,RepositoryDetails,RepositoryLogo,endpoint,message,
  type Action,type Catalog,type Package} from './DevOpsAptPackages'
import {LicenseOverview} from './Templates'
import {DatabaseEditButton,DatabaseInstanceLink,InstanceEditor,useDatabaseInstances,type Instance} from './DevOpsDatabaseDetails'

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
  variants:Variant[];catalog:Catalog;instance?:Instance;instances:Instance[];groupSize:number;packageActions:boolean
}){
  const first=variants[0]
  const {major,local_source:localSource,binary,observed,supported}=first.postgresql
  const local=first.local
  const title='PostgreSQL '+major+(instance&&groupSize>1?' · '+instance.name:'')
  const titleId='pg-title-'+major+(instance?'-'+instance.name:'')
  const [editing,setEditing]=useState(false)
  const [preferred,setPreferred]=useState<Family>('debian')
  const [dialog,setDialog]=useState<{target:string;action?:Action}|null>(null)
  const [showRepository,setShowRepository]=useState(false)
  const [showLicence,setShowLicence]=useState(false)
  const client=useQueryClient()
  const variant=variants.find(row=>row.postgresql.source===(local?localSource:preferred))??first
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
  const hasSwitch=variants.length>1
  const alternate=variants.find(row=>row.id!==variant.id)
  const changeSource=(next:Variant)=>{
    if(!local) setPreferred(next.postgresql.source)
    else setDialog({target:next.id})
  }
  const installAction=variant.actions.includes('install')?'install':'prepare-source'
  const protectedClusters=first.postgresql.protected_clusters
  const protectedInstance=instance&&(protectedClusters?.includes(instance.name)??instance.protected)
  const protectedPackage=protectedClusters?protectedClusters.length>0:instances.some(cluster=>cluster.major===major&&cluster.protected)
  const canToggle=!protectedPackage&&(local?variant.actions.includes('uninstall'):variant.actions.includes(installAction))
  const unknown=Boolean(local&&!localSource)
  const titleContent=<span style={local?{background:'color-mix(in srgb,var(--accent-text) 18%,var(--surface))',
    color:'var(--accent-text)',borderRadius:4,paddingInline:5}:undefined}>{title}</span>
  return <article className={'agent-card forge-card devops-system-card'+(local?'':' forge-card-disabled')}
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
        {(packageActions||protectedInstance)&&<button type="button" className="forge-activation-switch" role="switch" aria-checked={Boolean(local||protectedPackage)}
          aria-label={title+' installé'} disabled={blocked||!canToggle}
          onClick={()=>setDialog({target:variant.id,action:local?'uninstall':installAction})}><span>0</span><span>1</span></button>}
        {packageActions&&hasSwitch&&<button type="button" className="forge-activation-switch" role="switch"
          aria-checked={variant.postgresql.source==='pgdg'} aria-label="Source PostgreSQL 17 · Debian ou PGDG"
          aria-describedby={unknown?'pg-source-unknown':undefined} disabled={blocked||!alternate||unknown}
          style={{gridTemplateColumns:'repeat(2,minmax(3.75rem,auto))'}}
          onClick={()=>{if(alternate) changeSource(alternate)}}><span>Debian</span><span>PGDG</span></button>}
        <DatabaseEditButton label={'Éditer l’instance '+title}
          disabled={!instance||(!instance.protected&&(!catalog.admin||!instance.settings))}
          open={()=>setEditing(true)}/>
      </div>
    </div>
    {packageActions&&unknown&&<p id={major==='17'?'pg-source-unknown':undefined} role="status">Provenance locale indéterminée</p>}
    {refresh.isError&&<p role="alert">{message(refresh.error)}</p>}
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
        <Field label="Instance(s)">{instance
          ?<DatabaseInstanceLink instance={instance} instances={instances} className="text-button" style={cardLinkStyle}/>
          :'—'}</Field>
      </dl>
    </div>
    {editing&&instance&&<InstanceEditor instance={instance} close={()=>setEditing(false)}/>}
    {showLicence&&<LicenseOverview name="PostgreSQL" onClose={()=>setShowLicence(false)}/>}
    {showRepository&&repository&&<Dialog title={repository.name} close={()=>setShowRepository(false)}>
      <RepositoryDetails repository={repository}/>
    </Dialog>}
    {dialog&&target&&<Dialog title={title+' · '+familyName[target.postgresql.source]} close={()=>setDialog(null)}>
      {dialog.action!=='uninstall'&&<>
        <p>Source sélectionnée · {target.repository_name??familyName[target.postgresql.source]}</p>
        <p>Version disponible · {target.candidate??'Index en attente'}</p>
        {Object.entries(target.postgresql.checked_links).map(([name,value])=>
          <p key={name}>psql · {name} · {value.local??'—'} → {value.candidate??'—'}</p>)}
      </>}
      <Receipts items={target.operations}/>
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
  if(query.isPending||instances.isPending) return <p role="status">Lecture des instances PostgreSQL…</p>
  if(query.isError) return <p role="alert">Impossible de lire le catalogue APT.</p>
  const variants=new Map<string,Variant[]>()
  for(const entry of query.data.packages.filter(isVariant)){
    const major=entry.postgresql.major
    variants.set(major,[...(variants.get(major)??[]),entry])
  }
  return <>
    {query.data.error&&<p role="alert">{message(query.data.error)}</p>}
    {instances.isError&&<p role="alert">Inventaire des instances indisponible.</p>}
    {variants.size===0&&<p>Aucune version PostgreSQL disponible.</p>}
    <div className="agent-administration-grid">
      {[...variants.keys()].sort(compareMajors).flatMap(major=>{
        const group=(instances.data??[]).filter(instance=>instance.major===major)
        const clusters=group.length?group:[undefined]
        return clusters.map((instance,index)=><Card key={instance?.id??major}
          variants={variants.get(major)??[]} catalog={query.data} instance={instance} instances={instances.data??[]}
          groupSize={group.length} packageActions={index===0}/>)
      })}
    </div>
  </>
}
