import {Link, Outlet} from '@tanstack/react-router'
import {useQuery} from '@tanstack/react-query'
import {api} from './api'
import {DocumentSectionTabs, useDocumentSections} from './DocumentSections'

export const templatePages = [
  {path: 'agents.md', label: 'AGENTS.md', format: 'markdown'},
  {path: 'build.md', label: 'BUILD.md'},
  {path: 'coding_rules.md', label: 'CODING_RULES.md', format: 'markdown'},
  {path: 'devops.md', label: 'DEVOPS.md', format: 'markdown'},
  {path: 'license', label: 'LICENSE'},
  {path: 'readme.md', label: 'README.md'},
  {path: 'technical.md', label: 'TECHNICAL.md'},
  {path: '.gitignore', label: '.gitignore', format: 'gitignore'},
] as const

type Template = typeof templatePages[number]

function TemplatesHomeLink() {
  return <Link to="/templates" activeOptions={{exact: true}} className="project-home-link"
    aria-label="Accueil des modèles" title="Accueil des modèles">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path d="m3 11 9-8 9 8M5 9v12h5v-7h4v7h5V9" />
    </svg>
  </Link>
}

export function TemplatesHome() {
  return <nav className="project-tabs" aria-label="Navigation des modèles"><TemplatesHomeLink /></nav>
}

export function TemplatesLayout() {
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading"><h2><Link to="/templates">Modèles</Link></h2></div>
      <nav aria-label="Fichiers des modèles">
        {templatePages.map(({path, label}) => <Link key={path} to={`/templates/${path}`}
          className="project-link" activeProps={{className: 'selected'}}>{label}</Link>)}
      </nav>
    </aside>
    <section className="project-content"><Outlet /></section>
  </div>
}

function TemplateReader({label, content, format}: {label: string; content: string; format: 'markdown' | 'gitignore'}) {
  const {selected, groups, select} = useDocumentSections(content, format)
  return <section className="action-markdown">
    <DocumentSectionTabs groups={groups} select={select} leading={<TemplatesHomeLink />} />
    <div className="action-markdown-header"><h1>{label}</h1></div>
    <textarea aria-label={selected.title} readOnly spellCheck={false} value={content.slice(selected.headingStart, selected.end)} />
  </section>
}

export function TemplatePage({page}: {page: Template}) {
  const bundled = 'format' in page
  const document = useQuery({queryKey: ['project-template', page.path], enabled: bundled, networkMode: 'always',
    queryFn: async () => {
      const result = await api<{content: unknown}>(`templates/${page.path}`)
      if (typeof result?.content !== 'string') throw new Error('Le contenu du modèle est indisponible.')
      return result.content
    }})
  if (bundled && document.data !== undefined) {
    return <TemplateReader label={page.label} format={page.format} content={document.data} />
  }
  return <>
    <TemplatesHome />
    <h1>{page.label}</h1>
    {bundled && (document.error ? <p role="alert">{document.error.message}</p> :
      <p role="status">Chargement du modèle…</p>)}
  </>
}
