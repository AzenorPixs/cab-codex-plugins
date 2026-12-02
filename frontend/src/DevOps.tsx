import {Link,Outlet} from '@tanstack/react-router'

const devOpsCategories=[
  ['database','Base de Données'],
  ['docker','Docker'],
  ['frameworks','Frameworks'],
  ['languages','Langages'],
  ['tests','Tests'],
] as const

export const devOpsSections=devOpsCategories.filter(([path])=>path!=='languages')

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
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading"><h2><Link to="/devops">DevOps</Link></h2></div>
      <nav aria-label="Rubriques DevOps">
        {devOpsCategories.map(([path,label])=><Link key={path} to={`/devops/${path}`}
          className="project-link" activeProps={{className:'selected'}}>{label}</Link>)}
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
