import {Link, Outlet} from '@tanstack/react-router'
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query'
import {useEffect, useState} from 'react'
import {Shape, ShapeStream} from '@electric-sql/client'
import {api, ApiError} from './api'
import {ActionMarkdown, ActionOverview, ActionVersionField, type MarkdownDraft} from './ActionMarkdown'
import {ActionIcon, actionIcons} from './Actions'

export const templatePages = [
  {path: 'agents.md', label: 'AGENTS.md', format: 'markdown'},
  {path: 'build.md', label: 'BUILD.md'},
  {path: 'coding_rules.md', label: 'CODING_RULES.md', format: 'markdown'},
  {path: 'devops.md', label: 'DEVOPS.md', format: 'markdown'},
  {path: 'licenses', label: 'Licences'},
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

function TemplatesNavigation() {
  return <nav className="project-tabs" aria-label="Navigation des modèles"><TemplatesHomeLink /></nav>
}

type TemplateMetrics = {
  sha256?: string; version?: string; word_count?: number; token_count?: number; updated?: string
}
type TemplateCatalogue = {models: Record<string, TemplateMetrics>; editable: boolean}
type TemplatePanel = {page: Template; fields: boolean}
const catalogueKey = ['project-template-catalogue']

function TemplateEditor({panel, metrics, onClose}: {
  panel: TemplatePanel; metrics: TemplateMetrics; onClose: () => void
}) {
  const cache = useQueryClient()
  const endpoint = 'templates/' + panel.page.path
  const document = useQuery({
    queryKey: ['project-template-catalogue-editor', panel.page.path],
    queryFn: () => api<TemplateDocument>(endpoint + '?revision=true'),
    gcTime: 0, staleTime: Infinity, refetchOnWindowFocus: false, refetchOnReconnect: false,
  })
  const save = useMutation({
    mutationFn: (values: FormData) => {
      const sha256 = document.data?.sha256
      return panel.fields
        ? api<TemplateDocument>(endpoint + '/metadata', {sha256, version: values.get('version')})
        : api<TemplateDocument>(endpoint, {sha256, content: values.get('content')})
    },
    onSuccess: async value => {
      cache.setQueryData(['project-template', panel.page.path], value)
      await cache.invalidateQueries({queryKey: catalogueKey})
      onClose()
    },
  })
  const title = (panel.fields ? 'Éditer les métadonnées' : 'Éditer') + ' · ' + panel.page.label
  const current = document.data
  const error = save.error instanceof ApiError && save.error.code === 'template-conflict'
    ? 'Le modèle a été modifié ailleurs. Votre brouillon est toujours affiché.'
    : save.error?.message ?? document.error?.message ?? ''
  return <ActionOverview title={title} busy={save.isPending} error={error} onCancel={onClose}
    fullScreen={!panel.fields} submitLabel={current?.editable && current.sha256 ? 'Enregistrer' : null}
    onConfirm={event => {
      event.preventDefault()
      if (current?.editable && current.sha256 && !save.isPending) {
        save.mutate(new FormData(event.currentTarget))
      }
    }}>
    {document.isPending && <p role="status">Chargement du modèle…</p>}
    {current && (panel.fields
      ? <>
        <label>Nom <output>{panel.page.label}</output></label>
        <label>Révision <code>{current.sha256 ?? '—'}</code></label>
        <ActionVersionField version={metrics.version ?? ''} />
        <label>Mots <output>{metrics.word_count?.toLocaleString('fr-FR') ?? '—'}</output></label>
        <label>Tokens <output>{formatTokens(metrics.token_count)}</output></label>
        <label>Horodatage <output>{formatDate(metrics.updated)}</output></label>
      </>
      : <textarea aria-label={'Contenu · ' + panel.page.label} name="content"
          spellCheck={false} defaultValue={current.content} readOnly={!current.editable || save.isPending} />)}
  </ActionOverview>
}

function formatTokens(count?: number) {
  return count == null ? '—' : '≈ ' + count.toLocaleString('fr-FR')
}

function formatDate(value?: string) {
  return value ? new Date(value).toLocaleString('fr-FR') : '—'
}

export function TemplatesHome() {
  const cache = useQueryClient()
  const [panel, setPanel] = useState<TemplatePanel>()
  const catalogue = useQuery({
    queryKey: catalogueKey, queryFn: () => api<TemplateCatalogue>('templates'), refetchInterval: 15000,
  })
  useEffect(() => {
    const controller = new AbortController()
    const stream = new ShapeStream({
      url: new URL('/api/v1/sync/templates', location.origin).href,
      signal: controller.signal,
      onError: () => ({}),
    })
    const shape = new Shape(stream)
    const unsubscribe = shape.subscribe(() => {void cache.invalidateQueries({queryKey: catalogueKey})})
    return () => { unsubscribe(); controller.abort() }
  }, [cache])
  return <>
    <TemplatesNavigation />
    {catalogue.error && <p role="alert">{catalogue.error.message}</p>}
    <div className="table-wrap">
      <table className="monitor-table template-catalogue" aria-label="Catalogue des modèles">
        <thead><tr>
          <th>Nom</th><th>Révision</th><th>Version</th><th>Mots</th>
          <th title="Estimation à partir de la taille du contenu en UTF-8">Tokens</th>
          <th>Horodatage</th><th>Actions</th>
        </tr></thead>
        <tbody>
          {templatePages.map(page => {
            const row = catalogue.data?.models[page.path] ?? {}
            const canEdit = catalogue.data?.editable && 'format' in page && row.sha256
            return <tr key={page.path}>
              <td><Link className="text-button" to={`/templates/${page.path}`}>{page.label}</Link></td>
              <td>{row.sha256 ? <code title={row.sha256}>{row.sha256.slice(0, 12)}</code> : '—'}</td>
              <td>{row.version || '—'}</td>
              <td>{row.word_count?.toLocaleString('fr-FR') ?? '—'}</td>
              <td>{formatTokens(row.token_count)}</td>
              <td>{formatDate(row.updated)}</td>
              <td>{canEdit && <div className="action-status-buttons">
                <button type="button" className="action-status-button" title="Éditer les métadonnées"
                  aria-label={'Éditer les métadonnées · ' + page.label}
                  onClick={() => setPanel({page, fields: true})}><ActionIcon path={actionIcons.metadata} /></button>
                <button type="button" className="action-status-button" title="Éditer"
                  aria-label={'Éditer · ' + page.label}
                  onClick={() => setPanel({page, fields: false})}><ActionIcon path={actionIcons.edit} /></button>
              </div>}</td>
            </tr>
          })}
        </tbody>
      </table>
    </div>
    {panel && <TemplateEditor key={panel.page.path + String(panel.fields)} panel={panel}
      metrics={catalogue.data?.models[panel.page.path] ?? {}} onClose={() => setPanel(undefined)} />}
  </>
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

function LicenseOverview({name, onClose}: {name: string; onClose: () => void}) {
  const document = useQuery({
    queryKey: ['project-license', name],
    queryFn: () => api<{content: string}>(`templates/licenses/${encodeURIComponent(name)}`),
  })
  return <ActionOverview title={name} busy={false} error={document.error?.message ?? ''}
    fullScreen submitLabel={null} onCancel={onClose} onConfirm={event => event.preventDefault()}>
    {document.isPending && <p role="status">Chargement de la licence…</p>}
    {document.data && <pre className="template-license-text">{document.data.content}</pre>}
  </ActionOverview>
}

export function TemplateLicenses() {
  const [selected, setSelected] = useState<{name: string; button: HTMLButtonElement}>()
  const catalogue = useQuery({
    queryKey: ['project-licenses'],
    queryFn: () => api<{licenses: string[]}>('templates/licenses'),
    select: data => [...data.licenses].sort((first, second) => first.localeCompare(second, 'fr')),
  })

  function closeLicense() {
    const button = selected?.button
    setSelected(undefined)
    requestAnimationFrame(() => button?.focus())
  }

  return <>
    <TemplatesNavigation />
    <h2>Licences</h2>
    {catalogue.isPending && <p role="status">Chargement des licences…</p>}
    {catalogue.error && <p role="alert">{catalogue.error.message}</p>}
    {catalogue.data && <ul className="template-license-list">
      {catalogue.data.map(name => <li key={name}>
        <button type="button" onClick={event => setSelected({name, button: event.currentTarget})}>{name}</button>
      </li>)}
    </ul>}
    {selected && <LicenseOverview name={selected.name} onClose={closeLicense} />}
  </>
}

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
      void cache.invalidateQueries({queryKey: catalogueKey})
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
    <TemplatesNavigation />
    <h1>{page.label}</h1>
    {bundled && (document.error ? <p role="alert">{document.error.message}</p> :
      <p role="status">Chargement du modèle…</p>)}
  </>
}
