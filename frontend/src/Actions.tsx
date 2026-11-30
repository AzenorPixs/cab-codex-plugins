import {useEffect, useState, type FormEvent} from 'react'
import {Link, useNavigate} from '@tanstack/react-router'
import {Shape, ShapeStream} from '@electric-sql/client'
import {useQuery, useQueryClient} from '@tanstack/react-query'
import {useTablePageSize} from './Appearance'
import {TableFiller, TableNavigation, filterTableRows, tablePage, useTableSearch} from './TableNavigation'
import {ApiError, api} from './api'

type Kind = 'prompt' | 'mandat'
export type ActionPage =
  | {page: 'home' | 'add'}
  | {page: 'list'; kind: Kind}
  | {page: 'detail'; kind: Kind; code: string}
type Action = {
  type: Kind
  code: string
  label: string
  scope: string
  mode: string
  version: string
  path: string
  sha256: string
  updated: string
}
type Markdown = Action & {content: string}
type ExportMode = 'selection' | 'revised' | 'all'
type ExportResult = {preview?: string; files: {path: string; state: string; diff?: string}[]}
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
    const unsubscribe = shape.subscribe(() => { void cache.invalidateQueries({queryKey: ['actions']}) })
    return () => { unsubscribe(); controller.abort() }
  }, [cache])

  let content
  switch (view.page) {
    case 'home': content = <ActionComposer />; break
    case 'add': content = <AddActionPage />; break
    case 'list': content = <CatalogTable key={view.kind} kind={view.kind} />; break
    case 'detail': content = <ActionDetail key={view.kind + ':' + view.code} kind={view.kind} code={view.code.toUpperCase()} />; break
  }
  return <div className="projects-layout">
    <aside className="project-sidebar">
      <div className="project-sidebar-heading">
        <h2><Link to="/actions" aria-label="Revenir au catalogue Actions">Actions</Link></h2>
        <Link to="/actions/add" className="add-project" aria-label="Ajouter une action" title="Ajouter une action">+</Link>
      </div>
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

function CatalogTable({kind}: {kind: Kind}) {
  const query = useActions(kind)
  const navigation = useTableSearch()
  const pageSize = useTablePageSize('sessions')
  const matches = filterTableRows(query.data?.actions ?? [], navigation.query,
    row => [row.code, row.label, row.scope, row.mode, row.version, row.path])
  const {rows, current, pages} = tablePage(matches, navigation.page, pageSize)
  const prompts = kind === 'prompt'
  const title = prompts ? 'Prompts' : 'Mandats'
  return <>
    <h1>{title}</h1>
    {query.error && <p role="alert">{query.error.message}</p>}
    <div className="table-wrap">
      <table className="monitor-table">
        <thead><tr>
          <th>Code</th><th>Libellé</th><th>{prompts ? 'Mode d’exécution' : 'Périmètre'}</th>
          <th>{prompts ? 'Révision active' : 'Application'}</th><th>Version</th><th>Dernière modification</th>
        </tr></thead>
        <tbody>
          {rows.map(row => <tr key={row.code}>
            <td><Link to={prompts ? '/actions/prompts/$code' : '/actions/mandates/$code'}
              params={{code: row.code.toLowerCase()}}>{row.code}</Link></td>
            <td>{row.label}</td><td>{prompts ? row.mode : row.scope}</td>
            <td>{prompts ? <code title={row.sha256}>{row.sha256.slice(0, 12)}</code> : row.mode === 'run' ? 'RUN' : 'Hôte'}</td>
            <td>{row.version || '—'}</td><td>{new Date(row.updated).toLocaleString('fr-FR')}</td>
          </tr>)}
          <TableFiller count={rows.length} columns={6} empty={query.isPending ? 'Chargement…' : 'Aucun résultat.'} />
        </tbody>
      </table>
    </div>
    <TableNavigation {...navigation} current={current} pages={pages} total={matches.length}
      label={`Pagination des ${title.toLowerCase()}`} searchLabel={`Rechercher dans les ${title.toLowerCase()}`} />
    <ExportPanel kind={kind} code="" />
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
  const [draft, setDraft] = useState<{content: string; sha256: string}>()
  const [conflict, setConflict] = useState(false)
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function save(event: FormEvent) {
    event.preventDefault()
    if (!draft) return
    setBusy(true)
    setError('')
    setStatus('')
    try {
      const value = await api<Markdown>(endpoint, draft)
      cache.setQueryData(key, value)
      await cache.invalidateQueries({queryKey: ['actions', kind]})
      setDraft(undefined)
      setConflict(false)
      setStatus('Fichier Markdown enregistré.')
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Échec de l’enregistrement.')
      if (failure instanceof ApiError && failure.code === 'action-markdown-conflict') {
        setConflict(true)
        await detail.refetch()
      }
    } finally {
      setBusy(false)
    }
  }
  return <section className="action-panel">
    <h1>{code}{detail.data ? ' — ' + detail.data.label : ''}</h1>
    {detail.data && <p>Version <strong>{detail.data.version || '—'}</strong></p>}
    {detail.isPending && <p role="status">Chargement du fichier Markdown…</p>}
    {detail.error && <p role="alert">{detail.error.message}</p>}
    {detail.data && <form onSubmit={save}>
      <label>Markdown
        <textarea value={draft?.content ?? detail.data.content} rows={14} disabled={busy}
          onChange={event => setDraft({content: event.target.value, sha256: draft?.sha256 ?? detail.data.sha256})} />
      </label>
      {conflict && <details open><summary>Version actuelle sur disque</summary><pre>{detail.data.content}</pre></details>}
      <div className="action-buttons">
        <button disabled={busy || !draft || conflict}>Enregistrer le Markdown</button>
        {conflict && !detail.isFetching && <button type="button" onClick={() => {
          if (draft) setDraft({...draft, sha256: detail.data.sha256})
          setConflict(false)
          setError('')
        }}>Conserver ma saisie après comparaison</button>}
      </div>
      {error && <p role="alert">{error}</p>}
      {status && <p role="status">{status}</p>}
    </form>}
    {detail.data && <ExportPanel kind={kind} code={code} />}
  </section>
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
          {prompts.data?.actions.map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
        </select>
      </label>
      <label>Mandats facultatifs
        <select multiple value={mandateCodes} onChange={event => change(event, setMandateCodes)} size={4}>
          {mandates.data?.actions.filter(row => row.mode === 'run').map(row => <option key={row.code} value={row.code}>{row.code} — {row.label}</option>)}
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

function ExportPanel({kind, code}: {kind: Kind; code: string}) {
  const settings = useQuery({queryKey: ['action-export-settings'], queryFn: () => api<{destination: string}>('actions/export/settings')})
  const [destination, setDestination] = useState<string>()
  const [mode, setMode] = useState<ExportMode>('revised')
  const [preview, setPreview] = useState<ExportResult>()
  const [overwrite, setOverwrite] = useState<string[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const target = destination ?? settings.data?.destination ?? ''

  async function submit(apply: boolean) {
    setError('')
    setBusy(true)
    try {
      const result = await api<ExportResult>('actions/export', {type: kind, mode, destination: target,
        codes: mode === 'selection' && code ? [code] : [], preview: apply ? preview?.preview : '', overwrite})
      setPreview(result)
      setOverwrite([])
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Échec de l’export.')
    } finally {
      setBusy(false)
    }
  }
  async function remember() {
    setError('')
    setBusy(true)
    try {
      await api('actions/export/settings', {destination: target})
      await settings.refetch()
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Le dossier n’a pas été enregistré.')
    } finally {
      setBusy(false)
    }
  }
  return <section className="action-panel">
    <h2>Exporter les fichiers Markdown</h2>
    <form onSubmit={event => {event.preventDefault(); void submit(false)}}>
      <label>Dossier de destination<input value={target} onChange={event => {
        setDestination(event.target.value); setPreview(undefined)
      }} required /></label>
      <label>Périmètre
        <select value={mode} onChange={event => {
          const value = event.target.value
          if (value === 'revised' || value === 'all' || value === 'selection') setMode(value)
          setPreview(undefined)
        }}>
          <option value="revised">Révisions actives</option>
          <option value="all">Référentiel complet</option>
          {code && <option value="selection">{code}</option>}
        </select>
      </label>
      <div className="action-buttons">
        <button disabled={busy || !target}>Prévisualiser</button>
        <button type="button" disabled={busy || !target} onClick={() => void remember()}>Enregistrer le dossier</button>
      </div>
    </form>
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
