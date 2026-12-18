"""Référentiels Markdown du catalogue Actions et leur projection PostgreSQL."""

import fcntl
import hashlib
import json
import os
import stat
import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.db import transaction

from .action_integrations import PROTECTED_MANDATES, installations_ready_for_purge
from .action_version import VERSION, initial_index_versions, initial_version, markdown_version, with_version
from .core.commands import Refused, require
from .core.models import ActionMarkdown, CatalogAction
from .paths import STATE, private_dir
from .prompt_dispatch import CATALOG_CODE as CODE
from .prompt_dispatch import execution_paths


BUNDLED = Path('/usr/share/cab')
FOLDERS = {'prompt': 'prompts', 'mandat': 'mandats'}
MAX_FILE_BYTES = 2 * 1024 * 1024
ACTIVE, INACTIVE, DELETED = 'active', 'inactive', 'Delete'
METADATA = re.compile(r'\n<!-- cab-action-metadata (\{[^\r\n]*\}) -->\n?\Z')
WORD = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*")
DISTRIBUTED_PREVIOUS_DOCUMENTS = {
    'prompt': {
        'ACL.md': (
            '1570c0d2e9fa4e724b0fa43e42088f21bd4cb7fd487a133d02754be9e166a13b',
            '743675af7f9d31abca29640bbcd6807a417458bc97d3c7287336e2b699973b3d',
        ),
        'ACSM.md': (
            '0f2f4c33a9218103d11fbdbd3969679fe623203ff87b4989d3568d97d61c4d18',
            '5cd252a9fa139858e619c5a35b2ffb0eb9fc13f540e3b7e9eef1529a595a22aa',
        ),
        'ACSMP.md': (
            '4f288e3cb0af2e6a6b2a991771205849373ae336463755b9de7c91b2ed3b41a1',
            'af5acd977036258b5df33056d718e55b3064b1a0d38cbda8f9641610f38ea27d',
        ),
        'ACSP.md': (
            'bae8cbe93f5a96878b5a0defdd99e88aade4ee4ce0ee8ab210c77dcc5a2441bd',
            '6f35bcefbf283c7f6a575cb56431924f3c851a52d0d5d28028960b1dd261cabe',
            'd2ca2bba594100962c6a94f5ff3b208b1278385a177b8eabdd4181190eca6d08',
        ),
        'CGP.md': (
            '06e6bd93b9f95f6f89a69ea45b347320da2f3b37c989b3d8f57bf93b9ea44fde',
            'ea498af0970d2ae90c96c7cdd9bb8beb5cbcf7ed438cb0573512285768ab2471',
        ),
        'CISM.md': (
            'd2428d616ed205db55293f797136cdce8cca445b7cf397802855e5ac0b11c295',
            '479941d0d4b1ee0e8c4fcdd2f309dd84bf239109af06a23551cbc7ce6b043023',
            '9d4bf21dfdf19820385b153a9877f87a00ada00de953a54d18f03f6a7ac29938',
            '730516e722121ed5126502513a0868a82ade3a0d66ba86d454ef77b111263d16',
        ),
        'CISMP.md': (
            '4263ea73650e9e32afc9e734943728969128f663650c1a49071300d25412af98',
            '6d104faad7fded2eb78bbf8b387b46c082b0583adcb946202f184bd00efa0455',
            '5f8c45c736eb9599d2d5316970bfbb4c7c30d22f2624fc601097aee7ee9265e5',
            '8bed164135905d7d8292a1a5f66c994a9fbbb1891a9c82bfd37635c71a2e4066',
        ),
        'DOP.md': (
            '103c4a16a30a6a8e0f243dfbdc02582b454e1309e0aa1fb68ace0a7a13635689',
            'bdd7860bb85f560e2411d59929eaf93dfaccbc9b7af07d27f9000694210c0755',
            '010ab717709a2c062bcb94970c0bf47f7eddf167c853fc63bb87102718a76e03',
            '270c124edc30dc29b7369ef26f2dab8c2c9557c0c6e8852f9075e607909b87c1',
            '55d1eaa5208a79e7a2aedf6aff405b9763ac6b458559df237394d7d6e29c87d1',
            'e9b3d18a74f89fa763d12e1c839b46fd3548c19e2b1c1f9c06080a103c27f225',
            '4edacf523b740f932fe4c1ec9ad12883e3635f531b8b05ed416108501edc9b98',
            'd66fc54ed3871430b0bb26c36f531063f6ada75b2e887b0e1e7110dae058ce64',
            'a2f9ef3cea5a4f37aef477ff6ab1c069eab98ffbd972345b7d7ab057a5d7022a',
        ),
        'DOPP.md': (
            '99fab8125678a4e9ffbf13ced71d7da1e031993f990e46965fe1125530658513',
            '8063ec21e318afa981edca43b1ccb4bb70a85beb0d90629a73511845d3ae430d',
            '8138f7900c56858e196f3059458282167c675a98a215fdecc5cc79c6ffb31d60',
            '47f0975680759d90135d7d5f736a7af652b0fb5cf36366b2d3c3b7aa0f138861',
            'fd54c396f407bc747d7f0cd43b76b3866a2ec1f97525eb205595ba4af485c56e',
            'd8b359ac3dc9b16491bb541954bd0fb34caa7edda1b3559f4b3577de30796b67',
            '2c4d45ea06a5ea50a9590f3cd62abc10ca14182a7e594535e9818b7ddb632739',
            '25a138a37b5c773e239a1a87a7b81a298e0fcfc2430d2836df757742480f04d6',
            '35216d66a4f26f7239484783e28459b678b3d75f8c73f24952dd05cba6086060',
        ),
        'EDP.md': (
            '1cd04b2d4823eceecc6f4a5e14dd976f758e9a27adaa9082c98797b6772a0819',
            '53e99cb73345b52b72ae65fb5db1937a61d5343341d6b9370bc00dd2a77e2111',
            '124d0a1a1dab369e9563506fa26ea3bf56db67b2a7f184e25bd8da41122b43aa',
            '2de2835fb5918f4aac55bf6a7b5b448dbf08ceb610604bae73883723ad6cc2db',
            '16d84fc32c0f4afacb99b6dc144acddd10564de11e3ba1f6ed60ea17856585f0',
        ),
        'FCM.md': (
            'edb9ed89c71f42181e9d5cbc3a213d4d82aba649c4d8787869fbc3c9f52dde1b',
            'c887a429765164d7761883bf7198e48a5668772a5810586830ca65efcdd5beac',
            '303ffab223ce82af00d3a58924e1b1ccfb345fe4622a33df483ccd8155a0c4b0',
            'a7394ac36da9fe0c61d899035313368035e27a25f92195a94e790c5001481405',
            '4333d3c016a56b740efe7b6c133efd903259da9ce8df85bfb11f2e325ef74b60',
        ),
        'FCMP.md': (
            'c784fb104486797a9567a788a00de303fb96e15dc3c9f61efbd19717cccfde0e',
            '3439c51b4e2f17f8744c796a4dc507b6dcfd1ac413ec3a6886e2244ee94e2376',
            '3d39c9a8228fc0a64c55b4c52d64f46e9d6bdfe929fdf65cca0fdd25805b4e50',
            '9cba34fadf27fcfa324c091b1781c031e3e420ef77e92ffc9071d410cc21497f',
        ),
        'GSCM.md': (
            '2080200c632e8b6e6f3f4521fc1e644e9ba84241429bc12d55b0f878f14cf9df',
            'f499a73c8f6d2c120fe9422f395b7b43da7227c4a9eda1dc100993b0be9e288f',
            '73f6cb3fe4fffbc017b8c42b1b52bd076089c62d5c39bad280302a3f2589d0cf',
            '314c09eb26aa2f34888becac41a933dd72fb9757e5f42addeb02eb5bade23599',
        ),
        'GSCMP.md': (
            'c5913c55509153c32858f74369dbbcebb39da3be9f33524cd64944f766437b9d',
            'b33bb459cd48ec82cb374bb580971e8832f2230e635ff94d76cfc2fc7ac92923',
            '07df803ffb2eb8409c40890e294459a0cef1c0b881cf7ade3973807d226a21c4',
        ),
        'IDP.md': (
            'f973e79077b4ce177d019932fa5568a43c4a2714b77242f314efce5e56e3e201',
        ),
        'SIP.md': (
            'f99d4392269c5b077ba4e226c2d124d88975001995b54549000cf9c93f775c49',
        ),
        'CSP.md': (
            '6846ac5377074392a36debb0f695550cee585a23acbdf6cee2c8ed6603a508e1',
        ),
        'DIC.md': (
            '17835f9d7156301977d4e87af725034055960b8f8cfe9d6c9ed69aaabf1cc482',
        ),
        'INDEX.md': (
            '4767ce49405a795c4aa57a1b1b5432fb302061c77d42a6f8056a1aad4c51064d',
        ),
        'ISM.md': (
            '203f865f953a386a8f1d2e59e56b905af9d550caeef46564dc5d038508125726',
            'e32567794ba73927231668aa558585060b58634b34b5ccb115dea3a97ee1d5d7',
            'a19151bfeaeb89ba5cc51c62e6e26a1f3359971e409632a2f5b61de5c4fbeee9',
            '1be47064cc8c13e221e4cd9987b9390d770cb4bfb37317bc3c031225c7c01864',
        ),
        'ISMP.md': (
            '694bdccfb72a5afa5f0cdd3650dce1336be4694685475ff272082fa4930fd639',
            '18f65eb53f7ac11e4c40b0747bbd26135346d87d261168ee433d538c1a4b1909',
            'a2ed0737618cd08ca503cccdf7f7b9fe94bfd25d3ca3d947472dbba09c541235',
            'cb14e2ae9712cf6629d453c0e243a53d28850c3d0e2b998f670248802d399fe0',
        ),
        'PPSC.md': (
            '0465ef7d92850eb5934f842ad4dd7e0388385c3aa3497bb1a837643480ff56bb',
            'a356d2acd2fd411aef8edef2c367129a3ee7f74d9abec6dc957f57fe2bdbeef6',
        ),
        'PPSCP.md': (
            'bc64d278f79876bd24402aae175080e7cc7fd72f0240c6fe22e8026846d1df2c',
            'f8e383eaef659412655640c5eb42bbb7eb5657df2e657836ed7c99235e5665f3',
        ),
        'RCAM.md': (
            '6f156119b73dcdb1f6ac2cb02de852997c2d1becbcac9a88dbb640a539635aef',
            'b0b9372b1e798d2f7c007b20759423aaec0c0c3d769a817e3b860b4fa642ad4d',
            '9cff21bbcae743261c9f2d9d2937fcde695bbf5fca0bd6b53c52b4a1b006dba5',
            '542fd889f9b67201b88480ec77ec5c9e1f552fd44cc4e03f2688f47e64f9977c',
        ),
        'RCAMP.md': (
            '20015cdda6139626ba21f99310bf586d12a5b80d6031da1c21415bebfa70a1b1',
            '3a51a4b24e48fb8ea142fd6d710d5fb10a993223b0ffc2211897f007c94c6806',
            '184361d7002d29c76733836484c1c878c9e5f41bd1052e2a20854cc0dca3a897',
        ),
        'RCF.md': (
            '964a59398e5b2886921eda5e784b0b07aa9ab7d3489dcde699671e472c14dea9',
        ),
        'RCFP.md': (
            '37cc41d803e0bb5798597e5adb669d53d2cb726e5c2089b19a895bc1c82d2d36',
        ),
        'RDB.md': (
            '25e370e696744f3304ab1c49cf9b92cef4d73daa5b54458d8dbfc8b6cbfca229',
            'd2541d083154e365d088c82c0f6a73ce050e60a3b7393cf22f5a4d05843204c5',
        ),
        'RSM.md': (
            '3d99c78548c5e4b99f1958d7a1977ee07390533d4dbdd440b2d96a5241b6e114',
            '61bdc0dff4da661702c4224f20fb3d6e33dca62341030781fa4c023aa7e16691',
        ),
        'RSMP.md': (
            'd6c175e5c464a495684e9c8becc7f5dceddb25ebc30209b32a09a65df92d46d9',
            '2b10babdf89fddc62d56bf163adf86ae193df6ff434f3997011d2180386b7000',
        ),
        'SCM.md': (
            '87c456bde04f9c42058a2415127f7499ec9f87c6a5717a4ca9dff9d7e5822c8a',
            'fb0533583e86cd41d1a4960554b51092c596dff24b06004f85b25a56839088a1',
            'd989a4436dcf467973d58532d02336cd90cc478bccc8ff08232658d1a0968c39',
            '9b5d353b8170dfffc162b6e6dbb49f4e2bee7de68816528e0315c7f7c6d42dd1',
            'b4e5f516205fc591998e94565112caaa936bd088c6caf115ab64dc849a8a4e37',
            'bd5f6455ac4e963b183b8665e42145d3d7b3ab3dd300663ed5e8aa59e4c50400',
            '7d38e8bdd36f30611ceb4b78f3bc956d1502c1c21b655224c3c06776128f9244',
            'd694cd257b6524833992cb2dc91da550bd74bac18571d933ca7e739b8639f38b',
        ),
        'SCMP.md': (
            'ffcc92ed21e7f7ca5621f4feab36d03938b1c98faccff7c0e0300b27b7fdb616',
            'c97aa97f0fe838e02b4dfaeac9ab3cfc21fcc0109bc961fbca79841811e8e290',
            'f0e3bd2ffefd0685e9b9e7d6d48ba221b5a4b7889ee5d50dcaa989a80c96b6b4',
            '826abccdb32fb2e48c49d66366daed778f51f28c624fa78af5190cff2e69ceec',
            '25353954c67e0649788e8c1f189f86aa0f9ae92b0712c2c589007468a2a90765',
            'e9d86f7892520fe7b5bbe14aab592454652eb0e5d8f4fd87c35ac204cf83f0c2',
            '7afb1df991f8ba43693ae0f5fba7d2987c2b6075876046303f60d2ba4f665a58',
            '463186d3d80cf808bb4a943aca6bed3b59bed2d72582cba59f594a49c7ad3ae8',
        ),
        'SESSION_COORDINATION.md': (
            '1f54cc1df97f2776250d666a63a3e8475b381febaa9ee8e464f9c8d3c551cb42',
            '09d115c104d71704b6fb80ac8f336d2d6d60cc5f195aba00aa5b555010bdc991',
            'c614dd5bad194eb5a9f6cb8ceb553e9c29d5751c0d747e69671d1952d2499717',
            '3cbe116aa3a271a87f86b85f943caa6cf8485a69ee6e93f37246ac24b14e9fa1',
            '7120a43fe3139a2fbac70bd656f7827429cae178457c2d004501747bdbb37fc0',
        ),
        'SPCM.md': (
            '5a14d3e05f4a1c10ee9606bff24cb9c010fda5b04a58745aa083bb04a2c107c2',
            '6dfc6dffbf8665b06dea172716c5b75d3c51f2ed1dc7a8164171033e17ccbb69',
        ),
        'SPCMP.md': (
            'd5fe300168ac131ac7144d783f459c232ac107e155cef8e0a9a77d5e1c2e3682',
            '6bf062bead868884dd558da02f9a3667df3e51c720f51e9a8d19a7a43e7e05e4',
        ),
    },
    'mandat': {
        'CAB.md': (
            '716bdfffbc67c9ad294b4ccdad9be4dbacdd2cb8268dafba0abfabcc17e23b4d',
            'd9172b6ba22c285121048b16c245eb19976f2bbe5747de3b9e5039a1f936464a',
            'fdd2cde316be16be9db6a9fd886766f093c92f9b3644232e39c13395d39abfd2',
            'aedfa1810cc6a042fb0a382f8c90748f3566a608a97ebc40d9c9aa48243a534f',
        ),
        'CCAB.md': (
            '7a1e86fa3f11dffe821fc51cfe39e017af522217f834656c90d05ab15809fa35',
        ),
        'NV.md': (
            '47faefb59bb377f670f12b14e16d3c7fb19da219dc31ebfce8a168480fab2370',
        ),
        'TED.md': (
            '28c5044fd8e03c0ff87561f7079c8792011431e96e8ac7c9e9cb084f507cb8ff',
            '521919e3278d6dd02f85586114219264f8be1dafd4fcf2f0faaae323abd764c7',
            'd27e6dbf055642d318271d7359c6ac653f8fd709e61f2084962c89c2872044c2',
            '190209ecee899c881f6b271c60e9308d3b6d177df2474e5089943a73f7ec5b81',
            'af30a217a2aa86625229f82767d57f013368422051f06277f23ef8850a3c88a1',
            '4443e7045e37146ac8a241d89f1c1fa86fc5cb0774b52f8a866fb4e814979e44',
            'e37908b99c6cc6759b161fb524f72805a8e67e46321c486f6940b33b218e76b9',
            'dc3da4295e5932f4cec3d14784adc20567f636ef46e7ad5f324f059cf7ee7c18',
        ),
    },
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def markdown_metadata(content: str):
    match = METADATA.search(content)
    if match:
        try:
            value = json.loads(match[1])
        except ValueError:
            return None
        if (isinstance(value, dict) and isinstance(value.get('label'), str)
                and isinstance(value.get('scope'), str) and 0 < len(value['label']) <= 275
                and len(value['scope']) <= 300):
            return value['label'], value['scope']
    return None


def documents(directory: Path):
    if not directory.is_dir():
        return
    for parent, folders, files in os.walk(directory, followlinks=False):
        folders[:] = sorted(name for name in folders if not name.startswith('.'))
        for name in sorted(files):
            path = Path(parent, name)
            if path.suffix == '.md' and not name.startswith('.') and stat.S_ISREG(path.lstat().st_mode):
                yield path.relative_to(directory).as_posix(), path


def read_file(path: Path) -> bytes:
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, 'rb') as stream:
            require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), 'action-markdown-path-invalid', 400)
            raw = stream.read(MAX_FILE_BYTES + 1)
        require(len(raw) <= MAX_FILE_BYTES, 'action-markdown-too-large', 400)
        require(b'\0' not in raw, 'action-markdown-invalid', 400)
        raw.decode('utf-8')
    except UnicodeDecodeError:
        raise Refused('action-markdown-invalid-utf8', 400) from None
    return raw


def publish(path: Path, raw: bytes, expected: str | None):
    """Publie en une opération après avoir revérifié la version attendue."""
    require(path.resolve() == path, 'action-markdown-path-invalid', 400)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix='.cab-action-', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            # Une création atomique protège aussi d’un éditeur arrivé entre-temps.
            if expected is None:
                os.fsync(stream.fileno())
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    raise Refused('action-markdown-conflict', 409) from None
            else:
                flags = path.stat().st_mode & 0o777 if path.is_file() else 0o600
                os.fchmod(stream.fileno(), flags)
                os.fsync(stream.fileno())
                require(path.is_file() and path.resolve() == path and sha256(read_file(path)) == expected,
                        'action-markdown-conflict', 409)
                os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def locked():
    root = private_dir(STATE)
    with (root / '.action-catalog.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def _seed(kind: str) -> Path:
    folder = FOLDERS[kind]
    root = private_dir(STATE / folder)
    source = BUNDLED / folder
    if not source.is_dir():
        return root
    if not (root / '.installed').exists():
        if kind == 'prompt' and not any(root.iterdir()):
            # Un catalogue neuf reçoit directement les révisions distribuées.
            (root / '.version-policy-001').touch()
        for relative, path in documents(source):
            target = root / relative
            if not target.exists():
                publish(target, read_file(path), None)
        if (source / 'LICENSE').is_file() and not (root / 'LICENSE').exists():
            publish(root / 'LICENSE', (source / 'LICENSE').read_bytes(), None)
        (root / '.installed').touch()
    if kind == 'mandat':
        for code in ('PROMPT', 'TED', 'NV', 'GIT', 'GITF'):
            _seed_mandate(source, root, code)
        _align_mandate_index(root / 'INDEX.md', source / 'INDEX.md')
    else:
        _seed_distributed_action(source, root, 'prompt', 'NCP', 'DOPP')
        _seed_distributed_action(source, root, 'prompt', 'NCPP', 'NCP')
        _seed_distributed_action(source, root, 'prompt', 'FCM', 'GSCMP')
        _seed_distributed_action(source, root, 'prompt', 'FCMP', 'FCM')
        _seed_distributed_action(source, root, 'prompt', 'RCF', 'RCAMP')
        _seed_distributed_action(source, root, 'prompt', 'RCFP', 'RCF')
        for code, anchor in (
            ('IDP', 'EDP'), ('SIP', 'IDP'), ('SIPP', 'SIP'),
            ('CSP', 'SIPP'), ('CSPP', 'CSP'), ('DIC', 'CSPP'), ('DICP', 'DIC'),
        ):
            _seed_distributed_action(source, root, 'prompt', code, anchor)
    _reset_versions(kind, root)
    for name, known in DISTRIBUTED_PREVIOUS_DOCUMENTS[kind].items():
        target, bundled = root / name, source / name
        if not target.is_file() or not bundled.is_file():
            continue
        previous = sha256(read_file(target))
        if previous in known:
            current = read_file(bundled)
            if sha256(current) != previous:
                publish(target, current, previous)
    return root


def _align_mandate_index(target: Path, bundled: Path):
    """Met à jour la seule section distribuée, en préservant la table locale."""
    opening = '<!-- cab-test-policy -->\n'
    closing = '<!-- /cab-test-policy -->\n'
    anchor = '## Mandats disponibles\n'
    if not target.is_file() or not bundled.is_file():
        return
    _, found, rest = read_file(bundled).decode('utf-8').partition(opening)
    if not found or closing not in rest:
        return
    block = opening + rest.partition(closing)[0] + closing
    raw = read_file(target)
    content = raw.decode('utf-8')
    if opening in content:
        if content.count(opening)!=1 or content.count(closing)!=1:
            return
        before, _, old = content.partition(opening)
        if closing not in old:
            return
        updated = before + block + old.partition(closing)[2]
    elif content.count(anchor)==1:
        updated = content.replace(anchor,block+'\n'+anchor,1)
    else:
        return
    if updated != content:
        publish(target,updated.encode('utf-8'),sha256(raw))


def _seed_mandate(source: Path, root: Path, code: str):
    _seed_distributed_action(source, root, 'mandat', code, 'CAB')


def _seed_distributed_action(source: Path, root: Path, kind: str, code: str, anchor: str):
    filename = code + '.md'
    bundled = source / filename
    bundled_index = source / 'INDEX.md'
    index = root / 'INDEX.md'
    if (not bundled.is_file() or not bundled_index.is_file() or not index.is_file()
            or CatalogAction.objects.filter(type=kind, code=code, status=DELETED).exists()):
        return
    original = read_file(index)
    content = original.decode('utf-8')
    entries = [entry for entry, *_ in index_rows(kind, content)]
    if code in entries:
        return
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    bundled_entry = next((line for _, _, line in _index_entries(
        read_file(bundled_index).decode('utf-8'), code)), None)
    if bundled_entry is None:
        return
    if anchor not in entries and kind == 'prompt' and entries:
        anchor = entries[-1]
    lines = content.splitlines(keepends=True)
    for position, heading, _ in _index_entries(content, anchor):
        if heading != section:
            continue
        target = root / filename
        source_text = read_file(bundled)
        if target.exists():
            if kind == 'prompt' and read_file(target) != source_text:
                return
        else:
            publish(target, source_text, None)
        lines[position] = lines[position].rstrip('\n') + '\n'
        lines.insert(position + 1, bundled_entry.rstrip('\n') + '\n')
        publish(index, ''.join(lines).encode(), sha256(original))
        return


def _document_path(root: Path, relative: str) -> Path:
    path = root / relative
    require(path.is_relative_to(root) and path.resolve() == path and path.suffix == '.md'
            and not any(part.startswith('.') for part in path.relative_to(root).parts),
            'action-markdown-path-invalid', 400)
    return path


def _reset_versions(kind: str, root: Path):
    marker = root / '.version-policy-001'
    index = root / 'INDEX.md'
    if marker.exists() or not index.is_file():
        return
    raw_index = read_file(index)
    content = raw_index.decode('utf-8')
    for relative in {row[2] for row in index_rows(kind, content)}:
        path = _document_path(root, relative)
        if not path.is_file():
            continue
        old = read_file(path)
        updated = initial_version(old.decode('utf-8')).encode('utf-8')
        if updated != old:
            publish(path, updated, sha256(old))
    if kind == 'prompt':
        updated = initial_index_versions(content).encode('utf-8')
        if updated != raw_index:
            publish(index, updated, sha256(raw_index))
    marker.touch()


def index_rows(kind: str, content: str):
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    active = False
    for line in content.splitlines():
        if line.startswith('## '):
            if active:
                return
            active = line.strip() == section
        if not active or not line.startswith('|'):
            continue
        cells = [cell.strip().strip('`') for cell in line.strip().strip('|').split('|')]
        if len(cells) < 3 or not CODE.fullmatch(cells[0]) or not cells[2].endswith('.md'):
            continue
        code, label, path, *metadata = cells
        if kind == 'prompt':
            scope = ''
            mode = 'piloté' if 'piloté' in label or code == 'ACSP' else 'direct'
        else:
            scope, mode = metadata if len(metadata) == 2 else ('', 'run')
        yield code, label, path, scope, mode


def _trash_file(kind: str, code: str) -> Path:
    return STATE / 'action-trash' / FOLDERS[kind] / (code + '.md')


def _index_entries(content: str, code: str):
    section = ''
    for number, line in enumerate(content.splitlines(keepends=True)):
        if line.startswith('## '):
            section = line.strip()
        if section not in ('## Prompts disponibles', '## Mandats disponibles',
                           '## Versions des sept prompts de codage — état courant'):
            continue
        if line.startswith('|') and line.split('|', 2)[1].strip().strip('`') == code:
            yield number, section, line


def _archive_entries(root: Path, kind: str, code: str):
    index = root / 'INDEX.md'
    raw = read_file(index)
    content = raw.decode('utf-8')
    entries = list(_index_entries(content, code))
    if not entries:
        return
    record = _trash_file(kind, code).with_suffix('.index.json')
    payload = json.dumps({section: line for _, section, line in entries}, ensure_ascii=False).encode('utf-8')
    if record.is_file():
        require(read_file(record) == payload, 'action-trash-index-conflict', 409)
    else:
        publish(record, payload, None)
    removed = {number for number, _, _ in entries}
    remaining = ''.join(line for number, line in enumerate(content.splitlines(keepends=True)) if number not in removed)
    publish(index, remaining.encode('utf-8'), sha256(raw))


def _restore_entries(root: Path, kind: str, code: str):
    record = _trash_file(kind, code).with_suffix('.index.json')
    require(record.is_file(), 'action-trash-index-conflict', 409)
    entries = json.loads(read_file(record))
    index = root / 'INDEX.md'
    raw = read_file(index)
    content = raw.decode('utf-8')
    existing = {section: line for _, section, line in _index_entries(content, code)}
    lines = content.splitlines(keepends=True)
    for section, entry in entries.items():
        if section in existing:
            require(existing[section] == entry, 'action-trash-index-conflict', 409)
            continue
        try:
            start = next(i for i, line in enumerate(lines) if line.strip() == section)
            end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('|'))
        except StopIteration:
            raise Refused('action-trash-index-conflict', 409) from None
        while end < len(lines) and lines[end].startswith('|'):
            end += 1
        if not lines[end - 1].endswith('\n'):
            lines[end - 1] += '\n'
        lines.insert(end, entry.rstrip('\n') + '\n')
    restored = ''.join(lines).encode('utf-8')
    if restored != raw:
        publish(index, restored, sha256(raw))
    return record


def _retire(row):
    document = row.markdown
    row.trash_path = document.path
    row.status = DELETED
    row.markdown = None
    row.label = row.scope = row.mode = row.version = ''
    row.word_count = row.token_count = None
    row.save(update_fields=['trash_path', 'status', 'markdown', 'label', 'scope', 'mode', 'version',
                            'word_count', 'token_count'])
    document.delete()


def _transfer(source: Path, target: Path):
    require(source.resolve() == source and target.resolve() == target,
            'action-markdown-path-invalid', 400)
    raw = read_file(source)
    try:
        publish(target, raw, None)
    except Refused as error:
        if error.code != 'action-markdown-conflict' or read_file(target) != raw:
            raise
    require(read_file(source) == raw, 'action-markdown-conflict', 409)
    source.unlink()


@transaction.atomic
def _project(kind: str, root: Path):
    actions = {row.code: row for row in CatalogAction.objects.filter(type=kind)
               .select_related('markdown').defer('markdown__content')}
    excluded = set()
    for row in actions.values():
        stored = _trash_file(kind, row.code)
        if row.status == DELETED:
            if stored.is_file():
                excluded.add(row.trash_path)
            elif _document_path(root, row.trash_path).is_file():
                _trash_file(kind, row.code).with_suffix('.index.json').unlink(missing_ok=True)
                row.status = INACTIVE
                row.trash_path = ''
                row.save(update_fields=['status', 'trash_path'])
        elif row.markdown and stored.is_file() and not _document_path(root, row.markdown.path).exists():
            _archive_entries(root, kind, row.code)
            _retire(row)
            excluded.add(row.trash_path)

    current = {f.path: f for f in ActionMarkdown.objects.filter(type=kind).defer('content')}
    observed = {}
    changed_versions = {}
    for relative, path in documents(root):
        if relative in excluded:
            continue
        raw = read_file(path)
        digest = sha256(raw)
        file = current.get(relative)
        if file is None or file.sha256 != digest:
            content = raw.decode('utf-8')
            changed_versions[relative] = markdown_version(content), markdown_metadata(content)
            file, _ = ActionMarkdown.objects.update_or_create(
                type=kind, path=relative, defaults={'sha256': digest, 'content': content},
            )
        observed[relative] = file

    if 'INDEX.md' in observed:
        for code, label, path, scope, mode in index_rows(kind, observed['INDEX.md'].content):
            if path not in observed or len(label) > 300 or len(scope) > 300 or len(mode) > 20:
                continue
            row = actions.pop(code, None)
            if row and row.status == DELETED:
                continue
            file = observed[path]
            if version_info := changed_versions.get(path):
                version, metadata = version_info
            elif row and row.markdown_id == file.pk and 'INDEX.md' not in changed_versions:
                version, metadata = row.version, (row.label, row.scope)
            else:
                version, metadata = markdown_version(file.content), markdown_metadata(file.content)
            if metadata is not None:
                label, scope = metadata
            values = {'label': label, 'markdown_id': file.pk, 'scope': scope, 'mode': mode,
                      'version': version if VERSION.fullmatch(version) else ''}
            if path in changed_versions or row is None or row.markdown_id != file.pk:
                values.update(word_count=None, token_count=None)
            if row is None or any(getattr(row, key) != value for key, value in values.items()):
                CatalogAction.objects.update_or_create(type=kind, code=code, defaults=values)
    stale = CatalogAction.objects.filter(pk__in=[row.pk for row in actions.values() if row.status != DELETED])
    for row in stale.filter(installations__isnull=False).distinct().select_related('markdown'):
        if row.markdown and row.markdown.path not in observed and (
                CatalogAction.objects.filter(markdown=row.markdown).count() == 1):
            if (root / 'INDEX.md').is_file():
                _archive_entries(root, kind, row.code)
            _retire(row)
        elif row.status == ACTIVE:
            row.status = INACTIVE
            row.save(update_fields=['status'])
    stale.filter(installations__isnull=True).delete()
    ActionMarkdown.objects.filter(pk__in=[file.pk for path, file in current.items() if path not in observed]).delete()


def _refresh_counts():
    pending = CatalogAction.objects.filter(markdown__isnull=False, word_count__isnull=True)
    for pk, content in pending.values_list('pk', 'markdown__content').iterator(chunk_size=16):
        markdown = METADATA.sub('', content)
        word_count = sum(1 for _ in WORD.finditer(markdown))
        token_count = (len(markdown.encode('utf-8')) + 3) // 4
        pending.filter(pk=pk).update(word_count=word_count, token_count=token_count)


def synchronize(*, refresh_counts=False):
    with locked():
        for kind in FOLDERS:
            _project(kind, _seed(kind))
        if refresh_counts:
            _refresh_counts()


def row_data(row, *, content=False):
    protected = row.type == 'mandat' and row.code in PROTECTED_MANDATES
    integration = None
    if row.type == 'mandat' and not protected:
        expected = 'INSTALLED' if row.status == ACTIVE else 'ABSENT'
        installation_states = set(row.installations.values_list('state', flat=True))
        if 'CONFLICT' in installation_states:
            integration = 'conflict'
        elif installation_states - {expected}:
            integration = 'pending'
    if row.status == DELETED:
        result = {
            'type': row.type, 'code': row.code, 'status': row.status, 'path': row.trash_path,
            'protected': protected, 'integration': integration,
            'label': '', 'scope': '', 'mode': '', 'version': '', 'sha256': '', 'updated': None,
            'word_count': None, 'token_count': None,
        }
        if content:
            path = _trash_file(row.type, row.code)
            require(path.is_file(), 'action-trash-file-missing', 409)
            markdown = read_file(path).decode('utf-8')
            result.update(content=markdown, version=markdown_version(markdown))
        return result
    result = {
        'type': row.type, 'code': row.code, 'label': row.label, 'scope': row.scope, 'status': row.status,
        'mode': row.mode, 'version': row.version, 'path': row.markdown.path, 'protected': protected, 'integration': integration, 'sha256': row.markdown.sha256,
        'updated': row.markdown.updated.isoformat(),
        'word_count': row.word_count, 'token_count': row.token_count,
    }
    if row.type == 'prompt':
        result['execution_paths'] = execution_paths(row.code)
    if content:
        result['content'] = row.markdown.content
    return result


def rows(kind: str):
    require(kind in FOLDERS, 'action-type-invalid', 400)
    return [row_data(row) for row in CatalogAction.objects.filter(type=kind, markdown__isnull=False)
            .exclude(status=DELETED).select_related('markdown').defer('markdown__content').order_by('code')]


def trash():
    return [row_data(row) for row in CatalogAction.objects.filter(status=DELETED).order_by('type', 'code')]


def action(kind: str, code: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    row = CatalogAction.objects.filter(type=kind, code=code).select_related('markdown').first()
    require(row is not None, 'action-not-found', 404)
    return row


def active_prompt(code: str):
    """Lit une seule révision de la projection sans resynchroniser le catalogue."""
    row = action('prompt', code)
    require(row.status == ACTIVE and row.markdown is not None, 'action-not-active', 409)
    result = row_data(row, content=True)
    require(sha256(result['content'].encode('utf-8')) == result['sha256'], 'prompt-revision-invalid', 409)
    return result


def detail(kind: str, code: str):
    synchronize()
    return row_data(action(kind, code), content=True)


TRANSITIONS = {
    'disable': (ACTIVE, INACTIVE), 'enable': (INACTIVE, ACTIVE),
    'delete': (INACTIVE, DELETED), 'restore': (DELETED, INACTIVE),
}


def transition(kind: str, code: str, operation: str):
    require(kind in FOLDERS and operation in TRANSITIONS, 'action-transition-invalid', 400)
    if operation in ('disable', 'delete'):
        require(kind != 'mandat' or code not in PROTECTED_MANDATES, 'action-mandate-protected', 409)
    with locked():
        root = _seed(kind)
        _project(kind, root)
        before, after = TRANSITIONS[operation]
        with transaction.atomic():
            row = action(kind, code)
            require(row.status == before, 'action-status-conflict', 409)
            if operation == 'delete':
                require(CatalogAction.objects.filter(markdown=row.markdown).count() == 1,
                        'action-markdown-shared', 409)
                source = _document_path(root, row.markdown.path)
                target = _trash_file(kind, code)
                private_dir(target.parent)
                require(sha256(read_file(source)) == row.markdown.sha256, 'action-markdown-conflict', 409)
                _transfer(source, target)
                _archive_entries(root, kind, code)
                _retire(row)
                _project(kind, root)
            elif operation == 'restore':
                _restore_entries(root, kind, code)
                target = _document_path(root, row.trash_path)
                _transfer(_trash_file(kind, code), target)
                _project(kind, root)
            else:
                row.status = after
                row.save(update_fields=['status'])
        return row_data(action(kind, code))


def _purge_snapshot(kind: str, code: str):
    require(kind != 'mandat' or code not in PROTECTED_MANDATES, 'action-mandate-protected', 409)
    row = action(kind, code)
    require(row.status == DELETED and row.markdown_id is None, 'action-status-conflict', 409)
    root = STATE / FOLDERS[kind]
    source = _document_path(root, row.trash_path)
    index = _document_path(root, 'INDEX.md')
    require(not source.exists() and not (index.is_file() and any(
        _index_entries(read_file(index).decode('utf-8'), code))), 'action-purge-source-conflict', 409)

    stored = _trash_file(kind, code)
    files = {}
    for key, path in (('markdown', stored), ('index', stored.with_suffix('.index.json'))):
        require(path.resolve() == path, 'action-markdown-path-invalid', 400)
        try:
            files[key] = (path, sha256(read_file(path)))
        except FileNotFoundError:
            continue

    projection = ActionMarkdown.objects.filter(type=kind, path=row.trash_path,
                                                catalogaction__isnull=True).first()
    installations = installations_ready_for_purge(row)
    snapshot = sha256(json.dumps([
        kind, code, row.pk, row.trash_path, installations,
        [(key, digest) for key, (_, digest) in files.items()],
        [projection.pk, projection.sha256] if projection else None,
    ]).encode('utf-8'))
    return row, files, projection, installations, snapshot


def purge_preview(kind: str, code: str):
    with locked():
        row, files, projection, installations, snapshot = _purge_snapshot(kind, code)
        items = [{'kind': 'catalog', 'name': row.code}]
        if installations:
            items.append({'kind': 'installations', 'name': str(len(installations))})
        if projection:
            items.append({'kind': 'projection', 'name': row.trash_path})
        items.extend({'kind': key, 'name': path.name} for key, (path, _) in files.items())
        return {'type': row.type, 'code': row.code, 'items': items, 'preview': snapshot}


def purge(kind: str, code: str, preview: str):
    with locked(), transaction.atomic():
        row, files, projection, installations, snapshot = _purge_snapshot(kind, code)
        require(snapshot == preview, 'action-purge-preview-stale', 409)
        for path, digest in files.values():
            try:
                require(path.resolve() == path and sha256(read_file(path)) == digest,
                        'action-purge-preview-stale', 409)
                path.unlink()
            except FileNotFoundError:
                raise Refused('action-purge-preview-stale', 409) from None
            except OSError:
                raise Refused('action-purge-file-error', 409) from None
        if projection:
            projection.delete()
        if installations:
            row.installations.all().delete()
        row.delete()
    return {'purged': True}


def _checked_version(content: str, *, initialize=False) -> str:
    version = markdown_version(content)
    if not version and initialize:
        return initial_version(content)
    require(bool(VERSION.fullmatch(version)), 'action-version-invalid', 400)
    return content


def edit(kind: str, code: str, content: str | None, expected: str, *,
         version: str | None = None, metadata: tuple[str, str] | None = None):
    require(kind in FOLDERS, 'action-type-invalid', 400)
    if version is not None:
        require(bool(VERSION.fullmatch(version)), 'action-version-invalid', 400)
    if metadata is not None:
        label, scope = metadata
        require(bool(label.strip()) and len(label) <= 275 and len(scope) <= 300
                and not any(symbol in label + scope for symbol in '\r\n\x00'),
                'action-label-invalid', 400)
    with locked():
        root = _seed(kind)
        _project(kind, root)
        row = action(kind, code)
        require(row.status != DELETED, 'action-status-conflict', 409)
        require(row.markdown.sha256 == expected, 'action-markdown-conflict', 409)
        original = row.markdown.content
        body = METADATA.sub('', original if content is None else content)
        if version is not None:
            body = with_version(body, version)
        body = _checked_version(body)
        values = metadata if metadata is not None else markdown_metadata(original)
        if values is not None:
            record = json.dumps(dict(zip(('label', 'scope'), values)), ensure_ascii=False)
            record = record.replace('<', '\\u003c').replace('>', '\\u003e')
            body += f'\n<!-- cab-action-metadata {record} -->\n'
        raw = body.encode('utf-8')
        require(len(raw) <= MAX_FILE_BYTES and '\x00' not in body, 'action-markdown-invalid', 400)
        try:
            publish(root / row.markdown.path, raw, expected)
        except Refused:
            _project(kind, root)
            raise
        _project(kind, root)
        return row_data(action(kind, code), content=True)


def ted_prompt_document(name, *, expected=None, content=None):
    """Accès ciblé réservé au profil TED autorisé par le service."""
    kind = 'prompt'
    require(isinstance(name, str) and Path(name).name == name, 'ted-catalogue-path-invalid', 400)
    with locked():
        root = STATE / FOLDERS[kind]
        path = _document_path(root, name)
        auxiliary = name in ('INDEX.md', 'SESSION_COORDINATION.md')
        require(auxiliary or CatalogAction.objects.filter(
            type=kind, status=ACTIVE, markdown__path=name).exists(), 'ted-catalogue-action-inactive', 409)
        before = read_file(path)
        fingerprint = sha256(before)
        require(ActionMarkdown.objects.filter(type=kind, path=name, sha256=fingerprint).exists(),
                'ted-catalogue-projection-divergent', 409)
        if expected is None:
            return {'text': before.decode(), 'digest': fingerprint, 'editable': True}

        require(expected == fingerprint, 'ted-catalogue-drift', 409)
        require(isinstance(content, str), 'ted-content-invalid', 400)
        raw = content.encode()
        require(len(raw) <= MAX_FILE_BYTES and b'\0' not in raw, 'action-markdown-invalid', 400)
        if name == 'INDEX.md':
            require(list(index_rows(kind, content)) == list(index_rows(kind, before.decode())),
                    'ted-catalogue-index-entries-changed', 409)
        elif not auxiliary:
            _checked_version(content)
            require(markdown_metadata(content) == markdown_metadata(before.decode()),
                    'ted-catalogue-metadata-changed', 409)
        digest = sha256(raw)
        if digest != fingerprint:
            publish(path, raw, fingerprint)
            try:
                _project(kind, root)
                require(ActionMarkdown.objects.filter(type=kind, path=name, sha256=digest).exists(),
                        'ted-catalogue-projection-divergent', 409)
            except Exception:
                publish(path, before, digest)
                raise
        return {'text': content, 'digest': digest, 'editable': True}


def selection(prompts: list[str], mandates: list[str], *, require_prompt=True, include_base=False):
    require(isinstance(prompts, list) and isinstance(mandates, list) and
            len(prompts) + len(mandates) <= 32 and
            all(isinstance(code, str) and CODE.fullmatch(code) for code in [*prompts, *mandates]) and
            len(set(prompts)) == len(prompts) and len(set(mandates)) == len(mandates),
            'action-selection-invalid', 400)
    require(prompts or not require_prompt, 'action-prompt-required', 400)
    if include_base:
        mandates = ['CAB', *(code for code in mandates if code != 'CAB')]
    synchronize()
    result = []
    for kind, codes in (('prompt', prompts), ('mandat', mandates)):
        for code in codes:
            row = action(kind, code)
            require(row.status == ACTIVE, 'action-not-active', 409)
            require(bool(row.version), 'action-version-invalid', 409)
            if kind == 'mandat':
                require(row.mode == 'run', 'action-mandate-outside-run', 400)
            result.append(row_data(row, content=True))
    return result


def create(kind: str, code: str, label: str, content: str, mode: str, scope: str):
    require(kind in FOLDERS and bool(CODE.fullmatch(code)), 'action-code-invalid', 400)
    require(label.strip() and all(symbol not in label + scope for symbol in '|\r\n`'),
            'action-label-invalid', 400)
    require(mode in ('direct', 'piloté') if kind == 'prompt' else mode in ('run', 'host'),
            'action-mode-invalid', 400)
    raw = _checked_version(content, initialize=True).encode('utf-8')
    require(len(raw) <= MAX_FILE_BYTES and '\x00' not in content, 'action-markdown-invalid', 400)
    section = '## Prompts disponibles' if kind == 'prompt' else '## Mandats disponibles'
    with locked():
        root = _seed(kind)
        index = root / 'INDEX.md'
        require(index.is_file(), 'action-index-missing', 409)
        previous = read_file(index)
        lines = previous.decode('utf-8').splitlines(keepends=True)
        require(not CatalogAction.objects.filter(type=kind, code=code, status=DELETED).exists()
                and not any(row[0] == code for row in index_rows(kind, previous.decode('utf-8'))),
                'action-code-used', 409)
        try:
            start = next(i for i, line in enumerate(lines) if line.strip() == section)
            end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('|'))
            while end < len(lines) and lines[end].startswith('|'):
                end += 1
        except StopIteration:
            raise Refused('action-index-invalid', 409) from None
        name = code + '.md'
        target = root / name
        if target.exists():
            require(read_file(target) == raw, 'action-code-used', 409)
        else:
            publish(target, raw, None)
        scope_cells = f' {scope} | {mode} |' if kind == 'mandat' else ''
        indexed_label = label if kind == 'mandat' or mode == 'direct' else label + ' — piloté'
        if not lines[end - 1].endswith('\n'):
            lines[end - 1] += '\n'
        lines.insert(end, f'| `{code}` | {indexed_label} | `{name}` |{scope_cells}\n')
        publish(index, ''.join(lines).encode('utf-8'), sha256(previous))
        _project(kind, root)
        return row_data(action(kind, code), content=True)


def native_cadrage(text: str, actions: list[dict], transmitted: list[str]) -> tuple[str, list[str]]:
    hashes = list(transmitted)
    sections = []
    for entry in actions:
        key = f"{entry['type']}:{entry['code']}:{entry['sha256']}"
        if key in hashes:
            continue
        hashes.append(key)
        sections.append(f"### {entry['type'].capitalize()} {entry['code']} ({entry['sha256']})\n\n{entry['content']}")
    if sections:
        text = text + '\n\n## Cadrage du catalogue CAB\n\n' + '\n\n'.join(sections)
    require(len(text) <= 200000, 'action-context-too-large', 400)
    return text, hashes
