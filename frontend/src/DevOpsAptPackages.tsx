import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {useEffect,useRef,useState,type KeyboardEvent,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {PackageCatalogActions,PackageUpdateIndicator} from './SystemUpdate'
import {api,ApiError} from './api'
import {SessionTimestampCell} from './SessionLifecycle'
import {filterTableRows,sortPackageRows,TableFiller,TableNavigation,tablePage,useTableSearch} from './TableNavigation'

export const endpoint='devops/apt-packages'
const aptTabs=[{id:'packages',label:'Paquets'},{id:'sources',label:'Dépôts'}] as const
const labels={
  install:'Installer',update:'Mettre à jour',uninstall:'Désinstaller','refresh-package':'Actualiser',
  'prepare-source':'Préparer le dépôt','switch-source':'Changer de source','downgrade-source':'Confirmer le retour de version',
  add:'Ajouter un dépôt',edit:'Éditer',activate:'Activer le dépôt',deactivate:'Désactiver le dépôt',refresh:'Actualiser',
} as const
export type Action=keyof typeof labels
type Receipt={id:string;action:Action;state:string;at:string;error:string|null}
export type Package={
  id?:string
  postgresql?:{
    major:string;source:'debian'|'pgdg';local_source:'debian'|'pgdg'|null;observed:boolean
    supported:boolean;binary:string;clusters:{name:string;directory:string;size:number|null;status:string;port:string}[]
    checked_links:Record<string,{local:string|null;candidate:string|null}>
  }
  package:string;name:string;repository:string;repository_name:string|null;links:string[]
  link_repositories:Record<string,string>;metadata_revision:number
  local:string|null;candidate:string|null;outdated:boolean;checked_at:string|null;actions:Action[];operations:Receipt[]
}
export type Repository={
  id:string;name:string;uri:string;suite:string;components:string;architectures:string;key_url:string
  active:boolean;configurable:boolean;checked_at:string|null;keys:{fingerprint:string;expires:string|null}[]
  operations:Receipt[];error:string|null
}
export type Catalog={admin:boolean;busy:boolean;packages:Package[];repositories:Repository[];error:string|null}
export type Selection={kind:'package'|'source'|'postgresql';name:string;action?:Action}
type PackageDraft={name:string;package:string;linked:string;repositories:Record<string,string>}
type Options=Record<string,{id:string;name:string;version:string}[]>
type SourceInput={name:string;uri:string;suite:string;components:string;architectures:string;key_url:string;fingerprint:string}
type Plan={digest:string;plan:{
  before?:string|null;activation?:unknown
  clusters?:{name:string;directory:string;status:string;port:string}[]
  targets?:string[];kept?:Record<string,string>;changes?:{action:string;package:string;version:string|null}[]}}

const diagnostics:Record<string,string>={
  'apt-package-not-in-active-index':'Ce paquet ne figure dans aucun index APT actif.',
  'apt-package-repository-required':'Sélectionnez le dépôt des paquets proposés par plusieurs sources.',
  'apt-package-metadata-changed':'La fiche a changé. Rouvrez-la pour repartir des dernières métadonnées.',
  'apt-package-repository-changed':'La provenance a changé. Vérifiez de nouveau les dépôts.',
  'apt-package-already-registered':'Ce paquet figure déjà dans le catalogue.',
  'apt-package-source-unavailable':'Le paquet est indisponible dans le dépôt sélectionné.',
  'apt-package-origin-ambiguous':'APT ne confirme pas l’origine choisie pour cette version.',
  'apt-package-origin-mismatch':'APT a sélectionné une autre provenance.',
  'apt-package-removal-outside-plan':'APT prévoit une modification en dehors du retrait demandé.',
  'apt-state-changed':'L’état APT a changé. Préparez un nouveau plan et confirmez-le.',
  'apt-source-used-by-package':'Un paquet CAB installé utilise ce dépôt.',
  'apt-source-shared':'Cette entrée APT regroupe plusieurs sources ou déclarations.',
  'apt-source-changed':'La déclaration APT a changé. Actualisez le relevé.',
  'apt-source-fields-invalid':'Vérifiez la suite, les composants et les architectures.',
  'apt-source-duplicate':'Une source APT porte déjà cette URL et cette suite.',
  'apt-key-required':'Une URL de clé HTTPS ou un trousseau APT dédié est nécessaire.',
  'apt-key-invalid':'La clé du dépôt est invalide, expirée ou différente de l’empreinte saisie.',
  'apt-key-unavailable':'Métadonnées de clé indisponibles.',
  'apt-observation-unavailable':'Le relevé APT est indisponible. Le dernier relevé est conservé.',
  'apt-operation-pending':'Une autre opération APT est en cours ou son effet reste à vérifier.',
  'apt-source-inactive':'Préparez le dépôt et ses index avant de confirmer l’opération.',
  'apt-postgresql-managed-catalog':'Les serveurs PostgreSQL de cette Debian sont définis par le catalogue CAB.',
  'apt-postgresql-identity-fixed':'Le paquet serveur, son dépôt et le lien psql restent associés à la variante.',
  'apt-postgresql-used-by-cab':'Ce serveur PostgreSQL est utilisé par CAB.',
  'apt-postgresql-source-unknown':'La provenance du paquet PostgreSQL installé est indéterminée.',
  'apt-postgresql-source-changed':'La provenance locale a changé depuis le dernier relevé.',
  'apt-postgresql-downgrade-confirmation-required':'Préparez et confirmez le retour à la version proposée.',
  'apt-postgresql-extensions-unverified':'La compatibilité des extensions installées doit être vérifiée avant le changement de source.',
  'apt-postgresql-cluster-unavailable':'L’état des clusters PostgreSQL reste à vérifier.',
  'apt-postgresql-preference-conflict':'Une préférence APT locale empêche CAB d’appliquer la provenance choisie.',
  'apt-postgresql-other-major':'Le plan modifierait une autre majeure PostgreSQL.',
  'apt-operation-unconfirmed':'L’effet de l’opération reste à vérifier.',
  'apt-command-failed':'APT a refusé la commande ou la source.',
}
const states:Record<string,string>={pending:'En attente',running:'En cours',completed:'Terminé',failed:'Échec',unknown:'Effet à vérifier'}
const keptReasons:Record<string,string>={
  'already-installed':'Déjà installé avant CAB',shared:'Utilisé par une autre application CAB',required:'Encore requis par APT',
}
const icons:Record<Action,string>={
  add:'M12 5v14M5 12h14',edit:'M4 20l5-1L20 8l-4-4L5 15zM13 7l4 4',
  install:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
  update:'M12 15V3m-5 5 5-5 5 5M4 16v5h16v-5',
  uninstall:'M4 6h16M9 6V3h6v3m3 0-1 15H7L6 6m4 4v7m4-7v7',
  activate:'M12 2v10m5-7a8 8 0 1 1-10 0',
  deactivate:'M5 5l14 14m-2-14a8 8 0 0 1 2 10M5 9a8 8 0 0 0 10 10',
  refresh:'M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5',
  'prepare-source':'M4 5h16v13H4zM6 9h12m-9 5h6',
  'switch-source':'M3 8h17m-4-4 4 4-4 4M21 16H4m4-4-4 4 4 4',
  'downgrade-source':'M12 3v15m-5-5 5 5 5-5',
  'refresh-package':'M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5',
}

export function message(error:unknown){
  if(error instanceof ApiError) return diagnostics[error.code]??error.code
  if(typeof error==='string') return diagnostics[error]??error
  return 'Impossible de joindre le moteur APT.'
}
function actionPath(selection:Selection){
  return `devops/apt-actions/${selection.kind}/${encodeURIComponent(selection.name)}`
}
function Icon({action,click,disabled}:{action:Action;click:()=>void;disabled?:boolean}){
  return <button type="button" className="lifecycle-icon" aria-label={labels[action]} title={labels[action]}
    onClick={click} disabled={disabled}><ActionIcon path={icons[action]}/></button>
}
export function Dialog({title,close,children,closeLabel='Fermer',saving=false}:{
  title:string;close:()=>void;children:ReactNode;closeLabel?:string;saving?:boolean
}){
  const ref=useRef<HTMLDialogElement>(null)
  useEffect(()=>{ref.current?.showModal()},[])
  return <dialog ref={ref} className="lifecycle-dialog" aria-label={title}
    onCancel={event=>{event.preventDefault();if(!saving)close()}}>
    <h2>{title}</h2>
    {children}
    <p><button type="button" className="secondary-button" disabled={saving} onClick={close}>{closeLabel}</button></p>
  </dialog>
}
export function Receipts({items}:{items:Receipt[]}){
  return items.length>0&&<section aria-label="Opérations">
    <h3>Opérations</h3>
    {items.map(item=><details key={item.id}>
      <summary>{labels[item.action]} · {states[item.state]??item.state}</summary>
      <p>Reçu {item.id}</p>
      <time dateTime={item.at}>{new Date(item.at).toLocaleString('fr-FR')}</time>
      {item.error&&<p>{message(item.error)}</p>}
    </details>)}
  </section>
}

export function Confirmation({selection,repository,busy}:{selection:Selection;repository?:Repository;busy:boolean}){
  const action=selection.action
  const path=actionPath(selection)
  const client=useQueryClient()
  const [values,setValues]=useState<SourceInput>({
    name:repository?.name??'',uri:repository?.uri??'',suite:repository?.suite??'trixie',
    components:repository?.components??'main',architectures:repository?.architectures??'',
    key_url:repository?.key_url??'',fingerprint:'',
  })
  const editing=action==='add'||action==='edit'
  const [requestId]=useState(()=>crypto.randomUUID())
  const preview=useMutation({mutationFn:()=>api<Plan>(path+'/plan',{action,source:editing?values:undefined})})
  const request=useMutation({
    mutationFn:()=>api(path+'/operations',{action,source:editing?values:undefined,confirmed:true,
      digest:preview.data?.digest,request_id:requestId}),
    onSuccess:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const result=preview.data?.plan
  if(!action) return null
  return <section aria-label={labels[action]}>
    {editing&&<form onSubmit={event=>{event.preventDefault();preview.mutate()}}>
      {(Object.entries({
        name:'Nom du dépôt',uri:'URL du dépôt',key_url:'URL de la clé GPG',suite:'Suite',
        components:'Composants',architectures:'Architectures',fingerprint:'Empreinte GPG attendue',
      }) as [keyof SourceInput,string][]).map(([field,label])=><label key={field}>{label} <input
        value={values[field]} required={field==='name'||field==='uri'||field==='suite'||(action==='add'&&field==='key_url')}
        onChange={event=>{setValues({...values,[field]:event.target.value});preview.reset()}}/></label>)}
      <button type="submit" disabled={busy||preview.isPending||request.isSuccess}>Préparer</button>
    </form>}
    {!editing&&action!=='refresh-package'&&!result&&<button type="button" disabled={busy||preview.isPending}
      onClick={()=>preview.mutate()}>Préparer · {labels[action]}</button>}
    {action==='refresh-package'&&selection.kind==='postgresql'&&repository&&!repository.active&&
      <p>Le dépôt {repository.name} est inactif. Actualiser relève les paquets locaux et les index actifs.
        L’activation du dépôt fait l’objet d’une confirmation distincte.</p>}
    {result&&<div>
      {action==='prepare-source'&&<p>{result.activation?'Le dépôt sera activé et ses index signés seront actualisés.':
        'Les index signés du dépôt seront actualisés.'}</p>}
      {selection.kind==='postgresql'&&action==='uninstall'&&<p>Les données et les configurations sont conservées.</p>}
      {selection.kind==='postgresql'&&result.before&&<p>Version installée · {result.before}</p>}
      {selection.kind==='postgresql'&&result.clusters?.map(cluster=><p key={cluster.name}>
        {cluster.name} · port {cluster.port} · {cluster.directory}
        {action!=='uninstall'&&result.targets?.length&&cluster.status.startsWith('online')?' · redémarrage prévu':null}
      </p>)}
      {result.changes&&<ul>{result.changes.map((item,index)=><li key={index}>
        {item.action==='Remv'?'Retirer':'Installer'} {item.package} {item.version}
      </li>)}</ul>}
      {Object.entries(result.kept??{}).map(([name,reason])=><p key={name}>{name} · {keptReasons[reason]??reason}</p>)}
    </div>}
    {(result||action==='refresh-package')&&<button type="button" disabled={busy||request.isPending||request.isSuccess}
      onClick={()=>request.mutate()}>Confirmer · {labels[action]}</button>}
    {preview.isError&&<p role="alert">{message(preview.error)}</p>}
    {request.isError&&<p role="alert">{message(request.error)}</p>}
    {request.isSuccess&&<p role="status">Demande enregistrée.</p>}
  </section>
}

function RepositoryIndex({repository}:{repository:Repository}){
  const navigation=useTableSearch()
  const query=useQuery({
    queryKey:['apt-repository-index',repository.id,navigation.query,navigation.page,repository.operations[0]?.at],
    queryFn:()=>api<{items:{package:string;architecture:string;version:string}[];page:number;total:number}>(
      `devops/apt-repositories/${encodeURIComponent(repository.id)}/packages?`+
      new URLSearchParams({query:navigation.query,page:String(navigation.page)})),
  })
  const rows=query.data?.items??[]
  const total=query.data?.total??0
  return <>
    <h3>Paquets du dépôt</h3>
    {query.isError&&<p role="alert">{message(query.error)}</p>}
    <div className="table-wrap"><table className="monitor-table" aria-label="Paquets du dépôt">
      <thead><tr><th>Paquet</th><th>Version</th><th>Architecture</th></tr></thead>
      <tbody>{rows.map(item=><tr key={JSON.stringify(item)}>
        <td>{item.package}</td><td>{item.version}</td><td>{item.architecture}</td>
      </tr>)}<TableFiller count={rows.length} columns={3}
        empty={query.isPending?'Chargement de l’index…':'Aucun paquet dans cet index.'}/></tbody>
    </table></div>
    <TableNavigation {...navigation} current={query.data?.page??1} pages={Math.max(1,Math.ceil(total/10))}
      total={total} label="Navigation des paquets du dépôt" searchLabel="Rechercher dans le dépôt"/>
  </>
}

export function RepositoryDetails({repository,showIndex=true}:{repository:Repository;showIndex?:boolean}){
  return <>
    <p>{repository.uri} · {repository.suite}</p>
    {repository.error&&<p role="status">{message(repository.error)}</p>}
    <Receipts items={repository.operations}/>
    {showIndex&&<>
      <h3>Clés GPG</h3>
      {repository.keys.length?<dl>{repository.keys.map(key=><div key={key.fingerprint}>
        <dt style={{overflowWrap:'anywhere'}}>{key.fingerprint}</dt>
        <dd>{key.expires?'Valide jusqu’au '+new Date(key.expires).toLocaleDateString('fr-FR'):'Date de validité indisponible'}</dd>
      </div>)}</dl>:<p>Aucune clé relevée.</p>}
      <RepositoryIndex repository={repository}/>
    </>}
  </>
}

function AddPackageOverview({busy,close}:{busy:boolean;close:()=>void}){
  const client=useQueryClient()
  const empty={name:'',package:'',linked:'',repositories:{}}
  const [draft,setDraft]=useState<PackageDraft>(empty)
  const discovery=useMutation({mutationFn:()=>api<{options:Options}>(endpoint+'/discover',draft)})
  const register=useMutation({
    mutationFn:()=>api(endpoint,draft),
    onSuccess:()=>{setDraft(empty);discovery.reset();return client.invalidateQueries({queryKey:[endpoint]})},
  })
  function update(field:'name'|'package'|'linked',value:string){
    setDraft({...draft,[field]:value,repositories:{}})
    discovery.reset()
    register.reset()
  }
  const pending=discovery.isPending||register.isPending
  return <Dialog title="Ajouter un paquet APT" close={close} closeLabel={register.isSuccess?'Fermer':'Annuler'} saving={pending}>
    <form onSubmit={event=>{
      event.preventDefault()
      if(pending||busy)return
      if(discovery.data)register.mutate()
      else discovery.mutate()
    }}>
      <fieldset disabled={pending||busy} style={{border:0,padding:0,margin:0,minWidth:0}}>
        <label>Nom de l’application <input required value={draft.name} onChange={event=>update('name',event.target.value)}/></label>
        <label>Nom exact du paquet APT <input required value={draft.package} onChange={event=>update('package',event.target.value)}/></label>
        <label>Paquets APT liés (séparés par des virgules) <input value={draft.linked} onChange={event=>update('linked',event.target.value)}/></label>
        {Object.entries(discovery.data?.options??{}).filter(([,choices])=>choices.length>1).map(([name,choices])=><label key={name}>
          Dépôt pour {name} <select required value={draft.repositories[name]??''}
            onChange={event=>setDraft({...draft,repositories:{...draft.repositories,[name]:event.target.value}})}>
            <option value="">Choisir un dépôt</option>
            {choices.map(choice=><option key={choice.id} value={choice.id}>{choice.name} · {choice.version}</option>)}
          </select>
        </label>)}
        <button type="submit">{discovery.data?'Ajouter':'Vérifier'}</button>
      </fieldset>
      {busy&&<p role="status">{message('apt-operation-pending')}</p>}
      {(discovery.isError||register.isError)&&<p role="alert">{message(discovery.error??register.error)}</p>}
      {register.isSuccess&&<p role="status">Paquet ajouté au catalogue.</p>}
    </form>
  </Dialog>
}

function EditPackage({row,busy,close}:{row:Package;busy:boolean;close:()=>void}){
  const client=useQueryClient()
  const [expectedRevision]=useState(row.metadata_revision)
  const requiredLink=row.postgresql?'postgresql-client-'+row.postgresql.major:null
  const [initialLinks]=useState(requiredLink
    ? ['psql',...row.links.filter(link=>link!==requiredLink)].join(', ')
    : row.links.join(', '))
  const [draft,setDraft]=useState<PackageDraft>(()=>({
    name:row.name,package:row.package,linked:initialLinks,
    repositories:{...row.link_repositories,[row.package]:row.repository},
  }))
  const linked=requiredLink
    ? draft.linked.split(',').map(link=>link.trim()==='psql'?requiredLink:link.trim()).join(', ')
    : draft.linked
  const requiredLinkMissing=requiredLink!==null&&!linked.split(',').some(link=>link.trim()===requiredLink)
  const discovery=useMutation({
    mutationFn:()=>api<{options:Options}>(endpoint+'/discover',{
      ...draft,linked,repositories:{},variant:row.postgresql?row.id:undefined,
    }),
    onSuccess:({options})=>setDraft(current=>{
      const repositories:Record<string,string>={}
      for(const [name,choices] of Object.entries(options)){
        const currentChoice=choices.find(choice=>choice.id===current.repositories[name])
        const choice=currentChoice??(choices.length===1?choices[0]:undefined)
        if(choice)repositories[name]=choice.id
      }
      return {...current,repositories}
    }),
  })
  const save=useMutation({
    mutationFn:()=>api(endpoint+'/'+encodeURIComponent(row.id??row.package)+'/metadata',{
      name:draft.name,linked,repositories:draft.repositories,expected_revision:expectedRevision,
    }),
    onSuccess:async()=>{await client.invalidateQueries({queryKey:[endpoint]});close()},
  })
  const pending=save.isPending||discovery.isPending
  const mustVerify=draft.linked!==initialLinks&&!discovery.data
  const choicesMissing=Object.keys(discovery.data?.options??{}).some(name=>!draft.repositories[name])
  return <Dialog title={'Éditer '+row.name} close={close} closeLabel="Annuler" saving={save.isPending}>
    <dl><dt>Paquet APT</dt><dd>{row.package}</dd><dt>Dépôt enregistré</dt><dd>{row.repository_name??'—'}</dd></dl>
    <form onSubmit={event=>{
      event.preventDefault()
      if(!pending&&!busy&&!mustVerify&&!choicesMissing&&!requiredLinkMissing)save.mutate()
    }}>
      <label>Nom de l’application <input required maxLength={120} value={draft.name} disabled={pending}
        onChange={event=>setDraft({...draft,name:event.target.value})}/></label>
      {requiredLink&&<p>Paquet lié obligatoire · {requiredLink} (psql)</p>}
      <label>{requiredLink?'Paquets liés additionnels':'Paquets liés'} (séparés par des virgules) <input value={draft.linked} disabled={pending}
        onChange={event=>{setDraft({...draft,linked:event.target.value});discovery.reset()}}/></label>
      {requiredLinkMissing&&<p role="status">Conservez psql dans la liste des paquets liés.</p>}
      <button type="button" className="secondary-button" disabled={pending||busy||requiredLinkMissing||!draft.name.trim()}
        onClick={()=>discovery.mutate()}>Vérifier les dépôts</button>
      {Object.entries(discovery.data?.options??{}).map(([name,choices])=><label key={name}>
        Dépôt pour {name} <select required disabled={pending} value={draft.repositories[name]??''}
          onChange={event=>setDraft({...draft,repositories:{...draft.repositories,[name]:event.target.value}})}>
          <option value="">Choisir un dépôt</option>
          {choices.map(choice=><option key={choice.id} value={choice.id}>{choice.name} · {choice.version}</option>)}
        </select>
      </label>)}
      <button type="submit" disabled={pending||busy||mustVerify||choicesMissing||requiredLinkMissing}>Enregistrer</button>
    </form>
    {busy&&<p role="status">{message('apt-operation-pending')}</p>}
    {(save.isError||discovery.isError)&&<p role="alert">{message(save.error??discovery.error)}</p>}
  </Dialog>
}

function Packages({data,open}:{data?:Catalog;open:(selection:Selection)=>void}){
  const navigation=useTableSearch()
  const filtered=filterTableRows(data?.packages??[],navigation.query,row=>[row.name,row.package,row.repository_name,row.local,row.candidate])
  const {rows,current,pages}=tablePage(sortPackageRows(filtered,row=>[row.name,row.package,row.postgresql?.source]),navigation.page)
  return <>
    <div className="table-wrap"><table className="monitor-table" aria-label="Paquets APT gérés">
      <thead><tr><th scope="col" aria-sort="ascending">Application<br/>Paquet</th><th scope="col">Dépôt</th><th scope="col">Version locale</th>
        <th scope="col">Version APT</th><th scope="col">État</th><th scope="col">Horodatage</th><th scope="col">Actions</th></tr></thead>
      <tbody>{rows.map(row=>{
        const details=(action?:Action)=>open({kind:row.postgresql?'postgresql':'package',name:row.id??row.package,action})
        return <tr key={row.id??row.package} className={row.outdated?'package-update-row':undefined}>
          <td><button className="text-button" type="button" onClick={()=>details()}>{row.name}</button><small>{row.package}</small></td>
          <td>{row.repository_name??'—'}</td><td>{row.local??'—'}</td><td>{row.candidate??'—'}</td>
          <td data-label="État"><div className="package-status-icons">
            <PackageState row={row} error={data?.error} open={()=>details()}/>
            {row.outdated&&<PackageUpdateIndicator open={()=>details()}/>}
          </div></td>
          <SessionTimestampCell value={row.checked_at??''}/>
          <td><div className="session-actions">
            {data?.admin&&<Icon action="edit" click={()=>details('edit')}/>}
            {row.actions.map(action=><Icon key={action} action={action} click={()=>details(action)}/>)}
          </div></td>
        </tr>
      })}<TableFiller count={rows.length} columns={7} empty={data?'Aucun résultat.':'Chargement du catalogue…'}/></tbody>
    </table></div>
    <TableNavigation {...navigation} {...{current,pages}} total={filtered.length}
      label="Navigation des paquets APT" searchLabel="Rechercher un paquet APT"/>
  </>
}

function PackageState({row,error,open}:{row:Package;error?:string|null;open:()=>void}){
  const operation=row.operations[0]?.state
  const pending=operation==='pending'||operation==='running'||operation==='unknown'
  const label=pending?states[operation]:error?message(error):
    row.local?'Installé':row.checked_at?'Absent':'En attente de relevé'
  const path=pending?icons.refresh:error?'M12 3 2 21h20L12 3zM12 9v5m0 3v.1':
    row.local?'m4 12 5 5L20 6':row.checked_at?'M5 12h14':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18m0 4v5l3 2'
  return <button type="button" className={'lifecycle-icon '+(row.local&&!pending&&!error?'ready':'')}
    aria-label={label} title={label} onClick={open}><ActionIcon path={path}/></button>
}

function RepositoryKey({row,open}:{row:Repository;open:()=>void}){
  const key=row.keys[0]
  if(!key)return <>—</>
  const value=<>
    <span title={key.fingerprint}>{key.fingerprint}</span>
    {key.expires&&<small>Valide jusqu’au {new Date(key.expires).toLocaleDateString('fr-FR')}</small>}
  </>
  const label=`Afficher les ${row.keys.length} clés GPG de ${row.name}`
  return row.keys.length>1?<button type="button" className="text-button" aria-label={label} title={label}
    onClick={open}>{value}</button>:value
}

// Brand paths from Simple Icons (CC0), including the archived Microsoft and VS Code marks.
const repositoryLogos = [
  {name: /^(?:Debian)\b/i, label: 'Debian', color: '#D70A53',
    path: 'M13.88 12.685c-.4 0 .08.2.601.28.14-.1.27-.22.39-.33a3.001 3.001 0 01-.99.05m2.14-.53c.23-.33.4-.69.47-1.06-.06.27-.2.5-.33.73-.75.47-.07-.27 0-.56-.8 1.01-.11.6-.14.89m.781-2.05c.05-.721-.14-.501-.2-.221.07.04.13.5.2.22M12.38.31c.2.04.45.07.42.12.23-.05.28-.1-.43-.12m.43.12l-.15.03.14-.01V.43m6.633 9.944c.02.64-.2.95-.38 1.5l-.35.181c-.28.54.03.35-.17.78-.44.39-1.34 1.22-1.62 1.301-.201 0 .14-.25.19-.34-.591.4-.481.6-1.371.85l-.03-.06c-2.221 1.04-5.303-1.02-5.253-3.842-.03.17-.07.13-.12.2a3.551 3.552 0 012.001-3.501 3.361 3.362 0 013.732.48 3.341 3.342 0 00-2.721-1.3c-1.18.01-2.281.76-2.651 1.57-.6.38-.67 1.47-.93 1.661-.361 2.601.66 3.722 2.38 5.042.27.19.08.21.12.35a4.702 4.702 0 01-1.53-1.16c.23.33.47.66.8.91-.55-.18-1.27-1.3-1.48-1.35.93 1.66 3.78 2.921 5.261 2.3a6.203 6.203 0 01-2.33-.28c-.33-.16-.77-.51-.7-.57a5.802 5.803 0 005.902-.84c.44-.35.93-.94 1.07-.95-.2.32.04.16-.12.44.44-.72-.2-.3.46-1.24l.24.33c-.09-.6.74-1.321.66-2.262.19-.3.2.3 0 .97.29-.74.08-.85.15-1.46.08.2.18.42.23.63-.18-.7.2-1.2.28-1.6-.09-.05-.28.3-.32-.53 0-.37.1-.2.14-.28-.08-.05-.26-.32-.38-.861.08-.13.22.33.34.34-.08-.42-.2-.75-.2-1.08-.34-.68-.12.1-.4-.3-.34-1.091.3-.25.34-.74.54.77.84 1.96.981 2.46-.1-.6-.28-1.2-.49-1.76.16.07-.26-1.241.21-.37A7.823 7.824 0 0017.702 1.6c.18.17.42.39.33.42-.75-.45-.62-.48-.73-.67-.61-.25-.65.02-1.06 0C15.082.73 14.862.8 13.8.4l.05.23c-.77-.25-.9.1-1.73 0-.05-.04.27-.14.53-.18-.741.1-.701-.14-1.431.03.17-.13.36-.21.55-.32-.6.04-1.44.35-1.18.07C9.6.68 7.847 1.3 6.867 2.22L6.838 2c-.45.54-1.96 1.611-2.08 2.311l-.131.03c-.23.4-.38.85-.57 1.261-.3.52-.45.2-.4.28-.6 1.22-.9 2.251-1.16 3.102.18.27 0 1.65.07 2.76-.3 5.463 3.84 10.776 8.363 12.006.67.23 1.65.23 2.49.25-.99-.28-1.12-.15-2.08-.49-.7-.32-.85-.7-1.34-1.13l.2.35c-.971-.34-.57-.42-1.361-.67l.21-.27c-.31-.03-.83-.53-.97-.81l-.34.01c-.41-.501-.63-.871-.61-1.161l-.111.2c-.13-.21-1.52-1.901-.8-1.511-.13-.12-.31-.2-.5-.55l.14-.17c-.35-.44-.64-1.02-.62-1.2.2.24.32.3.45.33-.88-2.172-.93-.12-1.601-2.202l.15-.02c-.1-.16-.18-.34-.26-.51l.06-.6c-.63-.74-.18-3.102-.09-4.402.07-.54.53-1.1.88-1.981l-.21-.04c.4-.71 2.341-2.872 3.241-2.761.43-.55-.09 0-.18-.14.96-.991 1.26-.7 1.901-.88.7-.401-.6.16-.27-.151 1.2-.3.85-.7 2.421-.85.16.1-.39.14-.52.26 1-.49 3.151-.37 4.562.27 1.63.77 3.461 3.011 3.531 5.132l.08.02c-.04.85.13 1.821-.17 2.711l.2-.42M9.54 13.236l-.05.28c.26.35.47.73.8 1.01-.24-.47-.42-.66-.75-1.3m.62-.02c-.14-.15-.22-.34-.31-.52.08.32.26.6.43.88l-.12-.36m10.945-2.382l-.07.15c-.1.76-.34 1.511-.69 2.212.4-.73.65-1.541.75-2.362M12.45.12c.27-.1.66-.05.95-.12-.37.03-.74.05-1.1.1l.15.02M3.006 5.142c.07.57-.43.8.11.42.3-.66-.11-.18-.1-.42m-.64 2.661c.12-.39.15-.62.2-.84-.35.44-.17.53-.2.83'},
  {name: /^(?:Docker)\b/i, label: 'Docker', color: '#2496ED',
    path: 'M20.5 5A2.5 2.5 0 0 0 18 7.5 2.5 2.5 0 0 0 15.5 5H12v2a3 3 0 0 0 3 3h1.5v1.5H15A4.5 4.5 0 0 1 10.5 7V5H4a4 4 0 0 0-4 4v6a4 4 0 0 0 4 4h11a4 4 0 0 0 4-4v-5h2a3 3 0 0 0 3-3V5Z'},
  {name: /^(?:MongoDB)\b/i, label: 'MongoDB', color: '#13AA52',
    path: 'M17.193 9.555c-1.264-5.58-4.252-7.414-4.573-8.115-.28-.394-.53-.954-.735-1.44-.036.495-.055.685-.523 1.184-.723.566-4.438 3.682-4.74 10.02-.282 5.912 4.27 9.435 4.888 9.884l.07.05A73.49 73.49 0 0111.91 24h.481c.114-1.032.284-2.056.51-3.07.417-.296.604-.463.85-.693a11.342 11.342 0 003.639-8.464c.01-.814-.103-1.662-.197-2.218zm-5.336 8.195s0-8.291.275-8.29c.213 0 .49 10.695.49 10.695-.381-.045-.765-1.76-.765-2.405z'},
  {name: /^(?:NVIDIA)\b/i, label: 'NVIDIA', color: '#76B900',
    path: 'M8.948 8.798v-1.43a6.7 6.7 0 0 1 .424-.018c3.922-.124 6.493 3.374 6.493 3.374s-2.774 3.851-5.75 3.851c-.398 0-.787-.062-1.158-.185v-4.346c1.528.185 1.837.857 2.747 2.385l2.04-1.714s-1.492-1.952-4-1.952a6.016 6.016 0 0 0-.796.035m0-4.735v2.138l.424-.027c5.45-.185 9.01 4.47 9.01 4.47s-4.08 4.964-8.33 4.964c-.37 0-.733-.035-1.095-.097v1.325c.3.035.61.062.91.062 3.957 0 6.82-2.023 9.593-4.408.459.371 2.34 1.263 2.73 1.652-2.633 2.208-8.772 3.984-12.253 3.984-.335 0-.653-.018-.971-.053v1.864H24V4.063zm0 10.326v1.131c-3.657-.654-4.673-4.46-4.673-4.46s1.758-1.944 4.673-2.262v1.237H8.94c-1.528-.186-2.73 1.245-2.73 1.245s.68 2.412 2.739 3.11M2.456 10.9s2.164-3.197 6.5-3.533V6.201C4.153 6.59 0 10.653 0 10.653s2.35 6.802 8.948 7.42v-1.237c-4.84-.6-6.492-5.936-6.492-5.936z'},
  {name: /^(?:(?:PostgreSQL|PGDG))\b/i, label: 'PostgreSQL', color: '#336791',
    path: 'M23.5594 14.7228a.5269.5269 0 0 0-.0563-.1191c-.139-.2632-.4768-.3418-1.0074-.2321-1.6533.3411-2.2935.1312-2.5256-.0191 1.342-2.0482 2.445-4.522 3.0411-6.8297.2714-1.0507.7982-3.5237.1222-4.7316a1.5641 1.5641 0 0 0-.1509-.235C21.6931.9086 19.8007.0248 17.5099.0005c-1.4947-.0158-2.7705.3461-3.1161.4794a9.449 9.449 0 0 0-.5159-.0816 8.044 8.044 0 0 0-1.3114-.1278c-1.1822-.0184-2.2038.2642-3.0498.8406-.8573-.3211-4.7888-1.645-7.2219.0788C.9359 2.1526.3086 3.8733.4302 6.3043c.0409.818.5069 3.334 1.2423 5.7436.4598 1.5065.9387 2.7019 1.4334 3.582.553.9942 1.1259 1.5933 1.7143 1.7895.4474.1491 1.1327.1441 1.8581-.7279.8012-.9635 1.5903-1.8258 1.9446-2.2069.4351.2355.9064.3625 1.39.3772a.0569.0569 0 0 0 .0004.0041 11.0312 11.0312 0 0 0-.2472.3054c-.3389.4302-.4094.5197-1.5002.7443-.3102.064-1.1344.2339-1.1464.8115-.0025.1224.0329.2309.0919.3268.2269.4231.9216.6097 1.015.6331 1.3345.3335 2.5044.092 3.3714-.6787-.017 2.231.0775 4.4174.3454 5.0874.2212.5529.7618 1.9045 2.4692 1.9043.2505 0 .5263-.0291.8296-.0941 1.7819-.3821 2.5557-1.1696 2.855-2.9059.1503-.8707.4016-2.8753.5388-4.1012.0169-.0703.0357-.1207.057-.1362.0007-.0005.0697-.0471.4272.0307a.3673.3673 0 0 0 .0443.0068l.2539.0223.0149.001c.8468.0384 1.9114-.1426 2.5312-.4308.6438-.2988 1.8057-1.0323 1.5951-1.6698zM2.371 11.8765c-.7435-2.4358-1.1779-4.8851-1.2123-5.5719-.1086-2.1714.4171-3.6829 1.5623-4.4927 1.8367-1.2986 4.8398-.5408 6.108-.13-.0032.0032-.0066.0061-.0098.0094-2.0238 2.044-1.9758 5.536-1.9708 5.7495-.0002.0823.0066.1989.0162.3593.0348.5873.0996 1.6804-.0735 2.9184-.1609 1.1504.1937 2.2764.9728 3.0892.0806.0841.1648.1631.2518.2374-.3468.3714-1.1004 1.1926-1.9025 2.1576-.5677.6825-.9597.5517-1.0886.5087-.3919-.1307-.813-.5871-1.2381-1.3223-.4796-.839-.9635-2.0317-1.4155-3.5126zm6.0072 5.0871c-.1711-.0428-.3271-.1132-.4322-.1772.0889-.0394.2374-.0902.4833-.1409 1.2833-.2641 1.4815-.4506 1.9143-1.0002.0992-.126.2116-.2687.3673-.4426a.3549.3549 0 0 0 .0737-.1298c.1708-.1513.2724-.1099.4369-.0417.156.0646.3078.26.3695.4752.0291.1016.0619.2945-.0452.4444-.9043 1.2658-2.2216 1.2494-3.1676 1.0128zm2.094-3.988-.0525.141c-.133.3566-.2567.6881-.3334 1.003-.6674-.0021-1.3168-.2872-1.8105-.8024-.6279-.6551-.9131-1.5664-.7825-2.5004.1828-1.3079.1153-2.4468.079-3.0586-.005-.0857-.0095-.1607-.0122-.2199.2957-.2621 1.6659-.9962 2.6429-.7724.4459.1022.7176.4057.8305.928.5846 2.7038.0774 3.8307-.3302 4.7363-.084.1866-.1633.3629-.2311.5454zm7.3637 4.5725c-.0169.1768-.0358.376-.0618.5959l-.146.4383a.3547.3547 0 0 0-.0182.1077c-.0059.4747-.054.6489-.115.8693-.0634.2292-.1353.4891-.1794 1.0575-.11 1.4143-.8782 2.2267-2.4172 2.5565-1.5155.3251-1.7843-.4968-2.0212-1.2217a6.5824 6.5824 0 0 0-.0769-.2266c-.2154-.5858-.1911-1.4119-.1574-2.5551.0165-.5612-.0249-1.9013-.3302-2.6462.0044-.2932.0106-.5909.019-.8918a.3529.3529 0 0 0-.0153-.1126 1.4927 1.4927 0 0 0-.0439-.208c-.1226-.4283-.4213-.7866-.7797-.9351-.1424-.059-.4038-.1672-.7178-.0869.067-.276.1831-.5875.309-.9249l.0529-.142c.0595-.16.134-.3257.213-.5012.4265-.9476 1.0106-2.2453.3766-5.1772-.2374-1.0981-1.0304-1.6343-2.2324-1.5098-.7207.0746-1.3799.3654-1.7088.5321a5.6716 5.6716 0 0 0-.1958.1041c.0918-1.1064.4386-3.1741 1.7357-4.4823a4.0306 4.0306 0 0 1 .3033-.276.3532.3532 0 0 0 .1447-.0644c.7524-.5706 1.6945-.8506 2.802-.8325.4091.0067.8017.0339 1.1742.081 1.939.3544 3.2439 1.4468 4.0359 2.3827.8143.9623 1.2552 1.9315 1.4312 2.4543-1.3232-.1346-2.2234.1268-2.6797.779-.9926 1.4189.543 4.1729 1.2811 5.4964.1353.2426.2522.4522.2889.5413.2403.5825.5515.9713.7787 1.2552.0696.087.1372.1714.1885.245-.4008.1155-1.1208.3825-1.0552 1.717-.0123.1563-.0423.4469-.0834.8148-.0461.2077-.0702.4603-.0994.7662zm.8905-1.6211c-.0405-.8316.2691-.9185.5967-1.0105a2.8566 2.8566 0 0 0 .135-.0406 1.202 1.202 0 0 0 .1342.103c.5703.3765 1.5823.4213 3.0068.1344-.2016.1769-.5189.3994-.9533.6011-.4098.1903-1.0957.333-1.7473.3636-.7197.0336-1.0859-.0807-1.1721-.151zm.5695-9.2712c-.0059.3508-.0542.6692-.1054 1.0017-.055.3576-.112.7274-.1264 1.1762-.0142.4368.0404.8909.0932 1.3301.1066.887.216 1.8003-.2075 2.7014a3.5272 3.5272 0 0 1-.1876-.3856c-.0527-.1276-.1669-.3326-.3251-.6162-.6156-1.1041-2.0574-3.6896-1.3193-4.7446.3795-.5427 1.3408-.5661 2.1781-.463zm.2284 7.0137a12.3762 12.3762 0 0 0-.0853-.1074l-.0355-.0444c.7262-1.1995.5842-2.3862.4578-3.4385-.0519-.4318-.1009-.8396-.0885-1.2226.0129-.4061.0666-.7543.1185-1.0911.0639-.415.1288-.8443.1109-1.3505.0134-.0531.0188-.1158.0118-.1902-.0457-.4855-.5999-1.938-1.7294-3.253-.6076-.7073-1.4896-1.4972-2.6889-2.0395.5251-.1066 1.2328-.2035 2.0244-.1859 2.0515.0456 3.6746.8135 4.8242 2.2824a.908.908 0 0 1 .0667.1002c.7231 1.3556-.2762 6.2751-2.9867 10.5405zm-8.8166-6.1162c-.025.1794-.3089.4225-.6211.4225a.5821.5821 0 0 1-.0809-.0056c-.1873-.026-.3765-.144-.5059-.3156-.0458-.0605-.1203-.178-.1055-.2844.0055-.0401.0261-.0985.0925-.1488.1182-.0894.3518-.1226.6096-.0867.3163.0441.6426.1938.6113.4186zm7.9305-.4114c.0111.0792-.049.201-.1531.3102-.0683.0717-.212.1961-.4079.2232a.5456.5456 0 0 1-.075.0052c-.2935 0-.5414-.2344-.5607-.3717-.024-.1765.2641-.3106.5611-.352.297-.0414.6111.0088.6356.1851z'},
  {name: /^(?:GitLab)\b/i, label: 'GitLab', color: '#FC6D26',
    path: 'm23.6004 9.5927-.0337-.0862L20.3.9814a.851.851 0 0 0-.3362-.405.8748.8748 0 0 0-.9997.0539.8748.8748 0 0 0-.29.4399l-2.2055 6.748H7.5375l-2.2057-6.748a.8573.8573 0 0 0-.29-.4412.8748.8748 0 0 0-.9997-.0537.8585.8585 0 0 0-.3362.4049L.4332 9.5015l-.0325.0862a6.0657 6.0657 0 0 0 2.0119 7.0105l.0113.0087.03.0213 4.976 3.7264 2.462 1.8633 1.4995 1.1321a1.0085 1.0085 0 0 0 1.2197 0l1.4995-1.1321 2.4619-1.8633 5.006-3.7489.0125-.01a6.0682 6.0682 0 0 0 2.0094-7.003z'},
  {name: /^(?:Proxmox)\b/i, label: 'Proxmox', color: '#E57000',
    path: 'M4.928 1.825c-1.09.553-1.09.64-.07 1.78 5.655 6.295 7.004 7.782 7.107 7.782.139.017 7.971-8.542 8.058-8.801.034-.07-.208-.312-.519-.536-.415-.312-.864-.433-1.712-.467-1.59-.104-2.144.242-4.115 2.455-.899 1.003-1.66 1.833-1.66 1.833-.017 0-.76-.813-1.642-1.798S8.473 2.1 8.127 1.91c-.796-.45-2.421-.484-3.2-.086zM1.297 4.367C.45 4.695 0 5.007 0 5.248c0 .121 1.331 1.678 2.94 3.459 1.625 1.78 2.939 3.268 2.939 3.302 0 .035-1.331 1.522-2.94 3.303C1.314 17.11.017 18.683.035 18.822c.086.467 1.504 1.055 2.541 1.055 1.678-.018 2.058-.312 5.603-4.202 1.78-1.954 3.233-3.614 3.233-3.666 0-.069-1.435-1.694-3.199-3.63-2.3-2.508-3.423-3.632-3.96-3.874-.812-.398-2.126-.467-2.956-.138zm18.467.12c-.502.26-1.764 1.505-3.943 3.891-1.763 1.937-3.199 3.562-3.199 3.631 0 .07 1.453 1.712 3.234 3.666 3.544 3.89 3.925 4.184 5.602 4.202 1.038 0 2.455-.588 2.542-1.055.017-.156-1.28-1.712-2.905-3.493-1.608-1.78-2.94-3.285-2.94-3.32 0-.034 1.332-1.539 2.94-3.32C22.72 6.91 24.017 5.352 24 5.214c-.087-.45-1.366-.968-2.473-1.038-.795-.034-1.21.035-1.763.312zM7.954 16.973c-2.144 2.369-3.908 4.374-3.943 4.46-.034.07.208.312.52.537.414.311.864.432 1.711.467 1.574.103 2.161-.26 4.15-2.508.864-.968 1.608-1.78 1.625-1.78s.761.812 1.643 1.798c2.023 2.248 2.559 2.576 4.132 2.49.848-.035 1.297-.156 1.712-.467.311-.225.553-.467.519-.536-.087-.26-7.92-8.819-8.058-8.801-.069 0-1.867 1.954-4.011 4.34z'},
  {name: /^(?:Tailscale)\b/i, label: 'Tailscale', color: 'currentColor',
    path: 'M24 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm-9 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm0-9a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm6-6a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm0-.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM3 24a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm0-.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zm18 .5a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm0-.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM6 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm9-9a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm-3 2.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM6 3a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM3 5.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z'},
  {name: /^(?:MariaDB)\b/i, label: 'MariaDB', color: '#C0765A',
    path: 'M23.157 4.412c-.676.284-.79.31-1.673.372-.65.045-.757.057-1.212.209-.75.246-1.395.75-2.02 1.59-.296.398-1.249 1.913-1.249 1.988 0 .057-.65.998-.915 1.32-.574.713-1.08 1.079-2.14 1.59-.77.36-1.224.524-4.102 1.477-1.073.353-2.133.738-2.367.864-.852.449-1.515 1.036-2.203 1.938-1.003 1.32-.972 1.313-3.042.947a12.264 12.264 0 00-.675-.063c-.644-.05-1.023.044-1.332.334L0 17.193l.177.088c.094.05.353.234.561.398.215.17.461.347.55.391.088.044.17.088.183.101.012.013-.089.17-.228.353-.435.581-.593.871-.574 1.048.019.164.032.17.43.17.517-.006.826-.056 1.261-.208.65-.233 2.058-.94 2.784-1.4.776-.5 1.717-.998 1.956-1.042.082-.02.354-.07.594-.114.58-.107 1.464-.095 2.587.05.108.013.373.045.6.064.227.025.43.057.454.076.026.012.474.037.998.056.934.026 1.104.007 1.3-.189.126-.133.385-.631.498-.985.209-.643.417-.921.366-.492-.113.966-.322 1.692-.713 2.411-.259.499-.663 1.092-.934 1.395-.322.347-.315.36.088.315.619-.063 1.471-.397 2.096-.82.827-.562 1.647-1.691 2.19-3.03.107-.27.22-.22.183.083-.013.094-.038.315-.057.498l-.031.328.353-.202c.833-.48 1.414-1.262 2.127-2.884.227-.518.877-2.922 1.073-3.976a9.64 9.64 0 01.271-1.042c.127-.429.196-.555.48-.858.183-.19.625-.555.978-.808.72-.505.953-.75 1.187-1.205.208-.417.284-1.13.132-1.357-.132-.202-.284-.196-.763.006Z'},
  {name: /^(?:Kubernetes)\b/i, label: 'Kubernetes', color: '#326CE5',
    path: 'M10.204 14.35l.007.01-.999 2.413a5.171 5.171 0 0 1-2.075-2.597l2.578-.437.004.005a.44.44 0 0 1 .484.606zm-.833-2.129a.44.44 0 0 0 .173-.756l.002-.011L7.585 9.7a5.143 5.143 0 0 0-.73 3.255l2.514-.725.002-.009zm1.145-1.98a.44.44 0 0 0 .699-.337l.01-.005.15-2.62a5.144 5.144 0 0 0-3.01 1.442l2.147 1.523.004-.002zm.76 2.75l.723.349.722-.347.18-.78-.5-.623h-.804l-.5.623.179.779zm1.5-3.095a.44.44 0 0 0 .7.336l.008.003 2.134-1.513a5.188 5.188 0 0 0-2.992-1.442l.148 2.615.002.001zm10.876 5.97l-5.773 7.181a1.6 1.6 0 0 1-1.248.594l-9.261.003a1.6 1.6 0 0 1-1.247-.596l-5.776-7.18a1.583 1.583 0 0 1-.307-1.34L2.1 5.573c.108-.47.425-.864.863-1.073L11.305.513a1.606 1.606 0 0 1 1.385 0l8.345 3.985c.438.209.755.604.863 1.073l2.062 8.955c.108.47-.005.963-.308 1.34zm-3.289-2.057c-.042-.01-.103-.026-.145-.034-.174-.033-.315-.025-.479-.038-.35-.037-.638-.067-.895-.148-.105-.04-.18-.165-.216-.216l-.201-.059a6.45 6.45 0 0 0-.105-2.332 6.465 6.465 0 0 0-.936-2.163c.052-.047.15-.133.177-.159.008-.09.001-.183.094-.282.197-.185.444-.338.743-.522.142-.084.273-.137.415-.242.032-.024.076-.062.11-.089.24-.191.295-.52.123-.736-.172-.216-.506-.236-.745-.045-.034.027-.08.062-.111.088-.134.116-.217.23-.33.35-.246.25-.45.458-.673.609-.097.056-.239.037-.303.033l-.19.135a6.545 6.545 0 0 0-4.146-2.003l-.012-.223c-.065-.062-.143-.115-.163-.25-.022-.268.015-.557.057-.905.023-.163.061-.298.068-.475.001-.04-.001-.099-.001-.142 0-.306-.224-.555-.5-.555-.275 0-.499.249-.499.555l.001.014c0 .041-.002.092 0 .128.006.177.044.312.067.475.042.348.078.637.056.906a.545.545 0 0 1-.162.258l-.012.211a6.424 6.424 0 0 0-4.166 2.003 8.373 8.373 0 0 1-.18-.128c-.09.012-.18.04-.297-.029-.223-.15-.427-.358-.673-.608-.113-.12-.195-.234-.329-.349-.03-.026-.077-.062-.111-.088a.594.594 0 0 0-.348-.132.481.481 0 0 0-.398.176c-.172.216-.117.546.123.737l.007.005.104.083c.142.105.272.159.414.242.299.185.546.338.743.522.076.082.09.226.1.288l.16.143a6.462 6.462 0 0 0-1.02 4.506l-.208.06c-.055.072-.133.184-.215.217-.257.081-.546.11-.895.147-.164.014-.305.006-.48.039-.037.007-.09.02-.133.03l-.004.002-.007.002c-.295.071-.484.342-.423.608.061.267.349.429.645.365l.007-.001.01-.003.129-.029c.17-.046.294-.113.448-.172.33-.118.604-.217.87-.256.112-.009.23.069.288.101l.217-.037a6.5 6.5 0 0 0 2.88 3.596l-.09.218c.033.084.069.199.044.282-.097.252-.263.517-.452.813-.091.136-.185.242-.268.399-.02.037-.045.095-.064.134-.128.275-.034.591.213.71.248.12.556-.007.69-.282v-.002c.02-.039.046-.09.062-.127.07-.162.094-.301.144-.458.132-.332.205-.68.387-.897.05-.06.13-.082.215-.105l.113-.205a6.453 6.453 0 0 0 4.609.012l.106.192c.086.028.18.042.256.155.136.232.229.507.342.84.05.156.074.295.145.457.016.037.043.09.062.129.133.276.442.402.69.282.247-.118.341-.435.213-.71-.02-.039-.045-.096-.065-.134-.083-.156-.177-.261-.268-.398-.19-.296-.346-.541-.443-.793-.04-.13.007-.21.038-.294-.018-.022-.059-.144-.083-.202a6.499 6.499 0 0 0 2.88-3.622c.064.01.176.03.213.038.075-.05.144-.114.28-.104.266.039.54.138.87.256.154.06.277.128.448.173.036.01.088.019.13.028l.009.003.007.001c.297.064.584-.098.645-.365.06-.266-.128-.537-.423-.608zM16.4 9.701l-1.95 1.746v.005a.44.44 0 0 0 .173.757l.003.01 2.526.728a5.199 5.199 0 0 0-.108-1.674A5.208 5.208 0 0 0 16.4 9.7zm-4.013 5.325a.437.437 0 0 0-.404-.232.44.44 0 0 0-.372.233h-.002l-1.268 2.292a5.164 5.164 0 0 0 3.326.003l-1.27-2.296h-.01zm1.888-1.293a.44.44 0 0 0-.27.036.44.44 0 0 0-.214.572l-.003.004 1.01 2.438a5.15 5.15 0 0 0 2.081-2.615l-2.6-.44-.004.005z'},
  {name: /^(?:Caddy)\b/i, label: 'Caddy', color: '#26B8A8',
    path: 'M11.094.47c-.842 0-1.696.092-2.552.288a11.37 11.37 0 0 0-4.87 2.423 10.632 10.632 0 0 0-2.36 2.826A10.132 10.132 0 0 0 .305 8.582c-.398 1.62-.4 3.336-.043 5.048.085.405.183.809.31 1.212a11.85 11.85 0 0 0 1.662 3.729 3.273 3.273 0 0 0-.086.427 3.323 3.323 0 0 0 2.848 3.71 3.279 3.279 0 0 0 1.947-.346c1.045.51 2.17.864 3.339 1.04a11.66 11.66 0 0 0 4.285-.155 11.566 11.566 0 0 0 4.936-2.485 10.643 10.643 0 0 0 2.352-2.894 11.164 11.164 0 0 0 1.356-4.424 11.214 11.214 0 0 0-.498-4.335c.175-.077.338-.175.486-.293a.444.444 89.992 0 0 .001 0c.402-.322.693-.794.777-1.342a2.146 2.146 0 0 0-1.79-2.434 2.115 2.115 0 0 0-1.205.171c-.038-.043-.078-.086-.113-.13a11.693 11.693 0 0 0-3.476-2.93 13.348 13.348 0 0 0-1.76-.81 13.55 13.55 0 0 0-2.06-.613A12.121 12.121 0 0 0 11.093.47Zm.714.328c.345-.004.688.01 1.028.042a9.892 9.892 0 0 1 2.743.639c.984.39 1.89.958 2.707 1.632.803.662 1.502 1.45 2.091 2.328.026.039.048.08.07.12a2.12 2.12 0 0 0-.435 2.646c-.158.114-.97.692-1.634 1.183-.414.308-.733.557-.733.557l.581.68s.296-.276.665-.638c.572-.562 1.229-1.233 1.395-1.403a2.122 2.122 0 0 0 1.907.677 11.229 11.229 0 0 1-.013 4.046 11.41 11.41 0 0 1-1.475 3.897 12.343 12.343 0 0 1-2.079 2.587c-1.19 1.125-2.633 2.022-4.306 2.531a10.826 10.826 0 0 1-3.973.484 11.04 11.04 0 0 1-3.057-.652 3.304 3.304 0 0 0 1.417-2.294 3.275 3.275 0 0 0-.294-1.842c.18-.162.403-.363.656-.6 1.015-.955 2.353-2.303 2.353-2.303l-.47-.599s-1.63.972-2.801 1.728c-.307.198-.573.378-.777.517a3.273 3.273 0 0 0-1.516-.611c-1.507-.198-2.927.672-3.487 2.017a10.323 10.323 0 0 1-.695-1.078A10.92 10.92 0 0 1 .728 14.8a10.35 10.35 0 0 1-.2-1.212c-.164-1.653.103-3.258.629-4.754a12.95 12.95 0 0 1 1.087-2.288c.57-.968 1.248-1.872 2.069-2.656A11.013 11.013 0 0 1 11.808.797Zm-.147 3.257a3.838 3.838 0 0 0-3.82 3.82v2.36h-.94c-.751 0-1.377.625-1.377 1.377v3.8h1.46v-3.718h9.354v6.264H10.02v1.46h6.4c.751 0 1.377-.625 1.377-1.377v-6.43c0-.751-.626-1.377-1.377-1.377h-.94v-2.36a3.838 3.838 0 0 0-3.82-3.819zm0 1.46a2.371 2.371 0 0 1 2.36 2.36v2.36H9.3v-2.36a2.372 2.372 0 0 1 2.36-2.36zm10.141.392a1.253 1.253 0 0 1 1.296 1.434c-.049.319-.217.59-.453.78-.266.213-.61.318-.968.264a1.253 1.253 0 0 1-1.045-1.42 1.255 1.255 0 0 1 1.17-1.058zM5.384 17.425a2.02 2.02 0 0 1 1.917 1.298c.116.3.159.628.114.967a2.015 2.015 0 0 1-2.249 1.728 2.016 2.016 0 0 1-1.727-2.25 2.017 2.017 0 0 1 1.945-1.743z'},
  {name: /^(?:Claude(?: Code)?)\b/i, label: 'Claude', color: '#D97757',
    path: 'm4.7144 15.9555 4.7174-2.6471.079-.2307-.079-.1275h-.2307l-.7893-.0486-2.6956-.0729-2.3375-.0971-2.2646-.1214-.5707-.1215-.5343-.7042.0546-.3522.4797-.3218.686.0608 1.5179.1032 2.2767.1578 1.6514.0972 2.4468.255h.3886l.0546-.1579-.1336-.0971-.1032-.0972L6.973 9.8356l-2.55-1.6879-1.3356-.9714-.7225-.4918-.3643-.4614-.1578-1.0078.6557-.7225.8803.0607.2246.0607.8925.686 1.9064 1.4754 2.4893 1.8336.3643.3035.1457-.1032.0182-.0728-.164-.2733-1.3539-2.4467-1.445-2.4893-.6435-1.032-.17-.6194c-.0607-.255-.1032-.4674-.1032-.7285L6.287.1335 6.6997 0l.9957.1336.419.3642.6192 1.4147 1.0018 2.2282 1.5543 3.0296.4553.8985.2429.8318.091.255h.1579v-.1457l.1275-1.706.2368-2.0947.2307-2.6957.0789-.7589.3764-.9107.7468-.4918.5828.2793.4797.686-.0668.4433-.2853 1.8517-.5586 2.9021-.3643 1.9429h.2125l.2429-.2429.9835-1.3053 1.6514-2.0643.7286-.8196.85-.9046.5464-.4311h1.0321l.759 1.1293-.34 1.1657-1.0625 1.3478-.8804 1.1414-1.2628 1.7-.7893 1.36.0729.1093.1882-.0183 2.8535-.607 1.5421-.2794 1.8396-.3157.8318.3886.091.3946-.3278.8075-1.967.4857-2.3072.4614-3.4364.8136-.0425.0304.0486.0607 1.5482.1457.6618.0364h1.621l3.0175.2247.7892.522.4736.6376-.079.4857-1.2142.6193-1.6393-.3886-3.825-.9107-1.3113-.3279h-.1822v.1093l1.0929 1.0686 2.0035 1.8092 2.5075 2.3314.1275.5768-.3218.4554-.34-.0486-2.2039-1.6575-.85-.7468-1.9246-1.621h-.1275v.17l.4432.6496 2.3436 3.5214.1214 1.0807-.17.3521-.6071.2125-.6679-.1214-1.3721-1.9246L14.38 17.959l-1.1414-1.9428-.1397.079-.674 7.2552-.3156.3703-.7286.2793-.6071-.4614-.3218-.7468.3218-1.4753.3886-1.9246.3157-1.53.2853-1.9004.17-.6314-.0121-.0425-.1397.0182-1.4328 1.9672-2.1796 2.9446-1.7243 1.8456-.4128.164-.7164-.3704.0667-.6618.4008-.5889 2.386-3.0357 1.4389-1.882.929-1.0868-.0062-.1579h-.0546l-6.3385 4.1164-1.1293.1457-.4857-.4554.0608-.7467.2307-.2429 1.9064-1.3114Z'},
  {name: /^(?:(?:OpenAI|ChatGPT|Codex))\b/i, label: 'OpenAI', color: 'currentColor',
    path: 'M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z'},
  {name: /^(?:(?:NodeSource|Node\\.js))\b/i, label: 'Node.js', color: '#339933',
    path: 'M11.998,24c-0.321,0-0.641-0.084-0.922-0.247l-2.936-1.737c-0.438-0.245-0.224-0.332-0.08-0.383 c0.585-0.203,0.703-0.25,1.328-0.604c0.065-0.037,0.151-0.023,0.218,0.017l2.256,1.339c0.082,0.045,0.197,0.045,0.272,0l8.795-5.076 c0.082-0.047,0.134-0.141,0.134-0.238V6.921c0-0.099-0.053-0.192-0.137-0.242l-8.791-5.072c-0.081-0.047-0.189-0.047-0.271,0 L3.075,6.68C2.99,6.729,2.936,6.825,2.936,6.921v10.15c0,0.097,0.054,0.189,0.139,0.235l2.409,1.392 c1.307,0.654,2.108-0.116,2.108-0.89V7.787c0-0.142,0.114-0.253,0.256-0.253h1.115c0.139,0,0.255,0.112,0.255,0.253v10.021 c0,1.745-0.95,2.745-2.604,2.745c-0.508,0-0.909,0-2.026-0.551L2.28,18.675c-0.57-0.329-0.922-0.945-0.922-1.604V6.921 c0-0.659,0.353-1.275,0.922-1.603l8.795-5.082c0.557-0.315,1.296-0.315,1.848,0l8.794,5.082c0.57,0.329,0.924,0.944,0.924,1.603 v10.15c0,0.659-0.354,1.273-0.924,1.604l-8.794,5.078C12.643,23.916,12.324,24,11.998,24z M19.099,13.993 c0-1.9-1.284-2.406-3.987-2.763c-2.731-0.361-3.009-0.548-3.009-1.187c0-0.528,0.235-1.233,2.258-1.233 c1.807,0,2.473,0.389,2.747,1.607c0.024,0.115,0.129,0.199,0.247,0.199h1.141c0.071,0,0.138-0.031,0.186-0.081 c0.048-0.054,0.074-0.123,0.067-0.196c-0.177-2.098-1.571-3.076-4.388-3.076c-2.508,0-4.004,1.058-4.004,2.833 c0,1.925,1.488,2.457,3.895,2.695c2.88,0.282,3.103,0.703,3.103,1.269c0,0.983-0.789,1.402-2.642,1.402 c-2.327,0-2.839-0.584-3.011-1.742c-0.02-0.124-0.126-0.215-0.253-0.215h-1.137c-0.141,0-0.254,0.112-0.254,0.253 c0,1.482,0.806,3.248,4.655,3.248C17.501,17.007,19.099,15.91,19.099,13.993z'},
  {name: /^(?:Microsoft)\b/i, label: 'Microsoft', color: '#0078D4',
    path: 'M0 0v11.408h11.408V0zm12.594 0v11.408H24V0zM0 12.594V24h11.408V12.594zm12.594 0V24H24V12.594z'},
  {name: /^(?:(?:VS Code|Visual Studio Code))\b/i, label: 'Visual Studio Code', color: '#007ACC',
    path: 'M23.15 2.587L18.21.21a1.494 1.494 0 0 0-1.705.29l-9.46 8.63-4.12-3.128a.999.999 0 0 0-1.276.057L.327 7.261A1 1 0 0 0 .326 8.74L3.899 12 .326 15.26a1 1 0 0 0 .001 1.479L1.65 17.94a.999.999 0 0 0 1.276.057l4.12-3.128 9.46 8.63a1.492 1.492 0 0 0 1.704.29l4.942-2.377A1.5 1.5 0 0 0 24 20.06V3.939a1.5 1.5 0 0 0-.85-1.352zm-5.146 14.861L10.826 12l7.178-5.448v10.896z'},
]

// Square marks served by the projects’ official websites.
const repositoryImageLogos = [
  // https://lemonldap-ng.org/images/favicon.ico
  {name: /^LemonLDAP\b/i, label:'LemonLDAP::NG',
    src:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAYAAABXAvmHAAAC/0lEQVR42u2az2scZRjHP9/Zd6abtLTRLsH0ElFQ8Jo/YBHEi6ceeui/0JM3vcgaEHrp2bvngoj/gOaWiyAVcujFkxVZKJt1m2R3Zt6vh9nYJGbrzjRSGueFgeEd3pfnM88Pnu87A+14tUPnTRqEL2Dz07vogmz2/8ADA9bGUzrXrzSjHU+RId64z0jC/c3N7qTXu5amaWxqaJ7nSZqmz3Z3dw9PzoeTYSOwB2QHU74NYvNgyrSu620IIo3wx4+f3vgE9keHvd5t4MFsNhtJSmrHjF1KerMoiq+Ar/v9ftjZ2SlOAZzxyxpwU3BkSBrEfSaYhlkFH2PskiQ9qr069XNJBdCzvXL2WViQJYUgR+R1ATBW5bXibwOSJBpyqqtJGBVALqlcCgAjhDBS3RB6nls6J9/UpBrZXrg2ed2rUAvQArQALUAL0AK0AK9yhAXzERMNsYEgMNW6eKIJMhAlxSa90HxdlOSlAAQriFVVHqrdjQKZzMqzmTW3IGCvAkdN2ul5N3oVSP8d4Bb2rzwGDoCpXTvMDKQWw7XVUMzbyafgRzb7kmoD2C4k3pA8BFhfX/cLJeUPfcLj919OhL+3gT/crjTBYEBy6/etzsvG+5ONn8rtbSKXaejMvfv9fphMxg9Ab4FmDSqVwQH09J1rh5893NmbjD7nowD3bCZqUPksSsF1iW+u3uc736Gjh5Tn5sBwOEy63e7Hkt6dJ10DAGW2nzDlC4CQ8HaA20Vkv5EmhiILrM0KdgH44PmLDwuSZgyMJB3ZbpLEGbCfhk6VbCWzIuFPYISaVaG8JDgyXa6MVpWiA3QaHIP4eO2JVyg838/1AVyp9A5qNXEL0AK0AC1AC9ACtAAtwDKi3nMBfXzVbeb+uU4YYzf7gLvQjkUAqe1sfhrQtJ1OT3naZDJZQ1GfzPdMXgRggL29vXxra+tuWZZXzjvGWFKEC8jzjV/GlRzg+475OaQUs7K+1s4iBkLW5TcAtikvpSb+L5I7HmtMBhfwq8GXWLpkvxq89uMvHm8cNPSCwnwAAAAASUVORK5CYII='},
  // https://wazuh.com/wp-content/themes/wazuh-v3/assets/images/favicon.ico
  {name: /^Wazuh\b/i, label:'Wazuh',
    src:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAYAAABXAvmHAAAFcElEQVR42tWaT2gbRxTGf7NSLFmR8AaZ2EqhUi6Koanzp/WppEqhtwbithR6KrkEcgnt3Wffk3sPoRTaU2NDe44FhUBN0qSk1FEoSIHGVonIqpbtXWW128PMateKZEtyHEkPBq2kmd33zXzzvZk3KziAzS1aGWBGlcuArkqmQ5MiYKiyDKwBa6sLkWK/Pog+nfbKWWBSlVNAVBW9Q3MDMFV5DDxX5YECV+wVTLgP0BngIpBTn72Y3nIfz1aAvPosvvYRmFu0dGBe0WSew7UlRa+l1YWIcSAAc4tWHIgD14B3gNOK74dpa8Aj4E/gFmDsBWQ/CsWBaeDrAL8P22YUvT4OUMroeQTmFq0rAdoM0jw63eoKgOK7DtxQyjIzYABrSrGuAbXVhUgt+KfWQSkyqucH7TyBGDOtKE1HAKr3rwC3GT67A1xTPnYcgXmlNtEhBBBVvs3vBeCyksphBXC6VVREy/LgDqNhH3nLDq1leTAqdtFbigQB5EYIQM4DEFb0OfumRiARFcQjcEIX1G2wbJdC2e1nBB7OLVqZsNLZyf1axMZgfEzw2Tl/3n93t4HtQMOR35NxQfIo5LIadRvqDfjht8au+6QmIDul8V5aUP7P5d9NQaHc6KcvJoGZrgGMj0nnrl4INX/7cbUBdgDAUchOCa5eCFGzYNN02wAQnH9b8Mm7GoWy7P2f7tM3AE3J0qn9aldq8mHrVZeapYiY1Ugn/dVIJinIZeUIxSPS2dSEIBFtX6dUcckXnH7ZmAZyWqcQ3clKFRdj2232pudcJCwplEnuXl5lkoKJcZ9i8aisW7ehsiXv16fFgemeARQrLsaOT4d4RF6PhSWF0i0A0kmBHhNNiiWigrEwWLYc1eJrAKD3EnnzBbfZa7ms1uzxIJ0KZZfKlqx/aVYjOyVeub7/1GG96h5E0HQgo/Xaar3qYmxLCkTCoMcEJ/TdXL//VIKsWZI2+rjs+UxSXjepuHNwWe55U//MkHPAsiERBT3mT1aPTvdKDmNhjdSE/E+Pyf/SSR9kMTCX3igA7+H5gsOlWUmbXNZXlk0T8gWHegPqtuDLuRDZKcGlWY3UhAhQ0aFuMxgANYsmf48n4PRbGpGwVJVKzQ3ILrvqeG03TUlBO6CgrmODYyPC0cMHsGm6rFc95wTHE/7vnqpUtmguEY4nfCndNCV4q7X3HRvHNgn1AaAYSAl2HQvaKUgwMFVqLpWadDYRFSSiPv3u/i3r1I0S1osST77/Atc2cWyTk59/Syx1hlhqdj83DMDQAum+rs12JAWCStIpMJVaJqux7cuwvVOlbpRwbVNSCNhef8jL2kY3bph9A2g4MhAVKy5V5VynwFRskcvqDs06DdPAelHCaQWwWe4JwLJKW/Rs90ouz6q+qrSLqj//4TTnQqEsAXr0ixxLkzj5IaGojqa4P3n+K2KpM908/jGwHFZ5l/f7AfDomUt1p8GjfwSFstt2XVPZgl+fOHJObMFf6770hKI6kWMw/cF1nJdyDsRSZziSmOrm8c+BNaE2NN+o9OFArGEaOLaF89IkcizdbbObwA1N5eMfqDzkQCwU1TkSn+rF+RXgQXBTX0Tm50fF8spnggBWRgjAigdAtKQWb+OfeQ2jeWdqn3ZaSiwDtkpZDFt2zkQefPyyV2pxCXkyYg5h75vKt6VXUostNJpW28zfhwzAOWBjdSGysd9qtAZsKDoN0wHHhvKNPUcgMBJXGMUjphYQGTWhb/PmDvk8vpvILPQrtOllQ2Movb3JYI5Z29Km6xEIjITOKB50dwBzkf5fNdgrsuaBldWFSE8rgn72xMVAKH9I7y971FQp0eZlj16dEQfptj5ft9lQJc9reN3mf+SHdH44dtIEAAAAAElFTkSuQmCC'},
  // https://docs.crowdsec.net/img/crowdsec_no_txt.png
  {name: /^CrowdSec\b/i, label:'CrowdSec',
    src:'data:image/png;base64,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'},
]

export function RepositoryLogo({name}:{name:string}){
  const repositoryName=name.trim()
  const image=repositoryImageLogos.find(item=>item.name.test(repositoryName))
  if(image) return <img className="apt-repository-logo-icon" src={image.src} alt="" title={image.label}/>
  const logo=repositoryLogos.find(item=>item.name.test(repositoryName))
  const label=logo?.label??'Dépôt APT'
  return <svg className="apt-repository-logo-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24">
    <title>{label}</title>
    {logo?<path fill={logo.color} d={logo.path}/>:<path d="M4 5h16v5H4zm1 5v9h14v-9m-9 4h4"
      fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>}
  </svg>
}

function Repositories({data,open}:{data?:Catalog;open:(selection:Selection)=>void}){
  const navigation=useTableSearch()
  const filtered=filterTableRows(data?.repositories??[],navigation.query,row=>[row.name,row.uri,row.suite,row.active?'Actif':'Désactivé'])
  const {rows,current,pages}=tablePage(filtered,navigation.page)
  return <>
    <div className="table-wrap"><table className="monitor-table apt-repositories-table" aria-label="Dépôts APT">
      <thead><tr><th scope="col" className="apt-repository-logo">Logo</th><th scope="col">Nom du dépôt</th><th scope="col" className="apt-repository-url">URL du dépôt</th>
        <th scope="col" className="apt-repository-suite">Suite</th><th scope="col">Clé GPG</th><th scope="col">État</th>
        <th scope="col">Horodatage</th><th scope="col">Actions</th></tr></thead>
      <tbody>{rows.map(row=>{
        const details=(action?:Action)=>open({kind:'source',name:row.id,action})
        return <tr key={row.id}>
          <td className="apt-repository-logo" data-label="Logo"><RepositoryLogo name={row.name}/></td>
          <td className="apt-repository-name" data-label="Nom du dépôt"><button className="text-button" type="button" onClick={()=>details()}>{row.name}</button></td>
          <td className="apt-repository-url" data-label="URL du dépôt"><span title={row.uri}>{row.uri}</span></td>
          <td className="apt-repository-suite" data-label="Suite">
            <span>{row.suite.slice(row.suite.lastIndexOf('/')+1)||'-'}</span>
          </td>
          <td className="apt-repository-key" data-label="Clé GPG"><RepositoryKey row={row} open={()=>details()}/></td>
          <td data-label="État"><div className="package-status-icons">
            <button type="button" className={'lifecycle-icon '+(row.active?'ready':'')}
              aria-label={row.active?'Installé':'Absent'} title={row.active?'Installé':'Absent'} onClick={()=>details()}>
              <ActionIcon path={row.active?'m4 12 5 5L20 6':'M5 12h14'}/>
            </button>
          </div></td>
          <SessionTimestampCell value={row.checked_at??''}/>
          <td data-label="Actions"><div className="session-actions">{data?.admin&&<>
            <Icon action="refresh" disabled={data.busy||!row.active} click={()=>details('refresh')}/>
            <Icon action="edit" disabled={data.busy||!row.configurable} click={()=>details('edit')}/>
            <Icon action={row.active?'deactivate':'activate'} disabled={data.busy||!row.configurable}
              click={()=>details(row.active?'deactivate':'activate')}/>
          </>}</div></td>
        </tr>
      })}<TableFiller count={rows.length} columns={8} empty={data?'Aucun résultat.':'Chargement des dépôts…'}/></tbody>
    </table></div>
    <TableNavigation {...navigation} {...{current,pages}} total={filtered.length}
      label="Navigation des dépôts APT" searchLabel="Rechercher un dépôt"/>
  </>
}

export function DevOpsAptPackages(){
  const [tab,setTab]=useState<(typeof aptTabs)[number]['id']>('packages')
  function navigateTabs(event:KeyboardEvent<HTMLButtonElement>,index:number){
    let target=index
    if(event.key==='Home')target=0
    else if(event.key==='End')target=aptTabs.length-1
    else if(event.key==='ArrowLeft'||event.key==='ArrowRight'){
      const direction=event.key==='ArrowLeft'?-1:1
      target=(index+direction+aptTabs.length)%aptTabs.length
    }else return
    event.preventDefault()
    setTab(aptTabs[target].id)
    event.currentTarget.parentElement?.querySelectorAll<HTMLButtonElement>('[role=tab]')[target]?.focus()
  }
  const [selected,setSelected]=useState<Selection>()
  const [adding,setAdding]=useState(false)
  const query=useQuery({
    queryKey:[endpoint],queryFn:async()=>{
      const data=await api<Catalog>(endpoint)
      if(!data||typeof data.admin!=='boolean'||!Array.isArray(data.packages)||!Array.isArray(data.repositories)){
        throw new Error('Catalogue APT invalide')
      }
      return data
    },networkMode:'always',refetchInterval:5000,
  })
  const data=query.data
  const pkg=selected&&selected.kind!=='source'?data?.packages.find(row=>(row.id??row.package)===selected.name):undefined
  const repo=selected?.kind==='source'?data?.repositories.find(row=>row.id===selected.name):undefined
  return <>
    <PackageCatalogActions engine="apt" beforeRefresh={data?.admin&&(tab==='packages'?
      <button type="button" className="secondary-button" disabled={data.busy} onClick={()=>setAdding(true)}>
        Ajouter un paquet APT
      </button>:
      <button type="button" className="secondary-button" disabled={data.busy}
        onClick={()=>setSelected({kind:'source',name:'new',action:'add'})}>Ajouter un dépôt</button>)}/>
    <nav className="table-tabs apt-catalog-tabs" role="tablist" aria-label="Gestion APT">
      {aptTabs.map(({id,label},index)=><button type="button" role="tab" id={`apt-tab-${id}`} key={id}
        aria-selected={tab===id} aria-controls="apt-panel" tabIndex={tab===id?0:-1}
        onClick={()=>setTab(id)} onKeyDown={event=>navigateTabs(event,index)}>{label}</button>)}
    </nav>
    <div role="tabpanel" id="apt-panel" aria-labelledby={`apt-tab-${tab}`} tabIndex={0}>
      {query.isError&&<p role="alert">Impossible de lire le catalogue APT.</p>}
      {data?.error&&<p role="status">{message(data.error)}</p>}
      {tab==='packages'?<Packages data={data} open={setSelected}/>:<Repositories data={data} open={setSelected}/>}
    </div>
    {data?.admin&&adding&&<AddPackageOverview busy={data.busy} close={()=>setAdding(false)}/>}
    {selected?.kind!=='source'&&selected?.action==='edit'?
      data?.admin&&pkg&&<EditPackage key={pkg.id??pkg.package} row={pkg} busy={data.busy} close={()=>setSelected(undefined)}/>:
      selected&&<Dialog title={pkg?.name??repo?.name??'Ajouter un dépôt'} close={()=>setSelected(undefined)}>
      {pkg&&<>
        <dl><dt>Paquet</dt><dd>{pkg.package}</dd><dt>Dépôt</dt><dd>{pkg.repository_name??'—'}</dd>
          <dt>Paquets liés</dt><dd>{pkg.links.join(', ')||'—'}</dd></dl>
        <Receipts items={pkg.operations}/>
      </>}
      {repo&&<RepositoryDetails repository={repo} showIndex={!selected.action}/>}
      {selected.action&&data?.admin&&<Confirmation selection={selected} repository={repo??data.repositories.find(row=>row.id===pkg?.repository)} busy={data.busy}/>}
    </Dialog>}
  </>
}
