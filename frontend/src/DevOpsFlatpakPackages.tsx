import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {useEffect,useRef,useState,type FormEvent} from 'react'
import {ActionIcon} from './Actions'
import {PackageCatalogActions,PackageUpdateIndicator} from './SystemUpdate'
import {api,ApiError} from './api'
import {SessionTimestampCell} from './SessionLifecycle'
import {filterTableRows,sortPackageRows,TableFiller,TableNavigation,tablePage,useTableSearch} from './TableNavigation'

const endpoint='devops/flatpak-packages'
const labels={install:'Installer',update:'Mettre à jour',uninstall:'Désinstaller'} as const
type Action=keyof typeof labels
type Revision={version:string|null;commit:string;ref:string;origin:string}
type Receipt={id:string;state:string;error?:string|null;updated_at:string;intent:{action:Action}}
type Package={
  application:string;name:string;local:Revision|null;remote:Revision|null;metadata_revision:number
  checked_at:string|null;error:string|null;actions:Action[];refresh_pending:boolean;operations:Receipt[]
}
type Catalog={admin:boolean;packages:Package[]}
type Selection={application:string;action?:Action|'edit'}

const states:Record<string,string>={
  pending:'En attente',running:'En cours',completed:'Terminé',failed:'Échec',unknown:'Effet à vérifier',
}
const diagnostics:Record<string,string>={
  'flatpak-application-invalid':'Saisissez un identifiant Flathub exact, par exemple org.gimp.GIMP.',
  'flatpak-name-invalid':'Saisissez un nom d’application valide.',
  'flatpak-already-registered':'Cette application figure déjà dans le catalogue Flatpak.',
  'flatpak-application-not-found':'Cette application est introuvable sur la branche stable de Flathub.',
  'flatpak-client-unavailable':'Le client Flatpak système est indisponible.',
  'flatpak-remote-unavailable':'Le remote système Flathub est indisponible.',
  'flatpak-source-unavailable':'Le relevé Flatpak a échoué. Les dernières données vérifiées sont conservées.',
  'flatpak-state-changed':'L’état a changé. Vérifiez le relevé avant de confirmer à nouveau.',
  'flatpak-action-unavailable':'L’action est indisponible pour cet état.',
  'flatpak-metadata-changed':'La fiche a changé. Rouvrez-la pour repartir des dernières métadonnées.',
  'flatpak-operation-pending':'Une opération est déjà en cours ou son effet reste à vérifier.',
  'flatpak-operation-unconfirmed':'Le résultat de l’opération reste à vérifier.',
  'flatpak-operation-failed':'La commande Flatpak a échoué.',
  'flatpak-request-conflict':'Cet identifiant correspond déjà à une autre demande.',
}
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

function record(value:unknown):value is Record<string,unknown>{
  return typeof value==='object'&&value!==null
}
function nullableString(value:unknown):value is string|null{
  return value===null||typeof value==='string'
}
function isAction(value:unknown):value is Action{
  return typeof value==='string'&&Object.hasOwn(labels,value)
}
function revision(value:unknown):value is Revision|null{
  return value===null||(record(value)&&nullableString(value.version)
    &&typeof value.commit==='string'&&typeof value.ref==='string'&&typeof value.origin==='string')
}
function receipt(value:unknown):value is Receipt{
  return record(value)&&typeof value.id==='string'&&typeof value.state==='string'
    &&typeof value.updated_at==='string'&&(value.error===undefined||nullableString(value.error))
    &&record(value.intent)&&isAction(value.intent.action)
}
function packageRow(value:unknown):value is Package{
  return record(value)&&typeof value.application==='string'&&typeof value.name==='string'
    &&typeof value.metadata_revision==='number'&&revision(value.local)&&revision(value.remote)&&nullableString(value.checked_at)
    &&nullableString(value.error)&&typeof value.refresh_pending==='boolean'
    &&Array.isArray(value.actions)&&value.actions.every(isAction)
    &&Array.isArray(value.operations)&&value.operations.every(receipt)
}
async function loadCatalog():Promise<Catalog>{
  const data=await api<unknown>(endpoint)
  if(!record(data)||typeof data.admin!=='boolean'||!Array.isArray(data.packages)||!data.packages.every(packageRow)){
    throw new Error('Catalogue Flatpak invalide')
  }
  return {admin:data.admin,packages:data.packages}
}

function diagnostic(code:string){
  return diagnostics[code]??'Le moteur Flatpak a refusé la demande.'
}
function failure(error:unknown){
  return error instanceof ApiError?diagnostic(error.code):'Impossible de joindre le moteur Flatpak.'
}
function packagePath(application:string){
  return endpoint+'/'+encodeURIComponent(application)
}
function IconButton({icon,label,tone='',disabled,click}:{
  icon:keyof typeof icons;label:string;tone?:string;disabled?:boolean;click:()=>void
}){
  return <button type="button" className={'lifecycle-icon '+tone} title={label} aria-label={label}
    disabled={disabled} onClick={click}><ActionIcon path={icons[icon]}/></button>
}

function RefreshButton({row}:{row:Package}){
  const client=useQueryClient()
  const refresh=useMutation({
    mutationFn:()=>api(packagePath(row.application)+'/refresh',{}),
    onSuccess:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const pending=refresh.isPending||row.refresh_pending
  return <>
    <IconButton icon="refresh" label="Actualiser" disabled={pending} click={()=>refresh.mutate()}/>
    {pending&&<small role="status">Actualisation en cours…</small>}
    {refresh.isError&&<small role="alert">{failure(refresh.error)}</small>}
  </>
}

function EditPackage({row,close}:{row:Package;close:()=>void}){
  const client=useQueryClient()
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{dialog.current?.showModal()},[])
  const [expectedRevision]=useState(row.metadata_revision)
  const [name,setName]=useState(row.name)
  const busy=row.operations.some(({state})=>state==='pending'||state==='running'||state==='unknown')
  const save=useMutation({
    mutationFn:()=>api(packagePath(row.application)+'/metadata',{name,expected_revision:expectedRevision}),
    onSuccess:async()=>{await client.invalidateQueries({queryKey:[endpoint]});close()},
  })
  const label='Éditer '+row.name
  return <dialog ref={dialog} className="lifecycle-dialog" aria-label={label}
    onCancel={event=>{event.preventDefault();if(!save.isPending)close()}}>
    <h2>{label}</h2>
    <dl><dt>Identifiant Flathub</dt><dd>{row.application}</dd>
      <dt>Branche</dt><dd>stable</dd></dl>
    <form onSubmit={event=>{event.preventDefault();if(!save.isPending&&!busy)save.mutate()}}>
      <label>Nom de l’application <input required value={name} maxLength={120} disabled={save.isPending}
        onChange={event=>setName(event.target.value)}/></label>
      <button type="submit" disabled={save.isPending||busy}>Enregistrer</button>
    </form>
    {busy&&<p role="status">{diagnostic('flatpak-operation-pending')}</p>}
    {save.isError&&<p role="alert">{failure(save.error)}</p>}
    <p><button type="button" className="secondary-button" disabled={save.isPending} onClick={close}>Annuler</button></p>
  </dialog>
}

function Overview({row,action,close}:{row:Package;action?:Action;close:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null)
  const client=useQueryClient()
  const [expected]=useState(()=>({
    expected_local:row.local?.commit??null,
    expected_remote:action==='uninstall'?null:row.remote?.commit??null,
    request_id:crypto.randomUUID(),
    version:action==='uninstall'?row.local?.version:row.remote?.version,
  }))
  useEffect(()=>{dialog.current?.showModal()},[])
  const operation=useMutation({
    mutationFn:()=>api<Receipt>(packagePath(row.application)+'/operations',{
      action,confirmed:true,request_id:expected.request_id,
      expected_local:expected.expected_local,expected_remote:expected.expected_remote,
    }),
    onSuccess:()=>client.invalidateQueries({queryKey:[endpoint]}),
  })
  const changed=expected.expected_local!==(row.local?.commit??null)
    ||(action!=='uninstall'&&expected.expected_remote!==(row.remote?.commit??null))
  const canConfirm=action&&row.actions.includes(action)&&!changed&&!operation.isPending&&!operation.isSuccess
  function confirm(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(canConfirm) operation.mutate()
  }
  return <dialog ref={dialog} className="lifecycle-dialog" aria-label={row.name}
    onCancel={event=>{event.preventDefault();close()}}>
    <h2>{row.name}</h2>
    <dl className="project-configuration-values">
      <div><dt>Paquet</dt><dd>{row.application}</dd></div>
      <div><dt>Version locale</dt><dd>{row.local?.version??'—'}</dd></div>
      <div><dt>Version Flathub</dt><dd>{row.remote?.version??'—'}</dd></div>
      <div><dt>Référence</dt><dd>{row.local?.ref??row.remote?.ref??'stable'}</dd></div>
      {row.local&&<div><dt>Remote installé</dt><dd>{row.local.origin}</dd></div>}
    </dl>
    {row.error&&<p role="status">{diagnostic(row.error)}</p>}
    {action&&<form onSubmit={confirm}>
      <h3>{labels[action]}</h3>
      <p>{action==='uninstall'
        ?'CAB désinstalle l’application système et conserve les données utilisateur.'
        :'CAB applique la version Flathub '+(expected.version??'relevée')+' à l’installation système.'}</p>
      {changed&&!operation.isSuccess&&<p role="status">{diagnostic('flatpak-state-changed')}</p>}
      <button type="submit" disabled={!canConfirm}>Confirmer · {labels[action]}</button>
    </form>}
    {operation.isError&&<p role="alert">{failure(operation.error)}</p>}
    {operation.isSuccess&&<p role="status">Demande enregistrée.</p>}
    {!!row.operations.length&&<section aria-label="Historique des opérations">
      <h3>Opérations</h3>
      {row.operations.map(item=><details key={item.id}>
        <summary>{labels[item.intent.action]} · {states[item.state]??item.state}</summary>
        <p>Reçu {item.id}</p>
        <time dateTime={item.updated_at}>{new Date(item.updated_at).toLocaleString('fr-FR')}</time>
        {item.error&&<p>{diagnostic(item.error)}</p>}
      </details>)}
    </section>}
    <p><button type="button" className="secondary-button" onClick={close}>Fermer</button></p>
  </dialog>
}

function AddPackage(){
  const client=useQueryClient()
  const form=useRef<HTMLFormElement>(null)
  const add=useMutation({
    mutationFn:(packageInput:{name:string;application:string})=>api(endpoint,packageInput),
    onSuccess:()=>{
      form.current?.reset()
      return client.invalidateQueries({queryKey:[endpoint]})
    },
  })
  function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(add.isPending)return
    const fields=new FormData(event.currentTarget)
    add.mutate({name:String(fields.get('name')).trim(),application:String(fields.get('application')).trim()})
  }
  return <form ref={form} onSubmit={submit} aria-label="Ajouter un paquet Flatpak">
    <h2>Ajouter un paquet Flatpak</h2>
    <fieldset disabled={add.isPending} style={{border:0,padding:0,margin:0}}>
      <label>Nom <input name="name" required maxLength={120}/></label>
      <label>Nom de l’application sur Flathub <input name="application" required maxLength={255}
        placeholder="org.gimp.GIMP"/></label>
      <button type="submit">{add.isPending?'Vérification…':'Ajouter'}</button>
    </fieldset>
    {add.isError&&<p role="alert">{failure(add.error)}</p>}
    {add.isSuccess&&<p role="status">Application ajoutée au catalogue Flatpak.</p>}
  </form>
}

export function DevOpsFlatpakPackages(){
  const query=useQuery({queryKey:[endpoint],queryFn:loadCatalog,networkMode:'always',refetchInterval:5000})
  const navigation=useTableSearch()
  const [selected,setSelected]=useState<Selection>()
  const packages=query.data?.packages??[]
  const filtered=filterTableRows(packages,navigation.query,row=>[
    row.name,row.application,row.local?.version,row.remote?.version,row.error,
  ])
  const {rows,current,pages}=tablePage(sortPackageRows(filtered,row=>[row.name,row.application]),navigation.page)
  const selectedRow=packages.find(row=>row.application===selected?.application)
  return <>
    <PackageCatalogActions engine="flatpak"/>
    {query.isError&&<p role="alert">Impossible de lire le catalogue Flatpak.</p>}
    <div className="table-wrap">
      <table className="monitor-table" aria-label="Paquets Flatpak">
        <thead><tr>
          <th scope="col" aria-sort="ascending">Application<br/>Paquet</th>
          <th scope="col">Version Locale</th><th scope="col">Version Flathub</th>
          <th scope="col">État</th><th scope="col">Horodatage</th><th scope="col">Actions</th>
        </tr></thead>
        <tbody>
          {rows.map(row=>{
            const open=(action?:Action|'edit')=>setSelected({application:row.application,action})
            const state=row.operations[0]?.state
            const outdated=Boolean(row.local&&row.remote&&row.local.origin==='flathub'&&row.local.commit!==row.remote.commit)
            return <tr key={row.application} className={outdated?'package-update-row':undefined}>
              <td data-label="Application / Paquet">
                <button className="text-button" type="button" onClick={()=>open()}>{row.name}</button>
                <small><a href={'https://flathub.org/apps/'+encodeURIComponent(row.application)}>{row.application}</a></small>
              </td>
              <td data-label="Version Locale">{row.local?.version??'—'}</td>
              <td data-label="Version Flathub">{row.remote?.version??'—'}</td>
              <td data-label="État"><div className="package-status-icons">
                {state==='pending'||state==='running'||state==='unknown'?
                  <IconButton icon="pending" label={states[state]} click={()=>open()}/>:
                  row.error?<IconButton icon="warning" tone="historical" label={diagnostic(row.error)} click={()=>open()}/>:
                  row.local?<IconButton icon="check" tone="ready" label="Installé" click={()=>open()}/>:
                  <IconButton icon={row.checked_at?'absent':'pending'}
                    label={row.checked_at?'Absent':'En attente de relevé'} click={()=>open()}/>}
                {outdated&&<PackageUpdateIndicator open={()=>open()}/>}
              </div></td>
              <SessionTimestampCell value={row.checked_at??''}/>
              <td data-label="Actions"><div className="session-actions">{query.data?.admin&&<>
                <IconButton icon="edit" label="Éditer" click={()=>open('edit')}/>
                <RefreshButton row={row}/>
                {row.actions.map(action=><IconButton key={action} icon={action} label={labels[action]} click={()=>open(action)}/>)}
              </>}</div></td>
            </tr>
          })}
          <TableFiller count={rows.length} columns={6} empty={query.isPending?'Chargement du catalogue…':
            navigation.query?'Aucun résultat.':'Aucun paquet Flatpak enregistré.'}/>
        </tbody>
      </table>
    </div>
    <TableNavigation {...navigation} {...{current,pages}} total={filtered.length}
      label="Navigation des paquets Flatpak" searchLabel="Rechercher un paquet Flatpak"/>
    {query.data?.admin&&<AddPackage/>}
    {selectedRow&&(selected?.action==='edit'?
      query.data?.admin&&<EditPackage key={selectedRow.application} row={selectedRow} close={()=>setSelected(undefined)}/>:
      <Overview key={selectedRow.application} row={selectedRow} action={selected?.action}
        close={()=>setSelected(undefined)}/>)}
  </>
}
