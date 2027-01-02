import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {useEffect,useRef,useState,type FormEvent,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {PackageCatalogActions,PackageUpdateIndicator} from './SystemUpdate'
import {api,ApiError} from './api'
import {SessionTimestampCell} from './SessionLifecycle'
import {filterTableRows,sortPackageRows,TableFiller,TableNavigation,tablePage,useTableSearch} from './TableNavigation'

type Action='install'|'update'|'uninstall'
type Asset={tag:string;version:string;name:string;sha256:string;size:number}
type Receipt={id:string;state:string;history:string[];error?:string;intent:{action:Action}}
type Package={
  repository:string;url:string;name:string;major:number|null;asset:string;member:string|null;metadata_revision:number
  local:{managed:boolean;version:string|null;path:string;adoption?:{kind:'binary'|'debian'};adoption_error?:string}|null;remote:Asset|null
  update_digest?:string|null;remove_digest?:string|null
  outdated:boolean;error:string|null;checked_at:string|null;refresh_pending?:boolean;operations:Receipt[]
}
type Catalog={admin:boolean;packages:Package[]}
type Discovery={repository:string;assets:Asset[]}
type PackageSeed={name:string;url:string}

const endpoint='devops/github-packages'
const icons={
  check:'m4 12 5 5L20 6',
  absent:'M5 12h14',
  pending:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18m0 4v5l3 2',
  warning:'M12 3 2 21h20L12 3zM12 9v5m0 3v.1',
  edit:'M4 20l5-1L20 8l-4-4L5 15zM13 7l4 4',
  install:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
  update:'M12 15V3m-5 5 5-5 5 5M4 16v5h16v-5',
  refresh:'M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5',
  uninstall:'M4 6h16M9 6V3h6v3m3 0-1 15H7L6 6m4 4v7m4-7v7',
}
const labels:Record<Action,string>={install:'Installer',update:'Mettre à jour',uninstall:'Désinstaller'}
const states:Record<string,string>={
  pending:'En attente',downloading:'Téléchargement',verifying:'Vérification',
  installing:'Installation',removing:'Désinstallation',completed:'Terminé',failed:'Échec',
}
const diagnostics:Record<string,string>={
  'github-package-refresh-unavailable':'Les métadonnées Github sont temporairement indisponibles.',
  'github-package-installation-invalid':'L’installation locale doit être vérifiée.',
  'github-package-asset-unavailable':'Aucune release compatible avec cet artefact et ce canal.',
  'github-package-platform-mismatch':'Le binaire ne correspond pas à l’architecture de cet hôte.',
  'github-package-digest-invalid':'L’empreinte de l’artefact ne correspond pas à celle du dépôt.',
  'github-package-release-changed':'La release a changé. Vérifiez la version avant de confirmer.',
  'github-package-url-invalid':'Saisissez une URL https://github.com/propriétaire/dépôt.',
  'github-package-already-registered':'Ce dépôt est déjà enregistré.',
  'github-package-qualification-active':'Le catalogue est en cours de qualification.',
  'github-package-metadata-changed':'La fiche a changé. Rouvrez-la pour repartir des dernières métadonnées.',
  'github-package-cached-member-conflict':'Cet artefact est déjà enregistré avec un autre exécutable.',
  'github-package-operation-pending':'Une opération est déjà en cours pour ce paquet.',
  'github-package-local-conflict':'La copie au chemin détecté ne peut pas être reprise.',
  'github-package-local-changed':'La copie locale a changé. Actualisez la fiche avant de confirmer.',
  'github-package-adopted-version-unverified':'La version est invérifiable. La copie précédente a été restaurée.',
  'github-package-debian-asset-invalid':'Le fichier Debian ne correspond pas au paquet Dive attendu.',
  'github-package-debian-plan-changed':'Le plan APT modifierait des paquets hors de Dive.',
  'github-package-debian-effect-unconfirmed':'L’état de Dive doit être vérifié avant une nouvelle opération.',
  'github-package-download-directory-invalid':'Le répertoire temporaire des téléchargements GitHub est indisponible.',
  'github-package-operation-failed':'L’opération a échoué. Le dernier relevé est conservé.',
  'github-package-member-invalid':'Le chemin de l’exécutable dans l’archive est invalide.',
}
function failure(error:unknown){
  if(error instanceof ApiError)return diagnostics[error.code]??error.message
  return 'Cette opération est temporairement indisponible.'
}

function readPackage(value:unknown):value is Package {
  if(typeof value!=='object'||value===null)return false
  const p=value as Partial<Package>
  return typeof p.repository==='string'&&typeof p.name==='string'&&typeof p.url==='string'
    &&p.url==='https://github.com/'+p.repository&&/^[a-z0-9._-]+\/[a-z0-9._-]+$/.test(p.repository)
    &&typeof p.asset==='string'&&(typeof p.member==='string'||p.member===null)
    &&(typeof p.major==='number'||p.major===null)&&typeof p.metadata_revision==='number'
    &&typeof p.outdated==='boolean'&&Array.isArray(p.operations)
    &&(p.refresh_pending===undefined||typeof p.refresh_pending==='boolean')
}

async function loadCatalog(){
  const data=await api<unknown>(endpoint)
  if(typeof data!=='object'||data===null||!('admin' in data)||typeof data.admin!=='boolean'
    ||!('packages' in data)||!Array.isArray(data.packages)||!data.packages.every(readPackage)){
    throw new Error('Catalogue invalide')
  }
  return {admin:data.admin,packages:data.packages} as Catalog
}

function Overview({label,close,children,closeLabel='Fermer',saving=false}:{
  label:string;close:()=>void;children:ReactNode;closeLabel?:string;saving?:boolean
}){
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{dialog.current?.showModal()},[])
  return <dialog ref={dialog} className="lifecycle-dialog" aria-label={label}
    onCancel={event=>{event.preventDefault();if(!saving)close()}}>
    <h2>{label}</h2>
    {children}
    <p><button className="secondary-button" type="button" disabled={saving} onClick={close}>{closeLabel}</button></p>
  </dialog>
}

function AddPackage({seed,close}:{seed:PackageSeed;close:()=>void}){
  const client=useQueryClient()
  const [major,setMajor]=useState('')
  const [asset,setAsset]=useState('')
  const [member,setMember]=useState('')
  const discover=useMutation({mutationFn:(selectedMajor:string)=>api<Discovery>(endpoint+'/discover',{
    url:seed.url,major:selectedMajor===''?null:Number(selectedMajor),
  }),onSuccess:value=>setAsset(value.assets[0]?.name??'')})
  const add=useMutation({mutationFn:()=>api(endpoint,{
    ...seed,asset,member,major:major===''?null:Number(major),
  }),onSuccess:()=>{void client.invalidateQueries({queryKey:[endpoint]});close()}})
  const choices=[...new Map((discover.data?.assets??[]).map(item=>[item.name,item])).values()]
  return <Overview label={'Ajouter '+seed.name} close={close}>
    <p>{seed.url}</p>
    <form onSubmit={event=>{event.preventDefault();discover.mutate(major)}}>
      <label>Version majeure <input type="number" min="0" max="99999999" value={major}
        onChange={event=>{setMajor(event.target.value);discover.reset();setAsset('')}} placeholder="Stable sans restriction"/></label>
      <button type="submit" disabled={discover.isPending}>Consulter les releases stables</button>
    </form>
    {discover.isError&&<p role="alert">{failure(discover.error)}</p>}
    {discover.data&&choices.length===0&&<p>Aucun artefact avec une empreinte vérifiable.</p>}
    {!!choices.length&&<form onSubmit={event=>{event.preventDefault();add.mutate()}}>
      <label>Artefact <select value={asset} onChange={event=>setAsset(event.target.value)}>
        {choices.map(item=><option key={item.name} value={item.name}>{item.name}</option>)}
      </select></label>
      <label>Exécutable dans l’archive <input value={member} onChange={event=>setMember(event.target.value)}
        required={/\.(tar\.gz|tgz|zip)$/.test(asset)} maxLength={240}/></label>
      <button type="submit" disabled={add.isPending||!asset}>Confirmer l’ajout au catalogue</button>
    </form>}
    {add.isError&&<p role="alert">{failure(add.error)}</p>}
  </Overview>
}

function EditPackage({row,close}:{row:Package;close:()=>void}){
  const client=useQueryClient()
  const [expectedRevision]=useState(row.metadata_revision)
  const [name,setName]=useState(row.name)
  const [asset,setAsset]=useState(row.asset)
  const [member,setMember]=useState(row.member??'')
  const [major,setMajor]=useState(row.major?.toString()??'')
  const busy=row.operations.some(({state})=>state!=='completed'&&state!=='failed')
  const save=useMutation({
    mutationFn:()=>api(endpoint+'/'+row.repository+'/metadata',{
      name,asset,member,major:major===''?null:Number(major),expected_revision:expectedRevision,
    }),
    onSuccess:async()=>{await client.invalidateQueries({queryKey:[endpoint]});close()},
  })
  return <Overview label={'Éditer '+row.name} close={close} closeLabel="Annuler" saving={save.isPending}>
    <dl><dt>Dépôt GitHub</dt><dd><a href={row.url}>{row.repository}</a></dd></dl>
    <form onSubmit={event=>{event.preventDefault();if(!save.isPending&&!busy)save.mutate()}}>
      <label>Nom de l’application <input required value={name} maxLength={120} disabled={save.isPending}
        onChange={event=>setName(event.target.value)}/></label>
      <label>Version majeure <input type="number" min={0} max={99999999} value={major} disabled={save.isPending}
        onChange={event=>setMajor(event.target.value)}/></label>
      <label>Artefact <input required value={asset} maxLength={240} disabled={save.isPending}
        onChange={event=>setAsset(event.target.value)}/></label>
      <label>Exécutable dans l’archive <input value={member} maxLength={240} disabled={save.isPending}
        onChange={event=>setMember(event.target.value)}/></label>
      <button type="submit" disabled={save.isPending||busy}>Enregistrer</button>
    </form>
    {busy&&<p role="status">{diagnostics['github-package-operation-pending']}</p>}
    {save.isError&&<p role="alert">{failure(save.error)}</p>}
  </Overview>
}

function PackageOverview({row,action:initial,admin,close,onQueued}:{row:Package;action?:Action;admin:boolean;close:()=>void;onQueued?:()=>void}){
  const client=useQueryClient()
  const [action,setAction]=useState(initial)
  const [requestId,setRequestId]=useState('')
  const current=row.operations[0]
  const busy=current&&current.state!=='completed'&&current.state!=='failed'
  const operation=useMutation({
    mutationFn:({selected,id}: {selected:Action;id:string})=>api<Receipt>(endpoint+'/'+row.repository+'/operations',{
      action:selected,confirmed:true,request_id:id,expected_digest:selected==='uninstall'
        ?row.remove_digest??null:selected==='update'?row.update_digest??row.remote?.sha256??null:row.remote?.sha256??null,
    }),
    onSuccess:()=>{
      setAction(undefined)
      setRequestId('')
      void client.invalidateQueries({queryKey:[endpoint]})
      if(row.repository==='docker/compose'||row.repository==='wagoodman/dive'){
        void client.invalidateQueries({queryKey:['devops/docker']})
      }
      onQueued?.()
    },
  })
  function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(!action)return
    const id=requestId||crypto.randomUUID()
    setRequestId(id)
    operation.mutate({selected:action,id})
  }
  const canRemove=Boolean(row.local?.managed||row.local?.adoption)
  const actionBlocked=action==='uninstall'?!canRemove:!row.remote||action==='update'&&!row.outdated
  const origin=row.local?.managed?'Gérée par CAB':row.local?.adoption?.kind==='debian'?'Paquet Debian':
    row.local?.adoption?'Binaire local':'Détectée hors CAB'
  return <Overview label={row.name} close={close}>
    <dl>
      <dt>Paquet</dt><dd><a href={row.url}>{row.repository}</a></dd>
      <dt>Version locale</dt><dd>{row.local?.version??'—'}</dd>
      {row.local&&<><dt>Installation</dt><dd>{origin} · {row.local.path}</dd></>}
      <dt>Version Github</dt><dd>{row.remote?.version??'—'}</dd>
      <dt>Canal</dt><dd>{row.major==null?'Stable':row.major+'.x stable'}</dd>
      <dt>Artefact</dt><dd>{row.remote?.name??row.asset}</dd>
    </dl>
    {row.error&&<p role="status">{diagnostics[row.error]??'Dernière vérification en échec.'}</p>}
    {admin&&!action&&row.local&&!row.local.managed&&!row.local.adoption&&row.remote&&!busy&&
      <button type="button" onClick={()=>setAction('install')}>Installer une copie gérée par CAB</button>}
    {admin&&action&&<form onSubmit={submit}>
      <h3>{labels[action]}</h3>
      {action==='uninstall'
        ?<p>{row.local?.adoption?.kind==='debian'?'CAB retire le paquet dive via APT.':
          canRemove?'CAB retire la commande affichée et conserve la configuration et les données.':
          diagnostics[row.local?.adoption_error??'']??'La reprise de cette installation locale est indisponible.'}</p>
        :<p>CAB vérifie l’empreinte de la version {row.remote?.version??'—'}.
          {row.local?.adoption?.kind==='debian'||row.repository==='wagoodman/dive'&&!row.local
            ?' CAB installe le paquet Dive de cette release via APT dans /usr/bin/dive.':
            row.local?.adoption?' CAB remplace et vérifie le binaire au chemin indiqué.':
            ' CAB active la version dans son espace de gestion.'}</p>}
      <button type="submit" disabled={actionBlocked||Boolean(busy)||operation.isPending}>Confirmer · {labels[action]}</button>
    </form>}
    {operation.isError&&<p role="alert">{failure(operation.error)}</p>}
    {!!row.operations.length&&<section aria-label="Historique des opérations">
      <h3>Opérations</h3>
      {row.operations.map((receipt,index)=><details key={receipt.id} open={index===0}>
        <summary>{labels[receipt.intent.action]} · {states[receipt.state]??receipt.state}</summary>
        <ol>{receipt.history.map((state,position)=><li key={position}>{states[state]??state}</li>)}</ol>
        {receipt.error&&<p>{diagnostics[receipt.error]??'Voir l’état de l’installation.'}</p>}
      </details>)}
    </section>}
  </Overview>
}

function IconButton({icon,label,tone,click,disabled}:{icon:keyof typeof icons;label:string;tone?:string;click:()=>void;disabled?:boolean}){
  return <button type="button" title={label} aria-label={label} disabled={disabled}
    className={'lifecycle-icon '+(tone??'')} onClick={click}><ActionIcon path={icons[icon]}/></button>
}

function RefreshButton({row}:{row:Package}){
  const client=useQueryClient()
  const refresh=useMutation({
    mutationFn:()=>api(endpoint+'/'+row.repository+'/refresh',{}),
    onSuccess:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const pending=refresh.isPending||row.refresh_pending
  return <>
    <IconButton icon="refresh" label="Actualiser" disabled={pending} click={()=>refresh.mutate()}/>
    {pending&&<small role="status">Actualisation en cours…</small>}
    {refresh.isError&&<small role="alert">{failure(refresh.error)}</small>}
  </>
}

export function DockerPackageOperation({repository,action,close}:{
  repository:'docker/compose'|'wagoodman/dive';action:Action;close:()=>void
}){
  const catalog=useQuery({queryKey:[endpoint],queryFn:loadCatalog,networkMode:'always'})
  const row=catalog.data?.packages.find(item=>item.repository===repository)
  const name=repository==='docker/compose'?'Docker Compose':'Dive'
  if(row)return <PackageOverview row={row} action={action} admin={catalog.data?.admin??false}
    close={close} onQueued={close}/>
  return <Overview label={name} close={close}>
    <p role="status">{catalog.isPending?'Lecture du catalogue GitHub…':'La fiche '+name+' est indisponible.'}</p>
  </Overview>
}

export function DevOpsGithubPackages(){
  const query=useQuery({queryKey:[endpoint],queryFn:loadCatalog,networkMode:'always',refetchInterval:5000})
  const navigation=useTableSearch()
  const [selected,setSelected]=useState<{repository:string;action?:Action}>()
  const [seed,setSeed]=useState<PackageSeed>()
  const [editing,setEditing]=useState<string>()
  const packages=query.data?.packages??[]
  const admin=query.data?.admin??false
  const filtered=filterTableRows(packages,navigation.query,row=>[
    row.name,row.repository,row.local?.version,row.remote?.version,row.error,
  ])
  const {rows,current,pages}=tablePage(sortPackageRows(filtered,row=>[row.name,row.repository]),navigation.page)
  const selectedRow=packages.find(row=>row.repository===selected?.repository)
  const editedRow=packages.find(row=>row.repository===editing)
  function add(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    const fields=new FormData(event.currentTarget)
    setSeed({name:String(fields.get('name')).trim(),url:String(fields.get('url')).trim()})
  }
  return <>
    <PackageCatalogActions engine="github"/>
    {query.isError&&<p role="alert">Impossible de lire le catalogue.</p>}
    <div className="table-wrap">
      <table className="monitor-table" aria-label="Paquets Github">
        <thead><tr>
          <th scope="col" aria-sort="ascending">Application<br/>Paquet</th>
          <th scope="col">Version Locale</th><th scope="col">Version Github</th>
          <th scope="col">État</th><th scope="col">Horodatage</th><th scope="col">Actions</th>
        </tr></thead>
        <tbody>
          {rows.map(row=>{
            const open=(action?:Action)=>setSelected({repository:row.repository,action})
            const state=row.error?{icon:'warning',label:'Avertissement · Voir le détail',tone:'historical'}:
              !row.local?{icon:row.checked_at?'absent':'pending',label:row.checked_at?'Absent':'En attente de relevé',tone:''}:
              {icon:'check',label:'Installé',tone:'ready'}
            return <tr key={row.repository} className={row.outdated?'package-update-row':undefined}>
              <td data-label="Application / Paquet"><button type="button" className="text-button" onClick={()=>open()}>{row.name}</button>
                <small><a href={row.url} title={row.url}>{row.repository}</a></small></td>
              <td data-label="Version Locale">{row.local?.version??'—'}</td>
              <td data-label="Version Github">{row.remote?.version??'—'}</td>
              <td data-label="État"><div className="package-status-icons">
                <IconButton icon={state.icon as keyof typeof icons} label={state.label} tone={state.tone} click={()=>open()}/>
                {row.outdated&&<PackageUpdateIndicator open={()=>open()}/>}
              </div></td>
              <SessionTimestampCell value={row.checked_at??''}/>
              <td data-label="Actions"><div className="session-actions">{admin&&<>
                <IconButton icon="edit" label="Éditer" click={()=>setEditing(row.repository)}/>
                <RefreshButton row={row}/>
                {!row.local&&<IconButton icon="install" label="Installer" click={()=>open('install')}/>}
                {row.local&&row.outdated&&<IconButton icon="update" label="Mettre à jour" click={()=>open('update')}/>}
                {row.local&&<IconButton icon="uninstall" label="Désinstaller" click={()=>open('uninstall')}/>}
              </>}</div></td>
            </tr>
          })}
          <TableFiller count={rows.length} columns={6} empty={query.isPending?'Chargement du catalogue…':
            navigation.query?'Aucun résultat.':'Aucun paquet Github enregistré.'}/>
        </tbody>
      </table>
    </div>
    <TableNavigation {...navigation} {...{current,pages}} total={filtered.length}
      label="Navigation des paquets Github" searchLabel="Rechercher un paquet Github"/>
    {admin&&<form onSubmit={add} aria-label="Ajouter un paquet Github">
      <h2>Ajouter un paquet Github</h2>
      <label>Nom <input name="name" required maxLength={120}/></label>
      <label>URL Github <input name="url" type="url" required maxLength={250} placeholder="https://github.com/propriétaire/dépôt"/></label>
      <button type="submit">Ajouter</button>
    </form>}
    {seed&&<AddPackage seed={seed} close={()=>setSeed(undefined)}/>}
    {admin&&editedRow&&<EditPackage key={editedRow.repository} row={editedRow} close={()=>setEditing(undefined)}/>}
    {selectedRow&&<PackageOverview row={selectedRow} action={selected?.action} admin={admin} close={()=>setSelected(undefined)}/>}
  </>
}
