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

export type MarkdownDraft = {
  content: string; sha256: string; version: string; publicationVariables?: Record<string, string>
}

type PublicationFields = {
  sections: {heading: string; key: string}[]
  values: Record<string, string[]>
}

function publicationKey(publication: PublicationFields, headings: string[], selected: number) {
  const match = publication.sections.find(section => section.heading === headings[selected])
  if (match) return match.key
  if (headings.length !== publication.sections.length) return undefined

  // Keep the remaining assignments when a language heading is renamed.
  const unassigned = publication.sections.filter(section => !headings.includes(section.heading))
  const index = headings.slice(0, selected).filter(heading =>
    !publication.sections.some(section => section.heading === heading)).length
  return unassigned[index]?.key
}

export function ActionMarkdown({code, label, version, sha256, content, readOnly, busy, error, conflict, status, onSave, onReload, template}: {
  code: string; label: string; version: string; sha256: string; content: string; readOnly: boolean
  busy: boolean; error: string; conflict: boolean; status: string
  onSave: (draft: MarkdownDraft) => void; onReload: () => void
  template?: {format: 'markdown' | 'gitignore'; home: ReactNode; publication?: PublicationFields; documentAction?: ReactNode; showDisabledSave?: boolean}
}) {
  const [base, setBase] = useState<{content: string; sha256: string; version: string}>()
  const [changes, setChanges] = useState<Record<number, {end: number; text: string}>>({})
  const [publicationChanges, setPublicationChanges] = useState<Record<string, string>>({})
  const [confirm, setConfirm] = useState(false)
  const [fullDraft, setFullDraft] = useState<MarkdownDraft>()
  const editor = useRef<HTMLElement>(null)
  const document = base?.content ?? content
  const source = template ? document : document.replace(metadata, '')
  const {groups, selected, select} = useDocumentSections(source, template?.format)
  const updates = Object.entries(changes).sort(([left], [right]) => Number(right) - Number(left))
  const markdown = updates.reduce((result, [start, {end, text}]) => {
    const separator = text && end < source.length && !text.endsWith('\n') ? '\n' : ''
    return result.slice(0, Number(start)) + text + separator + result.slice(end)
  }, source)
  const words = markdown.match(/[\p{L}\p{N}]+(?:[’'-][\p{L}\p{N}]+)*/gu)?.length ?? 0
  const tokens = Math.ceil(new TextEncoder().encode(markdown).length / 4)
  const start = selected.headingStart
  const body = source.slice(start, selected.end)
  const value = changes[start]?.text ?? body
  const saveLabel = template ? 'Enregistrer le Modèle' : 'Enregistrer le Markdown'
  const fullDocument = template ? 'Modèle intégral' : 'Markdown intégral'
  const publication = template?.publication
  const publicationGroup = groups.find(group =>
    group.sections[0]?.level === 2 && group.sections.includes(group.selected))
  const publicationLanguage = publication && publicationGroup ?
    publicationKey(publication, publicationGroup.sections.map(section => section.title),
      publicationGroup.sections.indexOf(publicationGroup.selected)) : undefined
  const publicationDirty = Object.keys(publicationChanges).length > 0
  const publicationVariables = publication && publicationDirty ? Object.fromEntries(
    Object.entries(publication.values).map(([key, values]) =>
      [key, publicationChanges[key] ?? values.join(',')])) : undefined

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
    setPublicationChanges({})
    if (error) onReload()
  }

  function edit(text: string) {
    setBase(base ?? {content, sha256, version})
    setChanges(previous => {
      const next = {...previous}
      if (text === body) delete next[start]
      else next[start] = {end: selected.end, text}
      return next
    })
  }

  function editPublication(language: string, value: string) {
    setBase(base ?? {content, sha256, version})
    setPublicationChanges(previous => {
      const next = {...previous}
      if (value === publication?.values[language]?.join(',')) delete next[language]
      else next[language] = value
      return next
    })
  }

  const sectionEditor = (template || value.trim() || changes[start]) &&
    <textarea aria-label={template ? selected.title : `Markdown · ${selected.title}`}
      value={value} readOnly={readOnly || Boolean(template && busy)}
      onChange={event => edit(event.target.value)} spellCheck={false} />

  const tabs = <DocumentSectionTabs groups={groups} select={select} leading={template?.home} />
  return <section className="action-markdown" ref={editor}>
    {template && tabs}
    <div className="action-markdown-header">
      <h1>{code}{label && ` - ${label}`}</h1>
      {!template && <div className="action-markdown-metrics">
        <span>Version {base?.version || version || '—'}</span>
        <span>{words} {words === 1 ? 'mot' : 'mots'}</span>
        <span title="Estimation à partir de la taille du Markdown en UTF-8">≈ {tokens} tokens</span>
      </div>}
    </div>
    <div className="action-buttons">
      <button type="button" disabled={busy} onClick={() =>
        setFullDraft({content: markdown, sha256: base?.sha256 ?? sha256,
          version: base?.version ?? version, publicationVariables})}>
        Ouvrir {code}
      </button>
      {template?.documentAction}
    </div>
    {!template && tabs}
    {readOnly && !template && <p>Dans la corbeille · Lecture seule</p>}
    {publication ? <div className="template-publication-panel">
      {sectionEditor}
      {publicationLanguage && <label className="template-publication-field">
        <span>Variables de publication</span>
        <input type="text" spellCheck={false} maxLength={1024} readOnly={readOnly || busy}
          value={publicationChanges[publicationLanguage] ?? publication.values[publicationLanguage]?.join(',') ?? ''}
          onChange={event => editPublication(publicationLanguage, event.target.value)} />
      </label>}
    </div> : sectionEditor}
    {(!readOnly || template?.showDisabledSave) && <footer className="action-buttons">
      <button type="button" disabled={readOnly || (!updates.length && !publicationDirty) || busy} onClick={() => {
        if (template && base) onSave({content: markdown, sha256: base.sha256, version, publicationVariables})
        else setConfirm(true)
      }}>{saveLabel}</button>
      {status && <span role="status">{status}</span>}
      {template && error && !fullDraft && <span role="alert">{error}</span>}
      {template && conflict && <button type="button" disabled={busy} onClick={cancel}>Abandonner le brouillon et recharger</button>}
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
    {fullDraft && <ActionOverview title={`${fullDocument} · ${code}`} busy={busy} error={error}
      fullScreen submitLabel={readOnly ? null : template ? saveLabel : 'Modifier'}
      onCancel={() => {setFullDraft(undefined); if (error) onReload()}}
      onConfirm={event => {
        event.preventDefault()
        if (readOnly) return
        const values = new FormData(event.currentTarget)
        const nextContent = values.get('content')
        const nextVersion = template ? version : values.get('version')
        if (typeof nextContent === 'string' && typeof nextVersion === 'string')
          onSave({content: nextContent, sha256: fullDraft.sha256, version: nextVersion,
            publicationVariables: fullDraft.publicationVariables})
      }}>
      <textarea name="content" aria-label={fullDocument} defaultValue={fullDraft.content}
        spellCheck={false} readOnly={readOnly || busy} />
      {!readOnly && !template && <ActionVersionField version={fullDraft.version || '0.0.1'} />}
      {conflict && !template && <p>Annulez pour afficher la révision actuelle du fichier.</p>}
    </ActionOverview>}
  </section>
}
