"""Résolution des invocations PROMPT à partir du catalogue CAB."""

import re

CATALOG_CODE = re.compile(r'[A-Z0-9][A-Z0-9_.:-]{0,79}')
RUN_CODE = re.compile(r'(1)?(CISMP?)([1-9][0-9]*)')
ALIASES = {'GCM': 'GSCM', 'GCMP': 'GSCMP'}
CHANGE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}')
REFACTORING = {'RCF': 'direct', 'RCFP': 'piloté'}


class PromptError(ValueError):
    """L’invocation ne désigne pas une procédure exécutable."""

    def __init__(self, code: str, status: int = 400):
        super().__init__(code)
        self.status = status


def dispatch(argument, project_root, list_prompts, get_prompt, *, change=None):
    result = {'argument': argument, 'project_root': project_root}
    if argument in REFACTORING:
        if not isinstance(change, str) or not CHANGE.fullmatch(change) or change == 'archive':
            raise PromptError('prompt-change-required')
        result['change'] = change
    elif change is not None:
        raise PromptError('prompt-change-not-supported')
    if argument == 'LIST':
        return {**result, 'mode': 'list', 'status': 'listed', 'entries': list_prompts()}

    variant = RUN_CODE.fullmatch(argument)
    if variant:
        prefix, canonical, number = variant.groups()
        run = canonical + number
        single = prefix == '1'
    else:
        if (not CATALOG_CODE.fullmatch(argument) or argument in {'CISMP', '1CISM', '1CISMP'}
                or re.match(r'(?:1)?CISMP?[0-9]', argument)):
            raise PromptError('prompt-code-invalid')
        canonical = ALIASES.get(argument, argument)
        run = None
        single = False

    row = get_prompt(canonical)
    if row['status'] != 'active':
        raise PromptError('action-not-active', 409)
    if not row['version'] or not row['sha256'] or not row['content'].strip():
        raise PromptError('prompt-revision-invalid', 409)
    mode = row['mode']
    expected = {'CISM': 'direct', 'CISMP': 'piloté', 'RDB': 'direct', **REFACTORING}
    if mode not in {'direct', 'piloté'} or mode != expected.get(canonical, mode):
        raise PromptError('prompt-mode-invalid', 409)

    return {**result, 'mode': 'execute', 'status': 'ready', 'canonical': canonical,
            'catalog_mode': mode, 'protocol': mode,
            'version': row['version'], 'sha256': row['sha256'], 'prompt_text': row['content'],
            'run': run, 'max_changes': 1 if single or canonical in REFACTORING else None,
            'finish_actions': ['complete_change', 'archive', 'statistics', 'stop_coding_session']
            if single else []}
