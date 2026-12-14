import {Link, Outlet} from '@tanstack/react-router'
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query'
import {useState} from 'react'
import {api, ApiError} from './api'
import {ActionMarkdown, type MarkdownDraft} from './ActionMarkdown'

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

type TemplateDocument = {
  content: string; sha256?: string; editable?: boolean
  publication_variables?: Record<string, string[]>
}

const codingRuleSections = [
  {heading: 'Bash et Shell', key: 'bash'},
  {heading: 'Python', key: 'python'},
  {heading: 'JavaScript et TypeScript', key: 'javascript'},
  {heading: 'SQL et PostgreSQL', key: 'postgresql'},
  {heading: 'HTML, CSS et autres langages', key: 'html_css'},
]

export function TemplatePage({page}: {page: Template}) {
  const cache = useQueryClient()
  const bundled = 'format' in page
  const key = ['project-template', page.path]
  const endpoint = `templates/${page.path}`
  const [editorRevision, setEditorRevision] = useState(0)
  const [status, setStatus] = useState('')
  const document = useQuery({queryKey: key, enabled: bundled, networkMode: 'always',
    queryFn: async () => {
      const result = await api<TemplateDocument>(`${endpoint}?revision=true`)
      if (typeof result?.content !== 'string') throw new Error('Le contenu du modèle est indisponible.')
      return result
    }})
  const save = useMutation({
    mutationFn: ({content, sha256, publicationVariables}: MarkdownDraft) =>
      api<TemplateDocument>(endpoint, {content, sha256, publication_variables: publicationVariables}),
    onSuccess: value => {
      cache.setQueryData(key, value)
      setEditorRevision(revision => revision + 1)
      setStatus('Modèle enregistré.')
    },
  })
  if (bundled && document.data) {
    const conflict = save.error instanceof ApiError && save.error.code === 'template-conflict'
    const invalid = save.error instanceof ApiError && save.error.code === 'template-publication-variables-invalid'
    const error = conflict ? 'Le modèle a été modifié ailleurs. Votre brouillon est toujours affiché.' :
      invalid ? 'Vérifiez les variables de publication séparées par des virgules.' :
      save.error ? 'Impossible d’enregistrer le modèle.' : ''
    const values = document.data.publication_variables
    const publication = page.path === 'coding_rules.md' && values
      ? {sections: codingRuleSections, values} : undefined
    return <ActionMarkdown key={editorRevision} code={page.label} label="" version=""
      content={document.data.content} sha256={document.data.sha256 ?? ''}
      readOnly={!document.data.editable || !document.data.sha256}
      template={{format: page.format, home: <TemplatesHomeLink />, publication}}
      busy={save.isPending} error={error} conflict={conflict} status={status}
      onSave={draft => {setStatus(''); save.mutate(draft)}}
      onReload={() => {save.reset(); if (conflict) void document.refetch()}} />
  }
  return <>
    <TemplatesHome />
    <h1>{page.label}</h1>
    {bundled && (document.error ? <p role="alert">{document.error.message}</p> :
      <p role="status">Chargement du modèle…</p>)}
  </>
}
