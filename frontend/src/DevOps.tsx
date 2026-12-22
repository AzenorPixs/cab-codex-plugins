import {useQuery} from '@tanstack/react-query'
import {Link,Outlet,useRouterState} from '@tanstack/react-router'
import {api} from './api'
import {DevOpsGithubPackages} from './DevOpsGithubPackages'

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

export function DevOpsSystem(){
  return <>
    <nav className="project-tabs" aria-label="Navigation Système">
      <DevOpsHomeLink/>
      <Link to="/devops/system/packages">Paquet</Link>
    </nav>
    <h1>Système</h1>
  </>
}

export function DevOpsPackagesLayout(){
  return <>
    <nav className="project-tabs" aria-label="Sources de paquets">
      <DevOpsHomeLink/>
      {devOpsPackages.map(({category,label,to})=><Link key={category} to={to} activeOptions={{exact:true}}>{label}</Link>)}
    </nav>
    <Outlet/>
  </>
}

export function DevOpsPackage({category,label}:{category:PackageCategory;label:string}){
  return category==='github'?<DevOpsGithubPackages/>:<DevOpsInventory category={category} label={label}/>
}

function DevOpsInventory({category,label}:{category:Exclude<PackageCategory,'github'>;label:string}){
  const query=useQuery({
    queryKey:['devops-package-inventory',category],
    queryFn:async ()=>{
      const data=await api<unknown>(`devops/system/packages/${category}`)
      if(!packageInventory(data)) throw new Error('Inventaire de paquets invalide')
      return data
    },
    refetchInterval:60000,
  })
  const inventory=query.data
  return <>
    <h1>{label}</h1>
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
