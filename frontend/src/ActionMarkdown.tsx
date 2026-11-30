import {useEffect, useLayoutEffect, useMemo, useRef, useState, type FormEvent, type ReactNode} from 'react'

type Section = {title: string; level: number; start: number; end: number; children: Section[]}
const metadata = /\n<!-- cab-action-metadata \{[^\r\n]*\} -->\n?$/

function markdownSections(content: string) {
  const roots: Section[] = []
  const stack: Section[] = []
  let previous: Section = {title: 'Introduction', level: 0, start: 0, end: 0, children: []}
  let offset = 0
  let fence: string | undefined
  let frontMatter = false
  for (const line of content.match(/[^\n]*\n|[^\n]+$/g) ?? []) {
    const trimmed = line.trim()
    if (offset === 0 && trimmed === '---') frontMatter = true
    else if (frontMatter && (trimmed === '---' || trimmed === '...')) frontMatter = false
    else if (!frontMatter) {
      const delimiter = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line.trimEnd())
      if (fence) {
        if (delimiter && delimiter[1][0] === fence[0] && delimiter[1].length >= fence.length &&
          !delimiter[2].trim()) fence = undefined
      } else if (delimiter && (delimiter[1][0] === '~' || !delimiter[2].includes('`'))) {
        fence = delimiter[1]
      } else {
        const heading = /^ {0,3}(#{1,4})[ \t]+(.+)$/.exec(line.trimEnd())
        if (heading) {
          previous.end = offset
          if (previous.level === 0 && content.slice(0, offset).trim()) roots.push(previous)
          const section: Section = {title: heading[2].replace(/[ \t]+#+$/, '').trim() || 'Sans titre',
            level: heading[1].length, start: offset + line.length, end: content.length, children: []}
          while (stack.length && stack[stack.length - 1].level >= section.level) stack.pop()
          const parent = stack[stack.length - 1]
          const siblings = parent?.children ?? roots
          siblings.push(section)
          stack.push(section)
          previous = section
        }
      }
    }
    offset += line.length
  }
  previous.end = content.length
  if (!roots.length) roots.push(previous)
  return roots
}

export function ActionOverview({title, children, busy, error, onConfirm, onCancel}: {
  title: string; children: ReactNode; busy: boolean; error: string
  onConfirm: (event: FormEvent<HTMLFormElement>) => void; onCancel: () => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => { dialog.current?.showModal() }, [])
  return <dialog ref={dialog} className="lifecycle-dialog action-overview" aria-label={title}
    onCancel={event => {event.preventDefault(); if (!busy) onCancel()}}>
    <form onSubmit={onConfirm}>
      <h2>{title}</h2>
      {children}
      {error && <p role="alert">{error}</p>}
      <div className="form-actions">
        <button disabled={busy}>Valider</button>
        <button type="button" disabled={busy} onClick={onCancel}>Annuler</button>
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
  const [selection, setSelection] = useState<number[]>([])
  const [changes, setChanges] = useState<Record<number, {end: number; text: string}>>({})
  const [confirm, setConfirm] = useState(false)
  const editor = useRef<HTMLElement>(null)
  const source = (base?.content ?? content).replace(metadata, '')
  const roots = useMemo(() => markdownSections(source), [source])
  const updates = Object.entries(changes).sort(([left], [right]) => Number(right) - Number(left))
  const markdown = updates.reduce((result, [start, {end, text}]) => {
    const separator = text && end < source.length && !text.endsWith('\n') ? '\n' : ''
    return result.slice(0, Number(start)) + text + separator + result.slice(end)
  }, source)
  const words = markdown.match(/[\p{L}\p{N}]+(?:[’'-][\p{L}\p{N}]+)*/gu)?.length ?? 0
  const tokens = Math.ceil(new TextEncoder().encode(markdown).length / 4)
  const groups: {sections: Section[]; selected: Section}[] = []
  let sections = roots
  let selected = roots[0]
  for (let depth = 0; sections.length; depth++) {
    const active = sections[selection[depth] ?? -1] ?? (depth === 0 ? sections[0] : undefined)
    groups.push({sections, selected: active ?? selected})
    if (!active) break
    selected = active
    sections = active.children
  }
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
    <header className="action-markdown-header">
      <h1>{code}{label && ` - ${label}`}</h1>
      <span>Version {base?.version || version || '—'}</span>
      <span>{words} {words === 1 ? 'mot' : 'mots'}</span>
      <span title="Estimation à partir de la taille du Markdown en UTF-8">≈ {tokens} tokens</span>
    </header>
    {groups.map(({sections: siblings, selected: active}, depth) =>
      <nav className="table-tabs action-markdown-tabs" key={depth} aria-label={`Sections Markdown, niveau ${siblings[0].level || 1}`}>
        {siblings.map((section, index) => {
          const letters = Array.from(section.title)
          return <button key={section.start} type="button" title={section.title} aria-label={section.title}
            aria-current={active === section ? 'page' : undefined}
            onClick={() => setSelection([...Array.from({length: depth}, (_, level) => selection[level] ?? 0), index])}>
            {letters.length > 12 ? letters.slice(0, 12).join('') + '…' : section.title}
          </button>
        })}
      </nav>)}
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
  </section>
}
