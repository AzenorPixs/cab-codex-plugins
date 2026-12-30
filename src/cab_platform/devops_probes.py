"""Sondes bornées du contexte hôte et des bancs de test DEVOPS."""

import os
from pathlib import Path
import re
import subprocess
import uuid

from .paths import RUNTIME, atomic_json, read_json
from .devops_settings import LXC_KEYS, valid_setting

DEFAULT_IMAGE = 'debian:stable-slim'
DOCKER_SOCKET = '/var/run/docker.sock'
TPM_ACCESS = """for p in /dev/tpmrm[0-9]* /dev/tpm[0-9]*; do
    if [ -c "$p" ] && (exec 3<>"$p") 2>/dev/null; then
        printf 'TPM_OK\\n'; exit 0
    fi
done
printf 'TPM_NOK\\n'
"""
LXC_PROBE = """if grep -qx 'ID=debian' /etc/os-release; then
    printf 'Debian '; head -n 1 /etc/debian_version
fi
""" + TPM_ACCESS


def execute(argv, *, seconds=10, env=None, account=None):
    environment = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', **(env or {})}
    try:
        return subprocess.run(
            ['/usr/bin/timeout', '--kill-after=1s', f'{seconds}s', *map(str, argv)],
            env=environment, cwd='/', **(account or {}), capture_output=True,
            text=True, encoding='utf-8', timeout=seconds + 2,
        )
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def environment(result):
    if result is None:
        return 'Non vérifiable'
    value = result.stdout.strip()
    if result.returncode == 1 and value == 'none' and not result.stderr.strip():
        return 'Machine physique'
    if result.returncode != 0:
        return 'Non vérifiable'
    if value == 'lxc':
        return 'Conteneur LXC'
    if value == 'docker':
        return 'Conteneur Docker'
    if value in {'kvm', 'qemu', 'vmware', 'microsoft', 'oracle', 'xen', 'bhyve', 'parallels',
                 'bochs', 'acrn', 'powervm', 'zvm', 'amazon', 'apple', 'uml', 'google', 'sre'}:
        return 'Machine virtuelle'
    return value if re.fullmatch(r'[a-z0-9-]{1,32}', value) else 'Non vérifiable'


def initialize_environment():
    value = environment(execute(['/usr/bin/systemd-detect-virt'], seconds=5))
    atomic_json(RUNTIME / 'devops-environment.json', {'environment': value})


def active_environment():
    return read_json(RUNTIME / 'devops-environment.json', {}).get('environment', 'Non vérifiable')


def tpm_status(result):
    if result is None:
        return 'NOK (sonde indisponible)'
    if result.returncode != 0:
        return 'NOK (sonde échouée)'
    return 'OK' if 'TPM_OK' in result.stdout.splitlines() else 'NOK (périphérique inaccessible)'


def docker_tpm(binary, device, image=DEFAULT_IMAGE):
    if not binary or not Path(DOCKER_SOCKET).exists():
        return 'Indisponible (Docker local absent)'
    prefix = (binary, '--host', 'unix://' + DOCKER_SOCKET)
    observed = execute((*prefix, 'image', 'inspect', '--format', '{{.Id}}', image))
    if observed is None or observed.returncode != 0:
        return 'Indisponible (image de test ou moteur Docker)'
    name = 'cab-devops-tpm-' + uuid.uuid4().hex
    access = ('--device', f'{device}:{device}:rw') if device else ()
    try:
        result = execute((*prefix, 'run', '--name', name, '--rm', '--pull=never',
                          '--network=none', *access, '--entrypoint', '/bin/sh',
                          image, '-c', TPM_ACCESS), seconds=15)
        return tpm_status(result)
    finally:
        execute((*prefix, 'rm', '-f', name), seconds=5)


def lxc_observation(values, options):
    if not all(values.get(key) and valid_setting(key, values[key]) for key in LXC_KEYS):
        return 'Environnement Debian non vérifié', 'Indisponible (accès LXC non configuré)'
    result = execute((
        '/usr/bin/sshpass', '-e', '/usr/bin/ssh', '-F', '/dev/null',
        '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=5',
        '-o', 'NumberOfPasswordPrompts=1', '-T', '-l', values['LXC_USER'],
        '--', values['LXC_IP'], LXC_PROBE,
    ), seconds=12, env={'SSHPASS': values['LXC_PASSWORD'], 'HOME': options['home']},
        account=options['account'])
    if result is None or result.returncode != 0:
        return 'Environnement Debian non vérifié', 'Indisponible (accès SSH au LXC)'
    version = next((line for line in result.stdout.splitlines()
                    if re.fullmatch(r'Debian [0-9]+(?:\.[0-9]+)*', line)), 'Environnement Debian non vérifié')
    return version, tpm_status(result)
