import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {useEffect,useRef,useState,type KeyboardEvent,type ReactNode} from 'react'
import {ActionIcon} from './Actions'
import {PackageCatalogActions,PackageUpdateIndicator} from './SystemUpdate'
import {api,ApiError} from './api'
import {SessionTimestampCell} from './SessionLifecycle'
import {filterTableRows,TableFiller,TableNavigation,tablePage,useTableSearch} from './TableNavigation'

const endpoint='devops/apt-packages'
const aptTabs=[{id:'packages',label:'Paquets'},{id:'sources',label:'Dépôts'}] as const
const labels={
  install:'Installer',update:'Mettre à jour',uninstall:'Désinstaller','refresh-package':'Actualiser',
  add:'Ajouter un dépôt',edit:'Éditer',activate:'Activer le dépôt',deactivate:'Désactiver le dépôt',refresh:'Actualiser',
} as const
type Action=keyof typeof labels
type Receipt={id:string;action:Action;state:string;at:string;error:string|null}
type Package={
  package:string;name:string;repository:string;repository_name:string|null;links:string[]
  link_repositories:Record<string,string>;metadata_revision:number
  local:string|null;candidate:string|null;outdated:boolean;checked_at:string|null;actions:Action[];operations:Receipt[]
}
type Repository={
  id:string;name:string;uri:string;suite:string;components:string;architectures:string;key_url:string
  active:boolean;configurable:boolean;checked_at:string|null;keys:{fingerprint:string;expires:string|null}[]
  operations:Receipt[];error:string|null
}
type Catalog={admin:boolean;busy:boolean;packages:Package[];repositories:Repository[];error:string|null}
type Selection={kind:'package'|'source';name:string;action?:Action}
type PackageDraft={name:string;package:string;linked:string;repositories:Record<string,string>}
type Options=Record<string,{id:string;name:string;version:string}[]>
type SourceInput={name:string;uri:string;suite:string;components:string;architectures:string;key_url:string;fingerprint:string}
type Plan={digest:string;plan:{targets?:string[];kept?:Record<string,string>;changes?:{action:string;package:string;version:string|null}[]}}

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
  'refresh-package':'M20 6v5h-5M4 18v-5h5m-4-1a7 7 0 0 1 12-5l3 4m-16 2 3 4a7 7 0 0 0 12-5',
}

function message(error:unknown){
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
function Dialog({title,close,children,closeLabel='Fermer',saving=false}:{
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
function Receipts({items}:{items:Receipt[]}){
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

function Confirmation({selection,repository,busy}:{selection:Selection;repository?:Repository;busy:boolean}){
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
    {result&&<div>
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

function AddPackage(){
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
  return <form aria-label="Ajouter un paquet APT" onSubmit={event=>{
    event.preventDefault()
    if(discovery.data) register.mutate()
    else discovery.mutate()
  }}>
    <h2>Ajouter un paquet APT</h2>
    <label>Nom de l’application <input required value={draft.name} onChange={event=>update('name',event.target.value)}/></label>
    <label>Nom exact du paquet APT <input required value={draft.package} onChange={event=>update('package',event.target.value)}/></label>
    <label>Paquet APT lié (séparé par des virgules) <input value={draft.linked} onChange={event=>update('linked',event.target.value)}/></label>
    {Object.entries(discovery.data?.options??{}).filter(([,choices])=>choices.length>1).map(([name,choices])=><label key={name}>
      Dépôt pour {name} <select required value={draft.repositories[name]??''}
        onChange={event=>setDraft({...draft,repositories:{...draft.repositories,[name]:event.target.value}})}>
        <option value="">Choisir un dépôt</option>
        {choices.map(choice=><option key={choice.id} value={choice.id}>{choice.name} · {choice.version}</option>)}
      </select>
    </label>)}
    <button disabled={discovery.isPending||register.isPending} type="submit">{discovery.data?'Ajouter':'Vérifier'}</button>
    {(discovery.isError||register.isError)&&<p role="alert">{message(discovery.error??register.error)}</p>}
    {register.isSuccess&&<p role="status">Paquet ajouté au catalogue.</p>}
  </form>
}

function EditPackage({row,busy,close}:{row:Package;busy:boolean;close:()=>void}){
  const client=useQueryClient()
  const [expectedRevision]=useState(row.metadata_revision)
  const [initialLinks]=useState(row.links.join(', '))
  const [draft,setDraft]=useState<PackageDraft>(()=>({
    name:row.name,package:row.package,linked:initialLinks,
    repositories:{...row.link_repositories,[row.package]:row.repository},
  }))
  const discovery=useMutation({
    mutationFn:()=>api<{options:Options}>(endpoint+'/discover',{...draft,repositories:{}}),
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
    mutationFn:()=>api(endpoint+'/'+encodeURIComponent(row.package)+'/metadata',{
      name:draft.name,linked:draft.linked,repositories:draft.repositories,expected_revision:expectedRevision,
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
      if(!pending&&!busy&&!mustVerify&&!choicesMissing)save.mutate()
    }}>
      <label>Nom de l’application <input required maxLength={120} value={draft.name} disabled={pending}
        onChange={event=>setDraft({...draft,name:event.target.value})}/></label>
      <label>Paquets liés (séparés par des virgules) <input value={draft.linked} disabled={pending}
        onChange={event=>{setDraft({...draft,linked:event.target.value});discovery.reset()}}/></label>
      <button type="button" className="secondary-button" disabled={pending||busy||!draft.name.trim()}
        onClick={()=>discovery.mutate()}>Vérifier les dépôts</button>
      {Object.entries(discovery.data?.options??{}).map(([name,choices])=><label key={name}>
        Dépôt pour {name} <select required disabled={pending} value={draft.repositories[name]??''}
          onChange={event=>setDraft({...draft,repositories:{...draft.repositories,[name]:event.target.value}})}>
          <option value="">Choisir un dépôt</option>
          {choices.map(choice=><option key={choice.id} value={choice.id}>{choice.name} · {choice.version}</option>)}
        </select>
      </label>)}
      <button type="submit" disabled={pending||busy||mustVerify||choicesMissing}>Enregistrer</button>
    </form>
    {busy&&<p role="status">{message('apt-operation-pending')}</p>}
    {(save.isError||discovery.isError)&&<p role="alert">{message(save.error??discovery.error)}</p>}
  </Dialog>
}

function Packages({data,open}:{data?:Catalog;open:(selection:Selection)=>void}){
  const navigation=useTableSearch()
  const filtered=filterTableRows(data?.packages??[],navigation.query,row=>[row.name,row.package,row.repository_name,row.local,row.candidate])
  const {rows,current,pages}=tablePage(filtered,navigation.page)
  return <>
    <div className="table-wrap"><table className="monitor-table" aria-label="Paquets APT gérés">
      <thead><tr><th scope="col">Application<br/>Paquet</th><th scope="col">Dépôt</th><th scope="col">Version locale</th>
        <th scope="col">Version APT</th><th scope="col">État</th><th scope="col">Horodatage</th><th scope="col">Actions</th></tr></thead>
      <tbody>{rows.map(row=>{
        const details=(action?:Action)=>open({kind:'package',name:row.package,action})
        return <tr key={row.package} className={row.outdated?'package-update-row':undefined}>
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

function Repositories({data,open}:{data?:Catalog;open:(selection:Selection)=>void}){
  const navigation=useTableSearch()
  const filtered=filterTableRows(data?.repositories??[],navigation.query,row=>[row.name,row.uri,row.suite,row.active?'Actif':'Désactivé'])
  const {rows,current,pages}=tablePage(filtered,navigation.page)
  return <>
    <div className="table-wrap"><table className="monitor-table apt-repositories-table" aria-label="Dépôts APT">
      <thead><tr><th scope="col">Nom du dépôt</th><th scope="col" className="apt-repository-url">URL du dépôt</th>
        <th scope="col" className="apt-repository-suite">Suite</th><th scope="col">Clé GPG</th><th scope="col">État</th>
        <th scope="col">Horodatage</th><th scope="col">Actions</th></tr></thead>
      <tbody>{rows.map(row=>{
        const details=(action?:Action)=>open({kind:'source',name:row.id,action})
        return <tr key={row.id}>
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
      })}<TableFiller count={rows.length} columns={7} empty={data?'Aucun résultat.':'Chargement des dépôts…'}/></tbody>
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
  const pkg=selected?.kind==='package'?data?.packages.find(row=>row.package===selected.name):undefined
  const repo=selected?.kind==='source'?data?.repositories.find(row=>row.id===selected.name):undefined
  return <>
    <PackageCatalogActions engine="apt"/>
    <nav className="table-tabs apt-catalog-tabs" role="tablist" aria-label="Gestion APT">
      {aptTabs.map(({id,label},index)=><button type="button" role="tab" id={`apt-tab-${id}`} key={id}
        aria-selected={tab===id} aria-controls="apt-panel" tabIndex={tab===id?0:-1}
        onClick={()=>setTab(id)} onKeyDown={event=>navigateTabs(event,index)}>{label}</button>)}
    </nav>
    <div role="tabpanel" id="apt-panel" aria-labelledby={`apt-tab-${tab}`} tabIndex={0}>
      {query.isError&&<p role="alert">Impossible de lire le catalogue APT.</p>}
      {data?.error&&<p role="status">{message(data.error)}</p>}
      {tab==='packages'?<Packages data={data} open={setSelected}/>:<>
        {data?.admin&&<Icon action="add" disabled={data.busy}
          click={()=>setSelected({kind:'source',name:'new',action:'add'})}/>}
        <Repositories data={data} open={setSelected}/>
      </>}
    </div>
    {data?.admin&&<AddPackage/>}
    {selected?.kind==='package'&&selected.action==='edit'?
      data?.admin&&pkg&&<EditPackage key={pkg.package} row={pkg} busy={data.busy} close={()=>setSelected(undefined)}/>:
      selected&&<Dialog title={pkg?.name??repo?.name??'Ajouter un dépôt'} close={()=>setSelected(undefined)}>
      {pkg&&<>
        <dl><dt>Paquet</dt><dd>{pkg.package}</dd><dt>Dépôt</dt><dd>{pkg.repository_name??'—'}</dd>
          <dt>Paquets liés</dt><dd>{pkg.links.join(', ')||'—'}</dd></dl>
        <Receipts items={pkg.operations}/>
      </>}
      {repo&&<>
        <p>{repo.uri} · {repo.suite}</p>
        {repo.error&&<p role="status">{message(repo.error)}</p>}
        <Receipts items={repo.operations}/>
        {!selected.action&&<>
          <h3>Clés GPG</h3>
          {repo.keys.length?<dl>{repo.keys.map(key=><div key={key.fingerprint}>
            <dt style={{overflowWrap:'anywhere'}}>{key.fingerprint}</dt>
            <dd>{key.expires?'Valide jusqu’au '+new Date(key.expires).toLocaleDateString('fr-FR'):'Date de validité indisponible'}</dd>
          </div>)}</dl>:<p>Aucune clé relevée.</p>}
          <RepositoryIndex repository={repo}/>
        </>}
      </>}
      {selected.action&&data?.admin&&<Confirmation selection={selected} repository={repo} busy={data.busy}/>}
    </Dialog>}
  </>
}
