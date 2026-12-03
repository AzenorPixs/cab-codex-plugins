import {useMemo, useState, type ReactNode} from 'react'

type Section = {title: string; level: number; headingStart: number; start: number; end: number; children: Section[]}

function markdownSections(content: string) {
  const roots: Section[] = []
  const stack: Section[] = []
  let previous: Section = {title: 'Introduction', level: 0, headingStart: 0, start: 0, end: 0, children: []}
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
            level: heading[1].length, headingStart: offset, start: offset + line.length, end: content.length, children: []}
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

function gitignoreSections(content: string): Section[] {
  const sections: Section[] = [{title: 'Introduction', level: 0, headingStart: 0, start: 0, end: content.length, children: []}]
  const headings = /^# -+[ \t]*\r?\n# ([^\r\n]+)\r?\n# -+[ \t]*\r?(?:\n|$)|^# ([^\r\n]+)\r?\n(?=[^#\s])/gm
  for (const match of content.matchAll(headings)) {
    sections[sections.length - 1].end = match.index
    sections.push({title: (match[1] ?? match[2]).trim(), level: 1,
      headingStart: match.index, start: match.index + match[0].length, end: content.length, children: []})
  }
  return sections.length > 1 && !content.slice(0, sections[0].end).trim() ? sections.slice(1) : sections
}

export function useDocumentSections(content: string, format: 'markdown' | 'gitignore' = 'markdown') {
  const [selection, setSelection] = useState<number[]>([])
  const roots = useMemo(() => format === 'markdown' ? markdownSections(content) : gitignoreSections(content), [content, format])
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
  function select(depth: number, index: number) {
    setSelection([...Array.from({length: depth}, (_, level) => selection[level] ?? 0), index])
  }
  return {groups, selected, select}
}

export function DocumentSectionTabs({groups, select, leading}: Pick<ReturnType<typeof useDocumentSections>, 'groups' | 'select'> & {
  leading?: ReactNode
}) {
  return groups.map(({sections: siblings, selected: active}, depth) =>
      <nav className="table-tabs action-markdown-tabs" key={depth} aria-label={`Sections Markdown, niveau ${siblings[0].level || 1}`}>
        {depth === 0 && leading}
        {siblings.map((section, index) => {
          const letters = Array.from(section.title)
          return <button key={section.start} type="button" title={section.title} aria-label={section.title}
            aria-current={active === section ? 'page' : undefined}
            onClick={() => select(depth, index)}>
            {letters.length > 12 ? letters.slice(0, 12).join('') + '…' : section.title}
          </button>
        })}
      </nav>)
}
