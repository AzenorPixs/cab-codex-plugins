import {Link, Outlet} from '@tanstack/react-router'
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query'
import {useEffect, useState, type ReactNode} from 'react'
import {Shape, ShapeStream} from '@electric-sql/client'
import {api, ApiError} from './api'
import {ActionMarkdown, ActionOverview, ActionVersionField, type MarkdownDraft} from './ActionMarkdown'
import {ActionIcon, actionIcons} from './Actions'
import {useTablePageSize} from './Appearance'
import {filterTableRows, tablePage, TableFiller, useTableSearch} from './TableNavigation'

type Template = {path: string; label: string}
const formats = new Map<string, 'markdown' | 'gitignore'>([
  ['agents.md', 'markdown'], ['coding_rules.md', 'markdown'], ['.gitignore', 'gitignore'],
])

function templatePages(models: TemplateCatalogue['models'] = {}): Template[] {
  return Object.entries(models).map(([path, row]) => ({path, label: row.label ?? path}))
    .sort((left, right) => left.path === '.gitignore' ? 1 : right.path === '.gitignore' ? -1
      : left.label.localeCompare(right.label, 'fr'))
}

function TemplateHomeIcon() {
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path d="m3 11 9-8 9 8M5 9v12h5v-7h4v7h5V9" />
    </svg>
}

function TemplatesHomeLink() {
  return <Link to="/templates" activeOptions={{exact: true}} className="project-home-link"
    aria-label="Accueil des modèles" title="Accueil des modèles">
    <TemplateHomeIcon />
  </Link>
}

function TemplatesNavigation() {
  return <nav className="project-tabs" aria-label="Navigation des modèles"><TemplatesHomeLink /></nav>
}

type TemplateMetrics = {
  label?: string; sha256?: string; version?: string; word_count?: number; token_count?: number; updated?: string
}
type TemplateCatalogue = {models: Record<string, TemplateMetrics>; editable: boolean}
type TemplatePanel = {page: Template; fields: boolean}
const catalogueKey = ['project-template-catalogue']
const catalogueChannel = 'cab-project-template-catalogue'

function useTemplateCatalogue() {
  return useQuery({
    queryKey: catalogueKey, queryFn: () => api<TemplateCatalogue>('templates'),
    refetchInterval: 15000, refetchIntervalInBackground: true,
  })
}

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

function TemplateTable({label, models, nameCell, actions}: {
  label: string
  models?: TemplateCatalogue['models']
  nameCell: (page: Template) => ReactNode
  actions?: (page: Template, row: TemplateMetrics) => ReactNode
}) {
  return <div className="table-wrap">
    <table className="monitor-table template-catalogue" aria-label={label}>
      <thead><tr>
        <th>Nom</th><th>Révision</th><th>Version</th><th>Mots</th>
        <th title="Estimation à partir de la taille du contenu en UTF-8">Tokens</th>
        <th>Horodatage</th><th>Actions</th>
      </tr></thead>
      <tbody>{templatePages(models).map(page => {
        const row = models?.[page.path] ?? {}
        return <tr key={page.path}>
          <td>{nameCell(page)}</td>
          <td>{row.sha256 ? <code title={row.sha256}>{row.sha256.slice(0, 12)}</code> : '—'}</td>
          <td>{row.version || '—'}</td>
          <td>{row.word_count?.toLocaleString('fr-FR') ?? '—'}</td>
          <td>{formatTokens(row.token_count)}</td>
          <td>{formatDate(row.updated)}</td>
          <td>{actions?.(page, row)}</td>
        </tr>
      })}</tbody>
    </table>
  </div>
}

export function TemplatesHome() {
  const cache = useQueryClient()
  const [panel, setPanel] = useState<TemplatePanel>()
  const catalogue = useTemplateCatalogue()
  useEffect(() => {
    const controller = new AbortController()
    const stream = new ShapeStream({
      url: new URL('/api/v1/sync/templates', location.origin).href,
      signal: controller.signal,
      onError: () => ({}),
    })
    const refresh = () => {void cache.invalidateQueries({queryKey: catalogueKey})}
    const shape = new Shape(stream)
    const unsubscribe = shape.subscribe(refresh)
    const channel = typeof BroadcastChannel === 'function' ? new BroadcastChannel(catalogueChannel) : undefined
    if (channel) channel.onmessage = event => {
      if (event.data === 'devops-regenerated') refresh()
    }
    return () => {
      channel?.close()
      unsubscribe()
      controller.abort()
    }
  }, [cache])
  return <>
    <TemplatesNavigation />
    {catalogue.error && <p role="alert">{catalogue.error.message}</p>}
    <TemplateTable label="Catalogue des modèles" models={catalogue.data?.models}
      nameCell={page => <Link className="text-button" to="/templates/$name" params={{name: page.path}}>{page.label}</Link>}
      actions={(page, row) => catalogue.data?.editable && formats.has(page.path) && row.sha256 ?
        <div className="action-status-buttons">
          <button type="button" className="action-status-button" title="Éditer les métadonnées"
            aria-label={'Éditer les métadonnées · ' + page.label}
            onClick={() => setPanel({page, fields: true})}><ActionIcon path={actionIcons.metadata} /></button>
          <button type="button" className="action-status-button" title="Éditer"
            aria-label={'Éditer · ' + page.label}
            onClick={() => setPanel({page, fields: false})}><ActionIcon path={actionIcons.edit} /></button>
        </div> : null} />
    {panel && <TemplateEditor key={panel.page.path + String(panel.fields)} panel={panel}
      metrics={catalogue.data?.models[panel.page.path] ?? {}} onClose={() => setPanel(undefined)} />}
  </>
}

export function TemplatesLayout() {
  const catalogue = useTemplateCatalogue()
  const pages = templatePages(catalogue.data?.models)
  const licenseIndex = pages.findIndex(page => page.path === 'devops.md') + 1
  pages.splice(licenseIndex, 0, {path: 'licenses', label: 'Licences'})
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading"><h2><Link to="/templates">Modèles</Link></h2></div>
      <nav aria-label="Fichiers des modèles">
        {pages.map(({path, label}) => <Link key={path} to="/templates/$name" params={{name: path}}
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

export function LicenseOverview({name, onClose}: {name: string; onClose: () => void}) {
  const document = useQuery({
    queryKey: ['project-license', name],
    queryFn: () => api<{content: string}>(`templates/licenses/${encodeURIComponent(name)}`),
  })
  return <ActionOverview title={name} busy={false} error={document.error?.message ?? ''}
    fullScreen submitLabel={null} onCancel={onClose} onConfirm={event => event.preventDefault()}>
    {document.isPending && <p role="status">Chargement de la licence…</p>}
    {document.data && <pre className="template-license-text" aria-label="Texte de la licence"
      tabIndex={0}>{document.data.content}</pre>}
  </ActionOverview>
}

export const licenseCategories = [
  {path: 'conditions', label: 'Conditions'},
  {path: 'contenus', label: 'Contenus'},
  {path: 'copyleft', label: 'Copyleft'},
  {path: 'domaine-public', label: 'Domaine Public'},
  {path: 'donnees', label: 'Données'},
  {path: 'materiel', label: 'Matériel'},
  {path: 'permissives', label: 'Permissives'},
  {path: 'polices', label: 'Polices'},
] as const

export function LicenseCatalogueLayout() {
  return <>
    <nav className="license-category-navigation" aria-label="Catégories de licences">
      <Link to="/templates/licenses" className="project-home-link" activeOptions={{exact: true}}
        aria-label="Afficher toutes les licences" title="Afficher toutes les licences">
        <TemplateHomeIcon />
      </Link>
      {licenseCategories.map(({path, label}) =>
        <Link key={path} to={`/templates/licenses/${path}`} activeOptions={{exact: true}}>{label}</Link>
      )}
    </nav>
    <Outlet />
  </>
}

type LicenseCategory = typeof licenseCategories[number]['path']
type LicenseRow = {
  name: string
  version: string | null
  year: number | null
  year_label?: string | null
  word_count: number
  token_count: number
  site_url: string | null
  site_kind: 'officiel' | 'wikipedia' | 'reference' | null
}

export function TemplateLicenses({category}: {category?: LicenseCategory}) {
  const [selected, setSelected] = useState<{name: string; button: HTMLButtonElement}>()
  const {query, page, setPage, search} = useTableSearch()
  const pageSize = useTablePageSize('sessions')
  const catalogue = useQuery({
    queryKey: ['project-license-catalogue', category],
    queryFn: () => api<{licenses: LicenseRow[]}>(
      'templates/license-catalogue' + (category ? `?category=${encodeURIComponent(category)}` : ''),
    ),
    select: data => [...data.licenses].sort((a, b) => a.name.localeCompare(b.name, 'fr')),
  })
  const matching = filterTableRows(catalogue.data ?? [], query, row => [row.name])
  const {rows, current, pages} = tablePage(matching, page, pageSize)

  function closeLicense() {
    const button = selected?.button
    setSelected(undefined)
    requestAnimationFrame(() => button?.focus())
  }

  return <>
    <div className="template-license-heading">
      <h2>Licences</h2>
      <input className="agent-catalog-search" type="search" value={query} placeholder="Rechercher…"
        aria-label="Rechercher une licence" onChange={event => search(event.target.value)} />
    </div>
    {catalogue.isPending && <p role="status">Chargement des licences…</p>}
    {catalogue.error && <p role="alert">{catalogue.error.message}</p>}
    {catalogue.data && <>
      <div className="table-wrap">
        <table className="monitor-table template-license-table" aria-label="Catalogue des licences">
          <thead><tr>{['Nom', 'Version', 'Année', 'Mot', 'Token', 'Site'].map(label =>
            <th key={label} scope="col">{label}</th>
          )}</tr></thead>
          <tbody>{rows.map(row =>
            <tr key={row.name}>
              <td data-label="Nom"><button className="text-button" type="button"
                onClick={event => setSelected({name: row.name, button: event.currentTarget})}>{row.name}</button></td>
              <td data-label="Version">{row.version ?? '—'}</td>
              <td data-label="Année">{row.year ?? row.year_label ?? '—'}</td>
              <td data-label="Mot">{row.word_count.toLocaleString('fr-FR')}</td>
              <td data-label="Token">{formatTokens(row.token_count)}</td>
              <td data-label="Site">{row.site_url
                ? <a href={row.site_url} target="_blank" rel="noreferrer"
                    aria-label={`Ouvrir la référence de ${row.name}`}>{row.site_kind === 'wikipedia' ? 'Wikipédia' : row.site_kind === 'reference' ? 'Référence' : 'Site officiel'}</a>
                : '—'}</td>
            </tr>
          )}<TableFiller count={rows.length} columns={6} empty="Aucune licence trouvée." /></tbody>
        </table>
      </div>
      <nav className="git-overview-controls" aria-label="Pagination des licences">
        <button type="button" disabled={current === 1} onClick={() => setPage(current - 1)}>Précédent</button>
        <span aria-live="polite">Page {current} / {pages} · {matching.length} résultat{matching.length === 1 ? '' : 's'}</span>
        <button type="button" disabled={current === pages} onClick={() => setPage(current + 1)}>Suivant</button>
      </nav>
    </>}
    {selected && <LicenseOverview name={selected.name} onClose={closeLicense} />}
  </>
}

export function TemplatePage({name}: {name: string}) {
  const cache = useQueryClient()
  const catalogue = useTemplateCatalogue()
  const generated = name === 'devops.md'
  const format = formats.get(name) ?? 'markdown'
  const label = catalogue.data?.models[name]?.label ?? (name === '.gitignore' ? name : name.toUpperCase())
  const key = ['project-template', name]
  const endpoint = `templates/${encodeURIComponent(name)}`
  const [editorRevision, setEditorRevision] = useState(0)
  const [status, setStatus] = useState('')
  const document = useQuery({queryKey: key, networkMode: 'always',
    refetchInterval: generated ? 15000 : false,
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
  const regeneration = useMutation({
    mutationFn: () => api<TemplateDocument>(endpoint + '/regenerate', {}),
    onSuccess: value => {
      cache.setQueryData(key, value)
      setEditorRevision(revision => revision + 1)
      void cache.invalidateQueries({queryKey: catalogueKey})
      if (typeof BroadcastChannel === 'function') {
        const channel = new BroadcastChannel(catalogueChannel)
        try {
          channel.postMessage('devops-regenerated')
        } finally {
          channel.close()
        }
      }
    },
  })
  const regenerateButton = generated && catalogue.data?.editable && <>
    <button type="button" disabled={regeneration.isPending}
      onClick={() => regeneration.mutate()}>
      {regeneration.isPending ? 'Régénération…' : 'Régénérer'}
    </button>
    {regeneration.isSuccess && <span role="status">DEVOPS.md régénéré.</span>}
    {regeneration.isError && <span role="alert">Impossible de régénérer DEVOPS.md.</span>}
  </>
  if (document.data) {
    const conflict = save.error instanceof ApiError && save.error.code === 'template-conflict'
    const invalid = save.error instanceof ApiError && save.error.code === 'template-publication-variables-invalid'
    const error = conflict ? 'Le modèle a été modifié ailleurs. Votre brouillon est toujours affiché.' :
      invalid ? 'Vérifiez les variables de publication séparées par des virgules.' :
      save.error ? 'Impossible d’enregistrer le modèle.' : ''
    const values = document.data.publication_variables
    const publication = name === 'coding_rules.md' && values
      ? {sections: codingRuleSections, values} : undefined
    return <ActionMarkdown key={editorRevision} code={label} label="" version=""
      content={document.data.content} sha256={document.data.sha256 ?? ''}
      readOnly={!document.data.editable || !document.data.sha256}
      template={{format, home: <TemplatesHomeLink />, publication, documentAction: regenerateButton}}
      busy={save.isPending} error={error} conflict={conflict} status={status}
      onSave={draft => {setStatus(''); save.mutate(draft)}}
      onReload={() => {save.reset(); if (conflict) void document.refetch()}} />
  }
  return <>
    <TemplatesNavigation />
    <h1>{label}</h1>
    {regenerateButton && <div className="action-buttons">{regenerateButton}</div>}
    {document.error instanceof ApiError && document.error.code === 'devops-template-generation-pending'
      ? <p role="status">Première génération de DEVOPS.md en attente.</p>
      : document.error ? <p role="alert">{document.error.message}</p> :
      <p role="status">Chargement du modèle…</p>}
  </>
}


function ProjectTemplateHomeLink({routeId}: {routeId: string}) {
  return <Link to="/projects/$projectId/templates" params={{projectId: routeId}}
    activeOptions={{exact: true}} className="project-home-link"
    aria-label="Retour aux modèles du projet" title="Retour aux modèles du projet">
    <TemplateHomeIcon />
  </Link>
}

type ProjectTemplateDocument = {
  content: string | null; sha256: string | null
  synchronization?: boolean; model_sha256?: string | null; editable?: boolean
}

type TemplateSyncRevision = Pick<ProjectTemplateDocument, 'sha256' | 'model_sha256'>

function ProjectTemplateEditor({current, endpoint, queryKey, catalogueQueryKey, home, label, version, format, reload}: {
  current: ProjectTemplateDocument; endpoint: string; queryKey: string[]; catalogueQueryKey: string[]
  home: ReactNode; label: string; version: string; format: 'markdown' | 'gitignore'
  reload: () => Promise<ProjectTemplateDocument | undefined>
}) {
  const cache = useQueryClient()
  const [editorRevision, setEditorRevision] = useState(0)
  const [confirmation, setConfirmation] = useState<TemplateSyncRevision>()
  const [status, setStatus] = useState('')
  const enabled = current.synchronization === true
  const labelSync = 'Synchronisation avec le Modèle générales'
  const updateDocument = (value: ProjectTemplateDocument) => {
    cache.setQueryData(queryKey, value)
    setEditorRevision(revision => revision + 1)
    void cache.invalidateQueries({queryKey: catalogueQueryKey})
  }
  const save = useMutation({
    mutationFn: ({content, sha256}: MarkdownDraft) =>
      api<ProjectTemplateDocument>(endpoint, {content, sha256: sha256 || null}),
    onSuccess: value => {
      updateDocument(value)
      setStatus('Modèle enregistré.')
    },
  })
  const synchronize = useMutation({
    mutationFn: async ({next, revision}: {next: boolean; revision?: TemplateSyncRevision}) => {
      const observed = next ? revision ?? await reload() : current
      if (!observed || (next && !observed.model_sha256)) {
        throw new Error('Le modèle général est indisponible.')
      }
      const {sha256, model_sha256} = observed
      if (next && !revision && sha256 && sha256 !== model_sha256) {
        return {confirmation: {sha256, model_sha256}}
      }
      const document = await api<ProjectTemplateDocument>(endpoint + '/synchronization',
        {enabled: next, sha256, model_sha256, confirmed: Boolean(revision)})
      return {document}
    },
    onSuccess: result => {
      setConfirmation(result.confirmation)
      if (result.document) {
        updateDocument(result.document)
        setStatus('')
      }
    },
    onError: () => {
      setConfirmation(undefined)
      void cache.invalidateQueries({queryKey})
    },
  })
  const busy = save.isPending || synchronize.isPending
  const conflict = save.error instanceof ApiError && save.error.code === 'template-conflict'
  const syncConflict = synchronize.error instanceof ApiError && synchronize.error.code === 'template-conflict'
  const error = conflict ? 'Le fichier a changé sur disque. Votre brouillon est toujours affiché.' :
    (save.error?.message ?? '')
  const syncError = syncConflict ? 'Le fichier ou le modèle général a changé. Vérifiez la révision avant de réessayer.' :
    synchronize.error?.message
  const hasSynchronization = typeof current.synchronization === 'boolean'
  const synchronizationControl = hasSynchronization && <div className="project-template-sync">
    <span>{labelSync}</span>
    <button type="button" className="forge-activation-switch" role="switch" aria-label={labelSync}
      aria-checked={enabled} disabled={!current.editable || busy}
      onClick={() => synchronize.mutate({next: !enabled})}>
      <span aria-hidden="true">0</span><span aria-hidden="true">1</span>
    </button>
  </div>
  return <>
    {syncError && <p role="alert">{syncError}</p>}
    <ActionMarkdown key={editorRevision} label="" code={label} version={version}
      content={current.content ?? ''} sha256={current.sha256 ?? ''}
      readOnly={!current.editable || enabled} busy={busy} error={error} conflict={conflict} status={status}
      onSave={draft => {setStatus(''); save.mutate(draft)}}
      onReload={() => {save.reset(); void cache.invalidateQueries({queryKey})}}
      template={{format, home, documentAction: synchronizationControl, showDisabledSave: hasSynchronization}} />
    {confirmation && <ActionOverview title="Réactiver la synchronisation" busy={busy} error=""
      submitLabel="Réactiver la synchronisation" onCancel={() => setConfirmation(undefined)}
      onConfirm={event => {
        event.preventDefault()
        synchronize.mutate({next: true, revision: confirmation})
      }}>
      <p>Les modifications propres à ce projet dans {label} seront définitivement perdues.
        Le modèle général remplacera le fichier actuel.</p>
    </ActionOverview>}
  </>
}

export function ProjectTemplates({projectId, routeId, name}: {
  projectId: string; routeId: string; name?: string
}) {
  const cache = useQueryClient()
  const endpoint = 'projects/' + encodeURIComponent(projectId) + '/templates'
  const catalogue = useQuery({
    queryKey: ['local-project-templates', projectId], queryFn: () => api<TemplateCatalogue>(endpoint),
    refetchInterval: 15000, refetchIntervalInBackground: true,
  })
  const documentKey = ['local-project-template', projectId, name ?? '']
  const document = useQuery({
    queryKey: documentKey, enabled: Boolean(name && name !== 'devops.md'),
    queryFn: () => api<ProjectTemplateDocument>(endpoint + '/' + encodeURIComponent(name ?? '')),
  })
  useEffect(() => {
    const controller = new AbortController()
    const stream = new ShapeStream({
      url: new URL('/api/v1/sync/project-templates', location.origin).href,
      params: {project_id: projectId}, signal: controller.signal, onError: () => ({}),
    })
    const shape = new Shape(stream)
    const unsubscribe = shape.subscribe(() => {
      void cache.invalidateQueries({queryKey: ['local-project-templates', projectId]})
      void cache.invalidateQueries({queryKey: ['local-project-template', projectId]})
      void cache.invalidateQueries({queryKey: ['project-devops', projectId]})
    })
    return () => { unsubscribe(); controller.abort() }
  }, [cache, projectId])
  const home = <ProjectTemplateHomeLink routeId={routeId} />
  if (name === 'devops.md') return <ProjectDevops projectId={projectId} home={home} />
  if (name) {
    const row = catalogue.data?.models[name]
    const label = row?.label ?? (name === '.gitignore' ? name : name.toUpperCase())
    if (document.data && (document.data.editable || typeof document.data.synchronization === 'boolean')) {
      return <ProjectTemplateEditor key={name} current={document.data}
        endpoint={endpoint + '/' + encodeURIComponent(name)} queryKey={documentKey}
        catalogueQueryKey={['local-project-templates', projectId]} home={home}
        label={label} version={row?.version ?? ''} format={name === '.gitignore' ? 'gitignore' : 'markdown'}
        reload={async () => (await document.refetch({throwOnError: true})).data} />
    }
    if (document.data) return <ActionMarkdown key={name}
      label="" code={label} version={row?.version ?? ''} content={document.data.content ?? ''}
      sha256={document.data.sha256 ?? ''} readOnly busy={false} error="" conflict={false} status=""
      onSave={() => {}} onReload={() => { void document.refetch() }}
      template={{format: name === '.gitignore' ? 'gitignore' : 'markdown', home}} />
    return <>
      <nav className="project-tabs" aria-label="Navigation des modèles">{home}</nav>
      <h1>{label}</h1>
      {document.error ? <p role="alert">{document.error.message}</p> :
        <p role="status">Chargement du document…</p>}
    </>
  }
  return <>
    <div className="section-heading">
      <h2 className="eyebrow">Modèles du projet</h2>
    </div>
    {catalogue.error && <p role="alert">{catalogue.error.message}</p>}
    {catalogue.isPending && <p role="status">Chargement des modèles du projet…</p>}
    <TemplateTable label="Catalogue des modèles du projet" models={catalogue.data?.models}
      nameCell={page => <Link className="text-button" to="/projects/$projectId/templates/$name"
        params={{projectId: routeId, name: page.path}}>{page.label}</Link>} />
  </>
}

type ProjectDevopsDocument = {
  status: 'current' | 'stale' | 'legacy-layout' | 'untracked' | 'modified' | 'missing' | 'model-unavailable'
  content: string | null
  sha256: string | null
  reference_sha256: string | null
  model_sha256: string | null
  can_regenerate: boolean
}

const projectDevopsStatus = {
  current: 'Le relevé utilise le modèle courant.',
  stale: 'Le modèle général a changé depuis la génération du relevé.',
  'legacy-layout': 'Le relevé utilise une ancienne structure.',
  untracked: 'Ce relevé historique ne contient pas de référence au modèle.',
  modified: 'Le bloc géré par CAB a été modifié dans le projet.',
  missing: 'Le projet ne possède pas encore de DEVOPS.md.',
  'model-unavailable': 'Le modèle général est indisponible.',
}

function ProjectDevops({projectId, home}: {projectId: string; home: ReactNode}) {
  const cache=useQueryClient()
  const endpoint='projects/'+encodeURIComponent(projectId)+'/devops'
  const key=['project-devops',projectId]
  const query=useQuery({queryKey:key,queryFn:()=>api<ProjectDevopsDocument>(endpoint),
    refetchInterval:15000,refetchIntervalInBackground:true})
  const regenerate=useMutation({
    mutationFn:(sha256:string|null)=>api<ProjectDevopsDocument>(endpoint+'/regenerate',{sha256}),
    onSuccess:value=>{
      cache.setQueryData(key,value)
      void cache.invalidateQueries({queryKey:['local-project-templates',projectId]})
    },
    onError:()=>{void cache.invalidateQueries({queryKey:key})},
  })
  const navigation = <nav className="project-tabs" aria-label="Navigation des modèles">{home}</nav>
  if(query.isPending)return <>{navigation}<p role="status">Chargement du relevé DEVOPS…</p></>
  if(!query.data)return <>{navigation}<p role="alert">{query.error?.message}</p></>
  const current=query.data
  const controls=current.can_regenerate&&current.model_sha256&&<>
    <button type="button" disabled={regenerate.isPending} onClick={()=>regenerate.mutate(current.sha256)}>
      {regenerate.isPending?'Régénération…':'Régénérer'}
    </button>
    {regenerate.isSuccess&&<span role="status">DEVOPS.md du projet régénéré.</span>}
    {regenerate.isError&&<span role="alert">{regenerate.error.message}</span>}
  </>
  return <section>
    <p role="status">{projectDevopsStatus[current.status]}</p>
    <dl>
      {current.reference_sha256&&<><dt>SHA-256 du modèle utilisé</dt><dd><code>{current.reference_sha256}</code></dd></>}
      {current.model_sha256&&<><dt>SHA-256 du modèle courant</dt><dd><code>{current.model_sha256}</code></dd></>}
    </dl>
    {current.content!==null?<ActionMarkdown key={current.sha256} code="DEVOPS.md" label="" version=""
      content={current.content} sha256={current.sha256??''} readOnly busy={false}
      error="" conflict={false} status="" onSave={()=>{}} onReload={()=>{void query.refetch()}}
      template={{format:'markdown',home,documentAction:controls}} />:
      <>{navigation}<div className="action-buttons">{controls}</div></>}
  </section>
}
