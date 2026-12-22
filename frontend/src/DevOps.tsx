import {useQuery} from '@tanstack/react-query'
import {Link,Outlet,useRouterState} from '@tanstack/react-router'
import {type ReactNode} from 'react'
import {api} from './api'
import {DevOpsAptPackages} from './DevOpsAptPackages'
import {DevOpsFlatpakPackages} from './DevOpsFlatpakPackages'
import {DevOpsGithubPackages} from './DevOpsGithubPackages'
import {ArtifactLogo} from './ProjectConfiguration'

const devOpsCategories=[
  ['database','Base de Données'],
  ['docker','Docker'],
  ['frameworks','Frameworks'],
  ['languages','Langages'],
  ['projects','Projets'],
  ['system','Système'],
  ['tests','Tests'],
] as const

export const devOpsSections=devOpsCategories.filter(([path])=>path!=='languages'&&path!=='projects'&&path!=='system')

export const devOpsLanguages=[
  ['go','Go'],
  ['java','Java'],
  ['node','Node'],
  ['python','Python'],
  ['rust','Rust'],
] as const

function DevOpsHomeLink(){
  return <Link to="/devops" activeOptions={{exact:true}} className="project-home-link" aria-label="Accueil DevOps" title="Accueil DevOps">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path d="m3 11 9-8 9 8M5 9v12h5v-7h4v7h5V9"/>
    </svg>
  </Link>
}

export function DevOpsLayout(){
  const flatpak=useRouterState({select:({location})=>location.pathname.startsWith('/devops/flatpak/')})
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading"><h2><Link to="/devops">DevOps</Link></h2></div>
      <nav aria-label="Rubriques DevOps">
        {devOpsCategories.map(([path,label])=><Link key={path} to={`/devops/${path}`}
          className={path==='system'&&flatpak?'project-link selected':'project-link'}
          aria-current={path==='system'&&flatpak?'page':undefined} activeProps={{className:'selected'}}>{label}</Link>)}
      </nav>
    </aside>
    <section className="project-content"><Outlet/></section>
  </div>
}

export function DevOpsLanguages(){
  return <>
    <nav className="project-tabs" aria-label="Navigation DevOps">
      <DevOpsHomeLink/>
      {devOpsLanguages.map(([path,label])=><Link key={path} to={`/devops/languages/${path}`}>{label}</Link>)}
    </nav>
    <Outlet/>
  </>
}

export function DevOpsSection({title}:{title?:string}){
  return <>
    <nav className="project-tabs" aria-label="Navigation DevOps"><DevOpsHomeLink/></nav>
    {title&&<h1>{title}</h1>}
  </>
}

export const devOpsPackages=[
  {category:'apt', label:'APT', to:'/devops/system/packages/apt'},
  {category:'github', label:'Github', to:'/devops/system/packages/github'},
  {category:'flatpak', label:'Flatpak', to:'/devops/flatpak/packages/flatpak'},
] as const

type PackageCategory=(typeof devOpsPackages)[number]['category']
type PackageItem={name:string; version:string|null}
type PackageInventory={source:string; items:PackageItem[]|null; collected_at:string|null; unavailable:boolean}

function packageItem(value:unknown):value is PackageItem {
  return typeof value==='object'&&value!==null&&'name' in value&&typeof value.name==='string'
    &&'version' in value&&(value.version===null||typeof value.version==='string')
}

function packageInventory(value:unknown):value is PackageInventory {
  return typeof value==='object'&&value!==null&&'source' in value&&typeof value.source==='string'
    &&'items' in value&&(value.items===null||Array.isArray(value.items)&&value.items.every(packageItem))
    &&'collected_at' in value&&(value.collected_at===null||
        typeof value.collected_at==='string'&&Number.isFinite(Date.parse(value.collected_at)))
    &&'unavailable' in value&&typeof value.unavailable==='boolean'
}

const hostFields=['id','name','version','codename','kernel','architecture'] as const
type HostIdentity=Record<(typeof hostFields)[number],string|null>

function isHostIdentity(value:unknown):value is HostIdentity {
  if(typeof value!=='object'||value===null) return false
  const fields=value as Record<string,unknown>
  return hostFields.every(key=>fields[key]===null||typeof fields[key]==='string')
}

function usePackageInventory(category:PackageCategory){
  return useQuery({
    queryKey:['devops-package-inventory',category],
    queryFn:async ()=>{
      const data=await api<unknown>(`devops/system/packages/${category}`)
      if(!packageInventory(data)) throw new Error('Inventaire de paquets invalide')
      return data
    },
    refetchInterval:60000,
  })
}

function SystemInfo({label,children}:{label:string;children?:ReactNode}){
  return <div><dt>{label}</dt><dd>{children??'Indisponible'}</dd></div>
}

function SystemCard({id,title,icon,children}:{
  id:string;title:ReactNode;icon:ReactNode;children:ReactNode
}){
  return <article className="agent-card forge-card devops-system-card" aria-labelledby={id}>
    <div className="forge-heading"><h2 id={id}>{icon}{title}</h2></div>
    <div className="forge-card-content">{children}</div>
  </article>
}

function SystemSummary(){
  const query=useQuery({
    queryKey:['devops-system-host'],
    queryFn:async ()=>{
      const data=await api<unknown>('devops/system/host')
      if(!isHostIdentity(data)) throw new Error('Identité du système invalide')
      return data
    },
  })
  const host=query.data
  const icon=host?.id==='debian'?<ArtifactLogo kind="debian"/>:
    <svg className="forge-logo project-configuration-logo" viewBox="0 0 24 24" fill="none"
      stroke="currentColor" strokeWidth="1.7" aria-hidden="true">
      <rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/>
    </svg>
  return <SystemCard id="devops-host-title" title={host?.name??'Système d’exploitation'} icon={icon}>
    <dl className="project-configuration-values" aria-busy={query.isPending}>
      <SystemInfo label="Distribution">{host?.name}</SystemInfo>
      <SystemInfo label="Version">{host?.version}</SystemInfo>
      <SystemInfo label="Nom de code">{host?.codename}</SystemInfo>
      <SystemInfo label="Noyau">{host?.kernel}</SystemInfo>
      <SystemInfo label="Architecture">{host?.architecture}</SystemInfo>
    </dl>
    {query.isPending&&<p role="status">Lecture du système…</p>}
    {query.isError&&<p role="status">Identité du système indisponible.</p>}
  </SystemCard>
}

const packageDetails={
  apt:{name:'APT',kind:'Paquets Debian (.deb)'},
  github:{name:'GitHub',kind:'Releases stables'},
  flatpak:{name:'Flatpak',kind:'Applications isolées'},
} as const

// Logos Simple Icons. Marque Flatpak © Flatpak Team, CC BY 3.0 (https://flatpak.org/press/).
const packageLogos={
  github:'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12',
  flatpak:'M12 0c-.556 0-1.111.144-1.61.432l-7.603 4.39a3.217 3.217 0 0 0-1.61 2.788v8.78c0 1.151.612 2.212 1.61 2.788l7.603 4.39a3.217 3.217 0 0 0 3.22 0l7.603-4.39a3.217 3.217 0 0 0 1.61-2.788V7.61a3.217 3.217 0 0 0-1.61-2.788L13.61.432A3.218 3.218 0 0 0 12 0Zm0 2.358c.15 0 .299.039.431.115l7.604 4.39c.132.077.24.187.315.316L12 12v9.642a.863.863 0 0 1-.431-.116l-7.604-4.39a.866.866 0 0 1-.431-.746V7.61c0-.153.041-.302.116-.43L12 12Z',
} as const

function PackageSummary({category,to}:{category:PackageCategory;to:(typeof devOpsPackages)[number]['to']}){
  const info=packageDetails[category]
  const query=useQuery({
    queryKey:['devops-package-summary',category],
    queryFn:async ()=>{
      const data=await api<unknown>(`devops/${category}-packages`)
      if(typeof data!=='object'||data===null||!('packages' in data)||!Array.isArray(data.packages)){
        throw new Error('Catalogue de paquets invalide')
      }
      const packages:unknown[]=data.packages
      let installed=0
      let latest:string|null=null
      let unavailable=Boolean('error' in data&&data.error)
      for(const row of packages){
        if(typeof row!=='object'||row===null||!('local' in row)||!('checked_at' in row)){
          throw new Error('Entrée de catalogue invalide')
        }
        if(row.local) installed++
        if('error' in row&&row.error) unavailable=true
        if(typeof row.checked_at==='string'&&(!latest||row.checked_at>latest)) latest=row.checked_at
      }
      return {installed,latest,unavailable,empty:packages.length===0}
    },
    refetchInterval:5000,
  })
  const summary=query.data
  const checkedAt=summary?.latest
  const hasReading=Boolean(checkedAt||summary?.empty||summary?.installed)
  const icon=category==='apt'?<ArtifactLogo kind="debian"/>:
    <svg className={`forge-logo devops-system-logo-${category}`} viewBox="0 0 24 24" aria-hidden="true">
      <path d={packageLogos[category]}/>
    </svg>
  return <SystemCard id={`devops-system-${category}`} title={<Link className="text-button" to={to}>{info.name}</Link>} icon={icon}>
    <dl className="project-configuration-values" aria-busy={query.isPending}>
      <SystemInfo label="Type">{info.kind}</SystemInfo>
      <SystemInfo label="Source">Catalogue CAB</SystemInfo>
      <SystemInfo label="Logiciels installés">{hasReading?summary?.installed.toLocaleString('fr-FR'):undefined}</SystemInfo>
      <SystemInfo label="Dernier relevé">{checkedAt&&<time dateTime={checkedAt}>
        {new Date(checkedAt).toLocaleString('fr-FR')}
      </time>}</SystemInfo>
    </dl>
    {query.isPending&&<p role="status">Chargement du relevé…</p>}
    {(query.isError||summary?.unavailable)&&<p role="status">Source indisponible.</p>}
    {summary&&!hasReading&&!summary.unavailable&&<p role="status">Relevé en attente.</p>}
  </SystemCard>
}

function DevOpsPageHeading({title}:{title:string}){
  return <section className="project-home project-forges-page">
    <div className="section-heading"><div className="project-identity"><h1>{title}</h1></div></div>
  </section>
}

export function DevOpsSystem(){
  return <>
    <nav className="project-tabs" aria-label="Navigation Système">
      <DevOpsHomeLink/>
      <Link to="/devops/system/packages">Paquets</Link>
    </nav>
    <DevOpsPageHeading title="Système"/>
    <div className="agents-grid project-forges devops-system-grid">
      <SystemSummary/>
    </div>
  </>
}

export function DevOpsPackagesHome(){
  return <>
     <div className="agents-grid project-forges devops-system-grid">
      {devOpsPackages.map(({category,to})=><PackageSummary key={category} category={category} to={to}/>)}
    </div>
  </>
}

export function DevOpsPackagesLayout(){
  const title=useRouterState({select:({location})=>
    devOpsPackages.find(({to})=>to===location.pathname.replace(/\/$/,''))?.label??'Paquets'})
  return <>
    <nav className="project-tabs" aria-label="Sources de paquets">
      <DevOpsHomeLink/>
      {devOpsPackages.map(({category,label,to})=><Link key={category} to={to} activeOptions={{exact:true}}>{label}</Link>)}
    </nav>
    <DevOpsPageHeading title={title}/>
    <Outlet/>
  </>
}

export function DevOpsPackage({category,label}:{category:PackageCategory;label:string}){
  if(category==='github') return <DevOpsGithubPackages/>
  if(category==='flatpak') return <>
    <DevOpsFlatpakPackages/>
    <details>
      <summary>Inventaire Flatpak système</summary>
      <DevOpsInventory category="flatpak"/>
    </details>
  </>
  return <DevOpsAptPackages/>
}

function DevOpsInventory({category,label}:{category:Exclude<PackageCategory,'github'>;label?:string}){
  const query=usePackageInventory(category)
  const inventory=query.data
  return <>
    {label&&<h1>{label}</h1>}
    {query.isPending&&<p role="status">Chargement de l’inventaire…</p>}
    {query.isError&&<p role="alert">Impossible de lire l’inventaire.</p>}
    {inventory&&<>
      {inventory.unavailable&&<p role="status">Source indisponible.</p>}
      {inventory.collected_at&&<p>Dernier relevé {inventory.source} le <time dateTime={inventory.collected_at}>
        {new Date(inventory.collected_at).toLocaleString('fr-FR')}
      </time></p>}
      {inventory.items===null&&!inventory.unavailable&&<p>Collecte en attente.</p>}
      {inventory.items?.length===0&&<p>Aucun logiciel installé.</p>}
      {!!inventory.items?.length&&<table>
        <thead><tr><th scope="col">Logiciel</th><th scope="col">Version</th></tr></thead>
        <tbody>{inventory.items.map(({name,version})=><tr key={name}><td>{name}</td><td>{version??'—'}</td></tr>)}</tbody>
      </table>}
    </>}
  </>
}
