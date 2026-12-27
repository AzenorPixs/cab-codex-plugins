import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {useState,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {api} from './api'
import {Confirmation,Dialog,Receipts,RepositoryDetails,RepositoryLogo,endpoint,message,
  type Action,type Catalog,type Package} from './DevOpsAptPackages'
import {LicenseOverview} from './Templates'

type Variant=Package & {id:string;postgresql:NonNullable<Package['postgresql']>}
type Family=Variant['postgresql']['source']
const familyName:Record<Family,string>={debian:'Debian',pgdg:'PGDG'}
const refreshIcon='M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5'
const fieldLinkStyle={color:'var(--accent-text)'}
const measures=new Intl.NumberFormat('fr-FR',{maximumFractionDigits:1})
function sizeLabel(size:number|null){
  if(size===null) return 'Indisponible'
  const units=['o','Kio','Mio','Gio','Tio']
  const unit=Math.max(0,Math.min(units.length-1,Math.floor(Math.log(Math.max(1,size))/Math.log(1024))))
  return measures.format(size/1024**unit)+' '+units[unit]
}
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
function Card({variants,catalog}:{variants:Variant[];catalog:Catalog}){
  const first=variants[0]
  const {major,local_source:localSource,clusters,binary,observed,supported}=first.postgresql
  const local=first.local
  const title='PostgreSQL '+major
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
  const canToggle=local?variant.actions.includes('uninstall'):variant.actions.includes(installAction)
  const unknown=Boolean(local&&!localSource)
  return <article className="agent-card forge-card devops-system-card" aria-labelledby={'pg-title-'+major}
    style={variant.outdated?{borderColor:'var(--accent-text)',background:'color-mix(in srgb,var(--accent-text) 12%,var(--surface))'}:undefined}>
    <div className="forge-heading" style={{flexWrap:'wrap'}}>
      <div className="forge-heading-main">
        <h2 id={'pg-title-'+major}>
          <a href={'https://www.postgresql.org/docs/'+major+'/'} target="_blank" rel="noreferrer"
            style={{display:'inline-flex',alignItems:'center',gap:10,color:local?'var(--accent-text)':'var(--text)'}}>
            <RepositoryLogo name="PostgreSQL"/>
            <span style={local?{background:'color-mix(in srgb,var(--accent-text) 18%,var(--surface))',
              borderRadius:4,paddingInline:5}:undefined}>{title}</span>
          </a>
        </h2>
        {!supported&&<span className="muted">Fin de support</span>}
        {variant.outdated&&<button type="button" className="cab-update-control"
          disabled={blocked||!variant.actions.includes('update')}
          onClick={()=>setDialog({target:variant.id,action:'update'})}>Mise à jour</button>}
      </div>
      <div className="catalog-provider-actions">
        {local&&<button type="button" className={'forge-edit git-refresh'+(refreshing?' is-loading':'')}
          disabled={blocked||refreshing||!variant.actions.includes('refresh-package')}
          title={'Actualiser '+title} aria-label={'Actualiser '+title} aria-busy={refreshing}
          onClick={()=>refresh.mutate()}><ActionIcon path={refreshIcon}/></button>}
        <button type="button" className="forge-activation-switch" role="switch" aria-checked={Boolean(local)}
          aria-label={title+' installé'} disabled={blocked||!canToggle}
          onClick={()=>setDialog({target:variant.id,action:local?'uninstall':installAction})}><span>0</span><span>1</span></button>
        {hasSwitch&&<button type="button" className="forge-activation-switch" role="switch"
          aria-checked={variant.postgresql.source==='pgdg'} aria-label="Source PostgreSQL 17 · Debian ou PGDG"
          aria-describedby={unknown?'pg-source-unknown':undefined} disabled={blocked||!alternate||unknown}
          style={{gridTemplateColumns:'repeat(2,minmax(3.75rem,auto))'}}
          onClick={()=>{if(alternate) changeSource(alternate)}}><span>Debian</span><span>PGDG</span></button>}
      </div>
    </div>
    {unknown&&<p id={major==='17'?'pg-source-unknown':undefined} role="status">Provenance locale indéterminée</p>}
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
        <Field label="Licence"><button type="button" className="text-button" style={fieldLinkStyle}
          onClick={()=>setShowLicence(true)}>PostgreSQL</button></Field>
        <Field label="Donnée">{clusters.length?clusters.map(item=><div key={item.name}><code>{item.directory}</code></div>):'—'}</Field>
        <Field label="Taille">{clusters.length?clusters.map(item=><div key={item.name}>{sizeLabel(item.size)}</div>):'—'}</Field>
      </dl>
    </div>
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
export function DevOpsDatabase(){
  const query=useQuery({queryKey:[endpoint],queryFn:async()=>{
    const result=await api<Catalog>(endpoint)
    if(!result||!Array.isArray(result.packages)||!Array.isArray(result.repositories)||typeof result.admin!=='boolean'){
      throw new Error('Catalogue APT invalide')
    }
    return result
  },refetchInterval:5000})
  if(query.isPending) return <p role="status">Lecture du catalogue APT…</p>
  if(query.isError) return <p role="alert">Impossible de lire le catalogue APT.</p>
  const variants=new Map<string,Variant[]>()
  for(const entry of query.data.packages.filter(isVariant)){
    const major=entry.postgresql.major
    variants.set(major,[...(variants.get(major)??[]),entry])
  }
  return <>
    {query.data.error&&<p role="alert">{message(query.data.error)}</p>}
    {variants.size===0&&<p>Aucune version PostgreSQL disponible.</p>}
    <div className="agent-administration-grid">
      {[...variants.keys()].sort(compareMajors).map(major=><Card key={major}
        variants={variants.get(major)??[]} catalog={query.data}/>)}
    </div>
  </>
}
