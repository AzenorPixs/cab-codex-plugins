import {useEffect, useRef, useState, type FormEvent} from 'react'
import {Link, useNavigate} from '@tanstack/react-router'
import {Shape, ShapeStream} from '@electric-sql/client'
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query'
import {ActionMarkdown, ActionOverview, ActionVersionField, type MarkdownDraft} from './ActionMarkdown'
import {useTablePageSize} from './Appearance'
import {TableFiller, TableNavigation, filterTableRows, tablePage, useTableSearch} from './TableNavigation'
import {ApiError, api} from './api'

type Kind = 'prompt' | 'mandat'
type ActionStatus = 'active' | 'inactive' | 'Delete'
type Operation = 'enable' | 'disable' | 'delete' | 'restore'
export type ActionPage =
  | {page: 'home' | 'add' | 'export' | 'trash'}
  | {page: 'list'; kind: Kind}
  | {page: 'detail'; kind: Kind; code: string}
type Action = {
  type: Kind
  code: string
  status: ActionStatus
  protected: boolean
  integration?: 'pending' | 'conflict' | null
  label: string
  scope: string
  mode: string
  version: string
  word_count: number | null
  token_count: number | null
  path: string
  sha256: string
  updated: string | null
}
type Markdown = Action & {content: string}
type ExportMode = 'selection' | 'revised' | 'all'
type ExportDestinations = Record<Kind, string>
type ExportFolderTarget = {type: Kind; destination: string}
type ExportFolder = {destination: string; files: {path: string; size: number}[]}
type ExportResult = {preview?: string; files: {path: string; state: string; diff?: string}[]}
const destinationLabels = {
  mandat: {field: 'Dossier de destination des mandats', open: 'Ouvrir le dossier des mandats'},
  prompt: {field: 'Dossier de destination des prompts', open: 'Ouvrir le dossier des prompts'},
}
const labels = {
  create: 'À créer', update: 'À modifier', conflict: 'Conflit', written: 'Écrit',
  reserved: 'Réservé dans CAB', failed: 'Échec d’écriture',
} as const

function useActions(kind: Kind) {
  return useQuery({queryKey: ['actions', kind], queryFn: () => api<{actions: Action[]}>(`actions/${kind}`),
    refetchInterval: 15000})
}

export function ActionsPage(view: ActionPage) {
  const cache = useQueryClient()
  useEffect(() => {
    const controller = new AbortController()
    const stream = new ShapeStream({
      url: new URL('/api/v1/sync/actions', location.origin).href,
      signal: controller.signal,
      onError: () => ({}),
    })
    const shape = new Shape(stream)
    const unsubscribe = shape.subscribe(() => {
      void cache.invalidateQueries({queryKey: ['actions']})
      void cache.invalidateQueries({queryKey: ['action-markdown']})
    })
    return () => { unsubscribe(); controller.abort() }
  }, [cache])

  let content
  switch (view.page) {
    case 'home': content = <ActionComposer />; break
    case 'add': content = <AddActionPage />; break
    case 'export': content = <ExportActions />; break
    case 'trash': content = <TrashTable />; break
    case 'list': content = <CatalogTable key={view.kind} kind={view.kind} />; break
    case 'detail': content = <ActionDetail key={view.kind + ':' + view.code} kind={view.kind} code={view.code.toUpperCase()} />; break
  }
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading">
        <h2><Link to="/actions" aria-label="Revenir au catalogue Actions">Actions</Link></h2>
        <Link to="/actions/add" className="add-project" aria-label="Ajouter une action" title="Ajouter une action">+</Link>
      </div>
      <nav aria-label="Gestion des actions">
        <Link to="/actions/export" className={view.page === 'export' ? 'project-link selected' : 'project-link'}>Export</Link>
        <Link to="/actions/trash" className={view.page === 'trash' ? 'project-link selected' : 'project-link'}>Corbeille</Link>
      </nav>
    </aside>
    <section className="project-content">
      <nav className="project-tabs" aria-label="Actions">
        <Link to="/actions" activeOptions={{exact: true}} className="project-home-link" aria-label="Accueil des actions" title="Accueil">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
            <path d="m3 11 9-8 9 8M5 9v12h5v-7h4v7h5V9" />
          </svg>
        </Link>
        <Link to="/actions/mandates">Mandats</Link>
        <Link to="/actions/prompts">Prompts</Link>
      </nav>
      {content}
    </section>
  </div>
}

const controls: Record<Operation, {label: string; icon: string}> = {
  enable: {label: 'Activer', icon: 'm5 12 4 4L19 6'},
  disable: {label: 'Désactiver', icon: 'M8 5h3v14H8zM14 5h3v14h-3z'},
  delete: {label: 'Supprimer', icon: 'M4 7h16m-14 0 1 13h10l1-13M9 7V4h6v3m-5 3v7m4-7v7'},
  restore: {label: 'Restaurer', icon: 'M4 10h5m-5 0V5m0 5 3-3a7 7 0 1 1-1 10'},
}

const actionIcons = {
  metadata: 'M4 4h16v16H4zM8 8h8M8 12h8M8 16h5',
  edit: 'm14 6 4 4M4 20l1-5L16 4l4 4L9 19l-5 1',
  folder: 'M3 19V5h6l2 3h10v11z',
}

function ActionIcon({path}: {path: string}) {
  return <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor"
    strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={path} /></svg>
}

function ActionLink({row, edit = false}: {row: Action; edit?: boolean}) {
  const label = edit ? (row.type === 'prompt' ? 'Modifier Prompts' : 'Modifier Mandat') : undefined
  return <Link to={row.type === 'prompt' ? '/actions/prompts/$code' : '/actions/mandates/$code'}
    className={edit ? 'action-status-button action-icon-link' : 'text-button'}
    aria-label={label} title={label} params={{code: row.code.toLowerCase()}}>
    {edit ? <ActionIcon path={actionIcons.edit} /> : row.code}
  </Link>
}

function ActionMetadata({row, onClose}: {row: Action; onClose: () => void}) {
  const cache = useQueryClient()
  const change = useMutation({
    mutationFn: (values: FormData) => api<Markdown>(
      `actions/${row.type}/${encodeURIComponent(row.code)}/metadata`,
      {...Object.fromEntries(values), sha256: row.sha256}),
    onSuccess: async value => {
      cache.setQueryData(['action-markdown', row.type, row.code], value)
      await cache.invalidateQueries({queryKey: ['actions', row.type]})
      onClose()
    },
    onError: () => {void cache.invalidateQueries({queryKey: ['actions', row.type]})},
  })
  return <ActionOverview title="Éditer les métadonnées" busy={change.isPending} error={change.error?.message ?? ''}
    onCancel={onClose} onConfirm={event => {event.preventDefault(); change.mutate(new FormData(event.currentTarget))}}>
    <label>Libellé<input name="label" defaultValue={row.label} maxLength={275} required /></label>
    <label>Périmètre<input name="scope" defaultValue={row.scope} maxLength={300} /></label>
    <ActionVersionField version={row.version || '0.0.1'} />
  </ActionOverview>
}

function StatusButtons({row, operations, onMetadata}: {
  row: Action; operations: Operation[]; onMetadata?: (row: Action) => void
}) {
  const cache = useQueryClient()
  const change = useMutation({
    mutationFn: (operation: Operation) => api<Action>(`actions/${row.type}/${encodeURIComponent(row.code)}/status`,
      {operation, confirmed: operation === 'delete'}),
    onSuccess: async () => {
      await Promise.all([
        cache.invalidateQueries({queryKey: ['actions']}),
        cache.invalidateQueries({queryKey: ['action-markdown', row.type, row.code]}),
      ])
    },
  })
  return <div className="action-status-buttons">
    {onMetadata && <>
      <button type="button" className="action-status-button" title="Éditer les métadonnées"
        aria-label="Éditer les métadonnées" onClick={() => onMetadata(row)}>
        <ActionIcon path={actionIcons.metadata} />
      </button>
      <ActionLink row={row} edit />
    </>}
    {operations.filter(operation => !row.protected || operation === 'enable' || operation === 'restore')
      .map(operation => <button key={operation} type="button" className="action-status-button"
      aria-label={controls[operation].label} title={controls[operation].label} disabled={change.isPending}
      onClick={() => {
        if (operation === 'delete' && !window.confirm(`Déplacer ${row.code} dans la corbeille ?`)) return
        change.mutate(operation)
      }}>
      <ActionIcon path={controls[operation].icon} />
    </button>)}
    {operations.includes('restore') && !row.protected && <CatalogPurgeButton row={row} disabled={change.isPending} />}
    {row.integration === 'pending' && <span role="status">Synchronisation Codex…</span>}
    {row.integration === 'conflict' && <span role="status">Conflit d’intégration Codex</span>}
    {change.error && <span role="alert">{change.error.message}</span>}
  </div>
}

const purgeItemLabels = {
  catalog: 'Entrée PostgreSQL', projection: 'Projection Markdown',
  markdown: 'Markdown en corbeille', index: 'Données d’index', installations: 'Reçus d’installation par compte',
}
type PurgePreview = {
  items: {kind: keyof typeof purgeItemLabels; name: string}[]
  preview: string
}

function CatalogPurgeButton({row, disabled}: {row: Action; disabled: boolean}) {
  const [open, setOpen] = useState(false)
  const label = 'Supprimer définitivement'
  return <>
    <button type="button" className="action-status-button" title={label} aria-label={label} disabled={disabled}
      onClick={() => setOpen(true)}>
      <ActionIcon path={controls.delete.icon} />
    </button>
    {open && <CatalogPurgeOverview row={row} onClose={() => setOpen(false)} />}
  </>
}

function CatalogPurgeOverview({row, onClose}: {row: Action; onClose: () => void}) {
  const cache = useQueryClient()
  const path = `actions/${row.type}/${encodeURIComponent(row.code)}/purge`
  const overview = useQuery({
    queryKey: ['action-purge', row.type, row.code],
    queryFn: () => api<PurgePreview>(path),
    refetchOnMount: 'always',
    refetchOnWindowFocus: false,
    retry: false,
  })
  const purge = useMutation({
    mutationFn: (preview: string) => api<{purged: boolean}>(path, {preview, confirmed: true}),
    onSuccess: async () => {
      await Promise.all([
        cache.invalidateQueries({queryKey: ['actions']}),
        cache.invalidateQueries({queryKey: ['action-markdown', row.type, row.code]}),
      ])
      onClose()
    },
  })
  const error = purge.error ?? overview.error
  const ready = !overview.isFetching && !error ? overview.data : undefined
  return <ActionOverview title={`Supprimer définitivement ${row.code}`} busy={purge.isPending}
    error={error?.message ?? ''} onCancel={onClose} submitLabel={ready ? 'Supprimer définitivement' : null}
    onConfirm={event => {
      event.preventDefault()
      if (ready && !purge.isPending) purge.mutate(ready.preview)
    }}>
    <p>{row.type === 'prompt' ? 'Prompt' : 'Mandat'} <strong>{row.code}</strong></p>
    <p>Cette suppression est irréversible.</p>
    {overview.isFetching && <p role="status">Chargement de l’aperçu…</p>}
    {ready && <ul>{ready.items.map(item => <li key={item.kind + ':' + item.name}>
      {purgeItemLabels[item.kind]} · {item.name}
    </li>)}</ul>}
    {error && <button type="button" onClick={() => {purge.reset(); void overview.refetch()}}>
      Actualiser l’aperçu
    </button>}
  </ActionOverview>
}

function CatalogTable({kind}: {kind: Kind}) {
  const query = useActions(kind)
  const navigation = useTableSearch()
  const pageSize = useTablePageSize('sessions')
  const [status, setStatus] = useState<'active' | 'inactive'>('active')
  const [metadata, setMetadata] = useState<Action>()
  const matches = filterTableRows((query.data?.actions ?? []).filter(row => row.status === status), navigation.query,
    row => [row.code, row.label, row.scope, row.mode, row.version, row.path])
  const {rows, current, pages} = tablePage(matches, navigation.page, pageSize)
  const prompts = kind === 'prompt'
  const title = prompts ? 'Prompts' : 'Mandats'
  return <>
    <h1>{title}</h1>
    <nav className="table-tabs" aria-label="Statut des actions">
      {(['active', 'inactive'] as const).map(value => <button key={value} type="button"
        aria-current={status === value ? 'page' : undefined} onClick={() => {setStatus(value); navigation.setPage(1)}}>
        {value === 'active' ? 'Actifs' : 'Inactifs'}
      </button>)}
    </nav>
    {metadata && <ActionMetadata row={metadata} onClose={() => setMetadata(undefined)} />}
    {query.error && <p role="alert">{query.error.message}</p>}
    <div className="table-wrap">
      <table className="monitor-table">
        <thead><tr>
          <th>Code</th><th>Libellé</th><th>{prompts ? 'Mode d’exécution' : 'Périmètre'}</th>
          <th>{prompts ? 'Révision active' : 'Application'}</th><th>Version</th><th>Mots</th>
          <th title="Estimation à partir de la taille du Markdown en UTF-8">Tokens</th>
          <th>Dernière modification</th><th>Action</th>
        </tr></thead>
        <tbody>
          {rows.map(row => <tr key={row.code}>
            <td><ActionLink row={row} /></td>
            <td>{row.label}</td><td>{prompts ? row.mode : row.scope}</td>
            <td>{prompts ? <code title={row.sha256}>{row.sha256.slice(0, 12)}</code> : row.mode === 'run' ? 'RUN' : 'Hôte'}</td>
            <td>{row.version || '—'}</td>
            <td>{row.word_count?.toLocaleString('fr-FR') ?? '—'}</td>
            <td>{row.token_count == null ? '—' : `≈ ${row.token_count.toLocaleString('fr-FR')}`}</td>
            <td>{row.updated ? new Date(row.updated).toLocaleString('fr-FR') : '—'}</td>
            <td><StatusButtons row={row} onMetadata={setMetadata} operations={status === 'active' ? ['disable'] : ['enable', 'delete']} /></td>
          </tr>)}
          <TableFiller count={rows.length} columns={9} empty={query.isPending ? 'Chargement…' : 'Aucun résultat.'} />
        </tbody>
      </table>
    </div>
    <TableNavigation {...navigation} current={current} pages={pages} total={matches.length}
      label={`Pagination des ${title.toLowerCase()}`} searchLabel={`Rechercher dans les ${title.toLowerCase()}`} />
  </>
}

function TrashTable() {
  const query = useQuery({queryKey: ['actions', 'trash'], queryFn: () => api<{actions: Action[]}>('actions/trash'),
    refetchInterval: 15000})
  const navigation = useTableSearch()
  const pageSize = useTablePageSize('sessions')
  const matches = filterTableRows(query.data?.actions ?? [], navigation.query,
    row => [row.code, row.type === 'prompt' ? 'Prompt' : 'Mandat', row.path])
  const {rows, current, pages} = tablePage(matches, navigation.page, pageSize)
  return <>
    <h1>Corbeille</h1>
    {query.error && <p role="alert">{query.error.message}</p>}
    <div className="table-wrap"><table className="monitor-table">
      <thead><tr><th>Code</th><th>Type</th><th>Action</th></tr></thead>
      <tbody>
        {rows.map(row => <tr key={row.type + ':' + row.code}>
          <td><ActionLink row={row} /></td>
          <td>{row.type === 'prompt' ? 'Prompt' : 'Mandat'}</td>
          <td><StatusButtons row={row} operations={['restore']} /></td>
        </tr>)}
        <TableFiller count={rows.length} columns={3} empty={query.isPending ? 'Chargement…' : 'La corbeille est vide.'} />
      </tbody>
    </table></div>
    <TableNavigation {...navigation} current={current} pages={pages} total={matches.length}
      label="Pagination de la corbeille" searchLabel="Rechercher dans la corbeille" />
  </>
}

function AddActionPage() {
  const [kind, setKind] = useState<Kind>('prompt')
  return <section className="action-panel">
    <h1>Ajouter une action</h1>
    <div className="action-buttons" role="group" aria-label="Type d’action">
      <button type="button" aria-pressed={kind === 'prompt'} onClick={() => setKind('prompt')}>Prompt</button>
      <button type="button" aria-pressed={kind === 'mandat'} onClick={() => setKind('mandat')}>Mandat</button>
    </div>
    <CreateAction key={kind} kind={kind} />
  </section>
}

function CreateAction({kind}: {kind: Kind}) {
  const cache = useQueryClient()
  const navigate = useNavigate()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const prompt = kind === 'prompt'
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const values = Object.fromEntries(new FormData(form))
    setBusy(true)
    setError('')
    try {
      const created = await api<Markdown>(`actions/${kind}`, values)
      form.reset()
      await cache.invalidateQueries({queryKey: ['actions', kind]})
      await navigate({to: prompt ? '/actions/prompts/$code' : '/actions/mandates/$code',
        params: {code: created.code.toLowerCase()}})
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Création impossible.')
    } finally {
      setBusy(false)
    }
  }
  return <section>
    <h2>{prompt ? 'Créer un prompt' : 'Créer un mandat'}</h2>
    <form onSubmit={save}>
      <label>Code<input name="code" pattern="[A-Z0-9][A-Z0-9_.:\-]{0,79}" required /></label>
      <label>Libellé<input name="label" maxLength={275} required /></label>
      {!prompt && <label>Périmètre<input name="scope" maxLength={300} /></label>}
      <label>{prompt ? 'Mode d’exécution' : 'Application'}
        <select name="mode">
          {prompt ? <><option value="direct">Direct</option><option value="piloté">Piloté</option></> :
            <><option value="run">RUN</option><option value="host">Hôte</option></>}
        </select>
      </label>
      <label>Markdown<textarea name="content" rows={8} required /></label>
      <div className="form-actions">
        <button disabled={busy}>{prompt ? 'Créer le prompt' : 'Créer le mandat'}</button>
        <Link to="/actions" className="cancel-project">Annuler</Link>
      </div>
      {error && <p role="alert">{error}</p>}
    </form>
  </section>
}

function ActionDetail({kind, code}: {kind: Kind; code: string}) {
  const cache = useQueryClient()
  const key = ['action-markdown', kind, code]
  const endpoint = `actions/${kind}/${encodeURIComponent(code)}`
  const detail = useQuery({queryKey: key, queryFn: () => api<Markdown>(endpoint)})
  const [editorRevision, setEditorRevision] = useState(0)
  const [status, setStatus] = useState('')
  const save = useMutation({
    mutationFn: (draft: MarkdownDraft) => api<Markdown>(endpoint, draft),
    onSuccess: async value => {
      cache.setQueryData(key, value)
      setEditorRevision(revision => revision + 1)
      setStatus('Fichier Markdown enregistré.')
      await cache.invalidateQueries({queryKey: ['actions', kind]})
    },
  })
  if (!detail.data) return detail.error ? <p role="alert">{detail.error.message}</p> :
    <p role="status">Chargement du fichier Markdown…</p>
  const conflict = save.error instanceof ApiError && save.error.code === 'action-markdown-conflict'
  return <ActionMarkdown key={editorRevision} {...detail.data} readOnly={detail.data.status === 'Delete'}
    busy={save.isPending} error={save.error?.message ?? ''} conflict={conflict} status={status}
    onSave={draft => {setStatus(''); save.mutate(draft)}}
    onReload={() => {save.reset(); if (conflict) void detail.refetch()}} />
}

function ActionComposer() {
  const prompts = useActions('prompt')
  const mandates = useActions('mandat')
  const [promptCodes, setPromptCodes] = useState<string[]>([])
  const [mandateCodes, setMandateCodes] = useState<string[]>([])
  const [composed, setComposed] = useState<Markdown[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function compose(event: FormEvent) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const result = await api<{actions: Markdown[]}>('actions/compose', {prompts: promptCodes, mandates: mandateCodes})
      setComposed(result.actions)
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Échec de la préparation.')
    } finally {
      setBusy(false)
    }
  }

  function change(event: React.ChangeEvent<HTMLSelectElement>, set: (codes: string[]) => void) {
    set(Array.from(event.target.selectedOptions, option => option.value))
    setComposed([])
  }

  return <section className="action-panel">
    <h1>Actions</h1>
    <form onSubmit={compose}>
      <label>Prompts requis
        <select multiple value={promptCodes} onChange={event => change(event, setPromptCodes)} size={8}>
          {prompts.data?.actions.filter(row => row.status === 'active').map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
        </select>
      </label>
      <label>Mandats facultatifs
        <select multiple value={mandateCodes} onChange={event => change(event, setMandateCodes)} size={4}>
          {mandates.data?.actions.filter(row => row.status === 'active' && row.mode === 'run').map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
        </select>
      </label>
      <button disabled={!promptCodes.length || busy}>Préparer le cadrage</button>
      {(error || prompts.error || mandates.error) && <p role="alert">{error || prompts.error?.message || mandates.error?.message}</p>}
    </form>
    {composed.length > 0 && <section>
      <h2>Cadrage du RUN</h2>
      <label>Sélection à transmettre dans la session de codage
        <textarea readOnly rows={4} value={JSON.stringify({
          action_prompts: composed.filter(row => row.type === 'prompt').map(row => row.code),
          mandates: composed.filter(row => row.type === 'mandat').map(row => row.code),
        }, null, 2)} />
      </label>
      {composed.map(row => <details key={`${row.type}-${row.code}`}>
        <summary>{row.code} · {row.sha256.slice(0,12)}</summary><pre>{row.content}</pre>
      </details>)}
    </section>}
  </section>
}

function ExportFolderDialog({target, close}: {target: ExportFolderTarget; close: () => void}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [selected, setSelected] = useState<string>()
  useEffect(() => {dialog.current?.showModal()}, [])
  const folder = useQuery({queryKey: ['action-export-folder', target], networkMode: 'always',
    queryFn: () => api<ExportFolder>('actions/export/folder', target)})
  const file = useQuery({queryKey: ['action-export-file', target, selected], networkMode: 'always',
    enabled: selected !== undefined,
    queryFn: () => api<{path: string; content: string}>('actions/export/folder', {...target, path: selected})})
  const title = target.type === 'mandat' ? 'Dossier des mandats' : 'Dossier des prompts'
  function closeDialog() {
    dialog.current?.close()
    close()
  }
  return <dialog ref={dialog} className="action-export-folder" aria-labelledby="action-export-folder-title"
    onCancel={event => {event.preventDefault(); closeDialog()}}>
    <header>
      <h2 id="action-export-folder-title">{title}</h2>
      <button type="button" onClick={closeDialog}>Fermer</button>
    </header>
    <p><code>{folder.data?.destination ?? target.destination}</code></p>
    {folder.isPending && <p role="status">Chargement du dossier…</p>}
    {folder.isError && <p role="alert">{exportError(folder.error, 'Impossible d’ouvrir le dossier.')}</p>}
    {folder.data?.files.length === 0 && <p role="status">Aucun document de cette famille dans ce dossier.</p>}
    {!!folder.data?.files.length && <ul>
      {folder.data.files.map(entry => <li key={entry.path}>
        <button type="button" aria-pressed={selected === entry.path} onClick={() => setSelected(entry.path)}>{entry.path}</button>
      </li>)}
    </ul>}
    {selected && file.isPending && <p role="status">Chargement du fichier…</p>}
    {file.isError && <p role="alert">{exportError(file.error, 'Impossible d’ouvrir le fichier.')}</p>}
    {file.data && <pre aria-label={file.data.path}>{file.data.content}</pre>}
  </dialog>
}

function exportError(failure: unknown, fallback: string) {
  if (failure instanceof ApiError) {
    switch (failure.code) {
      case 'action-export-destination-invalid': return 'Indiquez un chemin absolu valide dans les dossiers autorisés.'
      case 'action-export-destination-conflict': return 'Choisissez des destinations distinctes sans fichier commun aux deux exports.'
      case 'action-export-project-required': return 'Choisissez un dossier d’export CAB ou un dossier autorisé d’un projet.'
      case 'action-export-preview-stale': return 'L’export a changé. Prévisualisez à nouveau avant de l’appliquer.'
      case 'action-export-file-unavailable': return 'Ce fichier n’est plus disponible dans le dossier.'
      case 'action-export-read-failed': return fallback
    }
  }
  return failure instanceof Error ? failure.message : fallback
}

function ExportActions() {
  const prompts = useActions('prompt')
  const mandates = useActions('mandat')
  const [includePrompts, setIncludePrompts] = useState(true)
  const [includeMandates, setIncludeMandates] = useState(false)
  const [promptCodes, setPromptCodes] = useState<string[]>([])
  const [mandateCodes, setMandateCodes] = useState<string[]>([])
  const cache = useQueryClient()
  const settings = useQuery({queryKey: ['action-export-settings'], networkMode: 'always',
    queryFn: () => api<{destinations: ExportDestinations}>('actions/export/settings')})
  const [draft, setDraft] = useState<Partial<ExportDestinations>>({})
  const [folder, setFolder] = useState<ExportFolderTarget>()
  const [mode, setMode] = useState<ExportMode>('revised')
  const [preview, setPreview] = useState<ExportResult>()
  const [overwrite, setOverwrite] = useState<string[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const destinations = {
    mandat: draft.mandat ?? settings.data?.destinations.mandat ?? '',
    prompt: draft.prompt ?? settings.data?.destinations.prompt ?? '',
  }
  const type = includePrompts && includeMandates ? 'both' : includePrompts ? 'prompt' : 'mandat'
  const hasSelection = (includePrompts || includeMandates) && (mode !== 'selection' ||
    ((!includePrompts || promptCodes.length > 0) && (!includeMandates || mandateCodes.length > 0)))
  const canExport = hasSelection && (!includePrompts || !!destinations.prompt.trim()) &&
    (!includeMandates || !!destinations.mandat.trim())

  function clearPreview() {
    setPreview(undefined)
    setOverwrite([])
  }

  async function submit(apply: boolean) {
    setError('')
    setBusy(true)
    try {
      const result = await api<ExportResult>('actions/export', {type, mode, destinations,
        codes: mode === 'selection' ? (type === 'mandat' ? mandateCodes : promptCodes) : [],
        mandate_codes: type === 'both' && mode === 'selection' ? mandateCodes : [],
        preview: apply ? preview?.preview : '', overwrite})
      setPreview(result)
      setOverwrite([])
      if (apply) await Promise.all([
        cache.invalidateQueries({queryKey: ['action-export-folder']}),
        cache.invalidateQueries({queryKey: ['action-export-file']}),
      ])
    } catch (failure) {
      setError(exportError(failure, 'Échec de l’export.'))
    } finally {
      setBusy(false)
    }
  }
  async function remember() {
    setError('')
    setBusy(true)
    try {
      const saved = await api<{destinations: ExportDestinations}>('actions/export/settings', {destinations})
      cache.setQueryData(['action-export-settings'], saved)
      setDraft({})
    } catch (failure) {
      setError(exportError(failure, 'Les dossiers n’ont pas été enregistrés.'))
    } finally {
      setBusy(false)
    }
  }
  return <section className="action-panel">
    <h1>Export</h1>
    <form onSubmit={event => {event.preventDefault(); if (!busy && canExport) void submit(false)}}>
      <fieldset className="action-export-choices" disabled={busy}>
        <legend>Familles à exporter</legend>
        <label><input type="checkbox" checked={includePrompts} onChange={event => {
          setIncludePrompts(event.target.checked); clearPreview()
        }} />Prompts</label>
        <label><input type="checkbox" checked={includeMandates} onChange={event => {
          setIncludeMandates(event.target.checked); clearPreview()
        }} />Mandats</label>
      </fieldset>
      <div className="action-export-destinations">
        {(['mandat', 'prompt'] as const).map(kind => <div key={kind}>
          <label htmlFor={`action-export-destination-${kind}`}>{destinationLabels[kind].field}</label>
          <div className="action-export-destination">
            <button type="button" className="action-status-button" aria-label={destinationLabels[kind].open}
              title={destinationLabels[kind].open} disabled={!destinations[kind].trim()}
              onClick={() => setFolder({type: kind, destination: destinations[kind]})}>
              <ActionIcon path={actionIcons.folder} />
            </button>
            <input id={`action-export-destination-${kind}`} value={destinations[kind]} disabled={busy} onChange={event => {
              const value = event.currentTarget.value
              setDraft(previous => ({...previous, [kind]: value})); clearPreview()
            }} />
          </div>
        </div>)}
      </div>
      <label>Périmètre
        <select value={mode} disabled={busy} onChange={event => {
          const value = event.target.value
          if (value === 'revised' || value === 'all' || value === 'selection') setMode(value)
          clearPreview()
        }}>
          <option value="revised">Révisions actives</option>
          <option value="all">Référentiel complet</option>
          <option value="selection">Sélection de documents</option>
        </select>
      </label>
      {mode === 'selection' && includePrompts && <label>Prompts
        <select multiple value={promptCodes} disabled={busy} onChange={event => {
          setPromptCodes(Array.from(event.target.selectedOptions, item => item.value)); clearPreview()
        }}>
          {prompts.data?.actions.map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
        </select>
      </label>}
      {mode === 'selection' && includeMandates && <label>Mandats
        <select multiple value={mandateCodes} disabled={busy} onChange={event => {
          setMandateCodes(Array.from(event.target.selectedOptions, item => item.value)); clearPreview()
        }}>
          {mandates.data?.actions.map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
        </select>
      </label>}
      <div className="action-buttons">
        <button disabled={busy || !canExport}>Prévisualiser</button>
        <button type="button" disabled={busy || !destinations.prompt.trim() || !destinations.mandat.trim()}
          onClick={() => void remember()}>Enregistrer les dossiers</button>
      </div>
    </form>
    {settings.isError && <p role="alert">{exportError(settings.error, 'Impossible de charger les destinations.')}</p>}
    {folder && <ExportFolderDialog target={folder} close={() => setFolder(undefined)} />}
    {error && <p role="alert">{error}</p>}
    {preview && <>
      {!preview.files.length && <p role="status">Les fichiers de destination sont à jour.</p>}
      {preview.files.map(file => <details key={file.path}>
        <summary>{file.path} · {labels[file.state as keyof typeof labels] ?? file.state}</summary>
        {file.diff && <pre>{file.diff}</pre>}
        {preview.preview && file.state === 'conflict' && <label>
          <input type="checkbox" checked={overwrite.includes(file.path)} onChange={event => setOverwrite(previous =>
            event.target.checked ? [...previous, file.path] : previous.filter(path => path !== file.path))} />
          Appliquer la révision CAB
        </label>}
      </details>)}
      {preview.preview && preview.files.length > 0 && <button disabled={busy} onClick={() => void submit(true)}>Appliquer l’export</button>}
    </>}
  </section>
}
