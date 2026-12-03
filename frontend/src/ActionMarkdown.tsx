import {useEffect, useLayoutEffect, useRef, useState, type FormEvent, type ReactNode} from 'react'

import {DocumentSectionTabs, useDocumentSections} from './DocumentSections'

const metadata = /\n<!-- cab-action-metadata \{[^\r\n]*\} -->\n?$/

export function ActionOverview({title, children, busy, error, onConfirm, onCancel,
  fullScreen = false, submitLabel = 'Valider'}: {
  title: string; children: ReactNode; busy: boolean; error: string
  fullScreen?: boolean; submitLabel?: string | null
  onConfirm: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const element = dialog.current
    element?.showModal()
    return () => element?.close()
  }, [])
  return <dialog ref={dialog} className={`lifecycle-dialog action-overview${fullScreen ? ' action-overview-full' : ''}`} aria-label={title}
    onCancel={event => {event.preventDefault(); if (!busy) onCancel()}}>
    <form onSubmit={onConfirm}>
      <h2>{title}</h2>
      {children}
      {error && <p role="alert">{error}</p>}
      <div className="form-actions">
        {submitLabel && <button disabled={busy}>{submitLabel}</button>}
        <button type="button" disabled={busy} onClick={onCancel}>{submitLabel ? 'Annuler' : 'Fermer'}</button>
      </div>
    </form>
  </dialog>
}

export function ActionVersionField({version}: {version: string}) {
  return <label>Version<input name="version" defaultValue={version} maxLength={80}
    pattern={'(?:0|[1-9][0-9]*)\\.(?:0|[1-9][0-9]*)\\.(?:0|[1-9][0-9]*)'} required /></label>
}

export type MarkdownDraft = {content: string; sha256: string; version: string}

export function ActionMarkdown({code, label, version, sha256, content, readOnly, busy, error, conflict, status, onSave, onReload}: {
  code: string; label: string; version: string; sha256: string; content: string; readOnly: boolean
  busy: boolean; error: string; conflict: boolean; status: string
  onSave: (draft: MarkdownDraft) => void; onReload: () => void
}) {
  const [base, setBase] = useState<{content: string; sha256: string; version: string}>()
  const [changes, setChanges] = useState<Record<number, {end: number; text: string}>>({})
  const [confirm, setConfirm] = useState(false)
  const [fullDraft, setFullDraft] = useState<MarkdownDraft>()
  const editor = useRef<HTMLElement>(null)
  const source = (base?.content ?? content).replace(metadata, '')
  const {groups, selected, select} = useDocumentSections(source)
  const updates = Object.entries(changes).sort(([left], [right]) => Number(right) - Number(left))
  const markdown = updates.reduce((result, [start, {end, text}]) => {
    const separator = text && end < source.length && !text.endsWith('\n') ? '\n' : ''
    return result.slice(0, Number(start)) + text + separator + result.slice(end)
  }, source)
  const words = markdown.match(/[\p{L}\p{N}]+(?:[’'-][\p{L}\p{N}]+)*/gu)?.length ?? 0
  const tokens = Math.ceil(new TextEncoder().encode(markdown).length / 4)
  const body = source.slice(selected.start, selected.end)
  const value = changes[selected.start]?.text ?? body

  useLayoutEffect(() => {
    const element = editor.current
    if (!element) return
    const resize = () => element.style.setProperty('--action-editor-top', `${element.getBoundingClientRect().top + window.scrollY}px`)
    const observer = new ResizeObserver(resize)
    if (element.parentElement) observer.observe(element.parentElement)
    window.addEventListener('resize', resize)
    resize()
    return () => { observer.disconnect(); window.removeEventListener('resize', resize) }
  }, [])

  function cancel() {
    setConfirm(false)
    setBase(undefined)
    setChanges({})
    if (error) onReload()
  }

  function edit(text: string) {
    setBase(base ?? {content, sha256, version})
    setChanges(previous => {
      const next = {...previous}
      if (text === body) delete next[selected.start]
      else next[selected.start] = {end: selected.end, text}
      return next
    })
  }

  return <section className="action-markdown" ref={editor}>
    <div className="action-markdown-header">
      <h1>{code}{label && ` - ${label}`}</h1>
      <div className="action-markdown-metrics">
        <span>Version {base?.version || version || '—'}</span>
        <span>{words} {words === 1 ? 'mot' : 'mots'}</span>
        <span title="Estimation à partir de la taille du Markdown en UTF-8">≈ {tokens} tokens</span>
      </div>
    </div>
    <div className="action-buttons">
      <button type="button" disabled={busy} onClick={() =>
        setFullDraft({content: markdown, sha256: base?.sha256 ?? sha256, version: base?.version ?? version})}>
        Ouvrir {code}
      </button>
    </div>
    <DocumentSectionTabs groups={groups} select={select} />
    {readOnly && <p>Dans la corbeille · Lecture seule</p>}
    {value.trim() || changes[selected.start] ? <textarea aria-label={`Markdown · ${selected.title}`}
      value={value} readOnly={readOnly} onChange={event => edit(event.target.value)} spellCheck={false} /> : null}
    {!readOnly && <footer className="action-buttons">
      <button type="button" disabled={!updates.length || busy} onClick={() => setConfirm(true)}>Enregistrer le Markdown</button>
      {status && <span role="status">{status}</span>}
    </footer>}
    {confirm && <ActionOverview title="Enregistrer le Markdown" busy={busy} error={error}
      onCancel={cancel} onConfirm={event => {
        event.preventDefault()
        const next = new FormData(event.currentTarget).get('version')
        if (base && typeof next === 'string') onSave({content: markdown, sha256: base.sha256, version: next})
      }}>
      <ActionVersionField version={base?.version || version || '0.0.1'} />
      {conflict && <p>Annulez pour afficher la révision actuelle du fichier.</p>}
    </ActionOverview>}
    {fullDraft && <ActionOverview title={`Markdown intégral · ${code}`} busy={busy} error={error}
      fullScreen submitLabel={readOnly ? null : 'Modifier'}
      onCancel={() => {setFullDraft(undefined); if (error) onReload()}}
      onConfirm={event => {
        event.preventDefault()
        if (readOnly) return
        const values = new FormData(event.currentTarget)
        const nextContent = values.get('content')
        const nextVersion = values.get('version')
        if (typeof nextContent === 'string' && typeof nextVersion === 'string')
          onSave({content: nextContent, sha256: fullDraft.sha256, version: nextVersion})
      }}>
      <textarea name="content" aria-label="Markdown intégral" defaultValue={fullDraft.content}
        spellCheck={false} readOnly={readOnly || busy} />
      {!readOnly && <ActionVersionField version={fullDraft.version || '0.0.1'} />}
      {conflict && <p>Annulez pour afficher la révision actuelle du fichier.</p>}
    </ActionOverview>}
  </section>
}
