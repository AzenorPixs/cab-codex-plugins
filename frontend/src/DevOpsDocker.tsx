import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {useState,type FormEvent,type ReactNode} from 'react'
import {api} from './api'
import {Dialog,message,RepositoryLogo} from './DevOpsAptPackages'
import {DockerPackageOperation} from './DevOpsGithubPackages'

const endpoint='devops/docker'
type Action='install'|'uninstall'|'configure'
type Settings={compose?:boolean;log_driver?:string;insecure_registries?:string[]}
type Request=Settings & {action:Action}
type Operation={id:string;state:string;error?:string|null}
type ToolOperation={repository:'docker/compose'|'wagoodman/dive';action:'install'|'update'|'uninstall'}
type DiveState={installed:boolean|null;version:string|null;path:string|null
  can_install:boolean;can_remove:boolean;can_update:boolean;receipt:Operation|null}
type Package={name:string;version:string|null;architecture?:string}
type Observation={
  admin:boolean;installed:boolean;busy:boolean;packages:Package[];service:string
  compose:{version:string|null;path:string|null;can_remove?:boolean;can_update?:boolean;receipt:Operation|null}
  dive:DiveState
  toolkit:string|null;nvidia:{present:boolean;packages:Package[];active_version:string|null}
  settings:{log_driver:string;insecure_registries:string[]}|null;operations:Operation[]
}
type Repository={id:string;name:string;activation:unknown}
type Plan={digest:string;plan:{
  packages:string[];repositories:Repository[];containers:string[];restart?:boolean
  changes:{package:string;action:string;version:string|null}[]
  compose:{action:'install'|'uninstall';version:string|null}|null
  daemon:{log_driver:string;insecure_registries:string[]}|null;nvidia?:boolean
}}
const titles={install:'Installer Docker',uninstall:'Désinstaller Docker',configure:'Appliquer les réglages Docker'}
const services:Record<string,string>={active:'Actif',inactive:'Arrêté',failed:'En échec',
  activating:'Démarrage',deactivating:'Arrêt en cours',reloading:'Rechargement'}
const states:Record<string,string>={pending:'En attente',running:'En cours',completed:'Terminé',failed:'Échec',
  unknown:'Effet à vérifier',removing:'Retrait',installing:'Installation',downloading:'Téléchargement',verifying:'Vérification'}
const errors:Record<string,string>={
  'docker-config-invalid':'Le fichier daemon.json est invalide.',
  'docker-config-changed':'La configuration Docker a changé. Rechargez le plan.',
  'docker-config-validation-failed':'Docker a rejeté la configuration proposée.',
  'docker-config-activation-failed':'Docker n’a pas redémarré. La configuration précédente a été restaurée.',
  'docker-config-restore-unconfirmed':'Le redémarrage après restauration reste à vérifier.',
  'docker-compose-unmanaged':'Le chemin de Docker Compose ne correspond pas à une copie reconnue.',
  'docker-compose-release-unavailable':'La version GitHub de Docker Compose est indisponible.',
  'docker-compose-operation-unavailable':'Le moteur GitHub n’a pas accepté l’opération Compose.',
  'docker-package-removal-outside-plan':'APT indique que le retrait toucherait des paquets hors du moteur Docker.',
  'docker-package-install-would-remove':'APT indique que l’installation retirerait un paquet existant.',
  'docker-engine-used-by-cab':'Un conteneur CAB utilise le moteur Docker.',
  'docker-engine-host-required':'Le retrait doit être réalisé depuis l’hôte CAB.',
  'docker-containers-unavailable':'L’inventaire des conteneurs en cours est indisponible.',
  'docker-apt-source-unavailable':'La source attendue est indisponible dans le catalogue APT.',
  'docker-apt-candidate-unavailable':'Une version des paquets demandés est indisponible dans le dépôt APT.',
  'docker-nvidia-runtime-unavailable':'Le runtime NVIDIA est indisponible sur l’hôte.',
  'docker-insecure-registry-addition-unavailable':'Seules les entrées déjà présentes sur l’hôte peuvent être conservées.',
  'docker-registries-invalid':'Saisissez un hôte, un hôte avec port ou une plage CIDR par ligne.',
}
function issue(error:unknown){
  if(typeof error==='string')return errors[error]??message(error)
  const detail=message(error)
  return errors[detail]??detail
}
function Field({label,children}:{label:string;children:ReactNode}){
  return <div><dt>{label}</dt><dd>{children}</dd></div>
}
function Versions({packages}:{packages:Package[]}){
  return <table>
    <thead><tr><th scope="col">Paquet APT</th><th scope="col">Version installée</th></tr></thead>
    <tbody>{packages.map(item=><tr key={item.name+(item.architecture??'')}>
      <th scope="row">{item.name}{item.architecture&&' · '+item.architecture}</th>
      <td>{item.version??'Absent'}</td>
    </tr>)}</tbody>
  </table>
}
function Receipt({title,operation}:{title:string;operation:Operation}){
  return <details>
    <summary>{title} · {states[operation.state]??operation.state}</summary>
    <p>Reçu {operation.id}</p>
    {operation.error&&<p role="status">{issue(operation.error)}</p>}
  </details>
}
function Editor({observation,close,submit,operateTool}:{
  observation:Observation;close:()=>void;submit:(value:Settings)=>void
  operateTool:(operation:ToolOperation)=>void
}){
  const [compose,setCompose]=useState(!observation.installed&&!observation.compose.path)
  const dive=observation.dive
  const diveBusy=Boolean(dive.receipt&&!['completed','failed'].includes(dive.receipt.state))
  const [driver,setDriver]=useState(observation.settings?.log_driver??'syslog')
  const [registries,setRegistries]=useState(
    (observation.settings?.insecure_registries??[]).join('\n'))
  function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    submit({compose:observation.compose.path?undefined:compose,log_driver:driver.trim(),
      insecure_registries:registries.split(/\r?\n/).map(entry=>entry.trim()).filter(Boolean)})
  }
  return <Dialog title="Éditer Docker" close={close} closeLabel="Annuler">
    <form onSubmit={save}>
      {observation.compose.path?<div>
        <p>Docker Compose {observation.compose.version??'· version indisponible'}</p>
        <button type="button" className="secondary-button" disabled={!observation.compose.can_update}
          onClick={()=>operateTool({repository:'docker/compose',action:'update'})}>Mettre à jour Docker Compose</button>
        <button type="button" className="secondary-button" disabled={!observation.compose.can_remove}
          onClick={()=>operateTool({repository:'docker/compose',action:'uninstall'})}>Désinstaller Docker Compose</button>
      </div>:<p><label><input type="checkbox" checked={compose}
        onChange={event=>setCompose(event.currentTarget.checked)}/> Installer Docker Compose via GitHub</label></p>}
      <div>
        <p>Dive · {dive.version??(dive.installed===false?'Absent':'Indisponible')}</p>
        {dive.installed===false?<button type="button" className="secondary-button"
          disabled={!dive.can_install||diveBusy}
          onClick={()=>operateTool({repository:'wagoodman/dive',action:'install'})}>Installer Dive</button>:<>
          <button type="button" className="secondary-button" disabled={!dive.can_update||diveBusy}
            onClick={()=>operateTool({repository:'wagoodman/dive',action:'update'})}>Mettre à jour Dive</button>
          <button type="button" className="secondary-button" disabled={!dive.can_remove||diveBusy}
            onClick={()=>operateTool({repository:'wagoodman/dive',action:'uninstall'})}>Désinstaller Dive</button>
        </>}
      </div>
      <p><label>Pilote de journalisation <input required value={driver} maxLength={64}
        onChange={event=>setDriver(event.currentTarget.value)}/></label></p>
      <p><label>Registres non sécurisés <textarea value={registries} rows={4}
        aria-describedby="docker-registry-format" onChange={event=>setRegistries(event.currentTarget.value)}/></label></p>
      <p id="docker-registry-format">Vous pouvez retirer une entrée de la liste détectée sur l’hôte.</p>
      <p><button type="submit">{observation.installed?'Vérifier le plan':'Préparer l’installation'}</button></p>
    </form>
  </Dialog>
}
function Confirmation({request,close,sent}:{
  request:Request;close:()=>void;sent:()=>void
}){
  const [id]=useState(()=>crypto.randomUUID())
  const preview=useQuery({queryKey:[endpoint,'plan',id],queryFn:()=>api<Plan>(endpoint+'/plan',request),
    retry:false,refetchOnWindowFocus:false})
  const operation=useMutation({
    mutationFn:(digest:string)=>api<Operation>(endpoint+'/operations',{
      ...request,digest,confirmed:true,request_id:id,
    }),
    onSuccess:sent,
  })
  const plan=preview.data?.plan
  return <Dialog title={titles[request.action]} close={close} closeLabel="Annuler" saving={operation.isPending}>
    <p>Hôte CAB</p>
    {preview.isPending&&<p role="status">Calcul du plan…</p>}
    {preview.isError&&<p role="alert">{issue(preview.error)}</p>}
    {operation.isError&&<p role="alert">{issue(operation.error)}</p>}
    {plan&&<>
      {plan.repositories.filter(repo=>repo.activation).map(repo=><p key={repo.id}>Activer le dépôt {repo.name}</p>)}
      {plan.packages.length>0&&<dl className="project-configuration-values">
        <Field label={request.action==='uninstall'?'Paquets à retirer':'Paquets à installer'}>{plan.packages.join(', ')}</Field>
      </dl>}
      {plan.changes.length>0&&<ul>{plan.changes.map(change=><li key={change.package}>
        {change.action==='Remv'?'Retirer':'Installer'} {change.package} {change.version}
      </li>)}</ul>}
      {plan.compose&&<p>{plan.compose.action==='install'?'Installer':'Retirer'} Docker Compose autonome {plan.compose.version}</p>}
      {plan.daemon&&<dl className="project-configuration-values">
        <Field label="Journalisation">{plan.daemon.log_driver}</Field>
        <Field label="Registres non sécurisés">{plan.daemon.insecure_registries.join(', ')||'Aucun'}</Field>
        {plan.nvidia&&<Field label="Runtime NVIDIA">nvidia-container-runtime</Field>}
      </dl>}
      {plan.containers.length>0&&(plan.restart||request.action==='uninstall')&&
        <p>Conteneurs actifs concernés · {plan.containers.join(', ')}</p>}
      {plan.restart&&<p>Docker redémarrera si la configuration change.</p>}
      {request.action==='uninstall'&&<p>Les données, les comptes, les dépôts, Docker Compose et Dive sont conservés.</p>}
      <p><button type="button" disabled={operation.isPending}
        onClick={()=>operation.mutate(preview.data!.digest)}>Confirmer</button></p>
    </>}
  </Dialog>
}
export function DevOpsDocker(){
  const cache=useQueryClient()
  const query=useQuery({queryKey:[endpoint],queryFn:()=>api<Observation>(endpoint),refetchInterval:5000})
  const [editing,setEditing]=useState(false)
  const [showDrivers,setShowDrivers]=useState(false)
  const [confirmation,setConfirmation]=useState<Request|null>(null)
  const [toolOperation,setToolOperation]=useState<ToolOperation|null>(null)
  const observed=query.data
  const operation=observed?.operations[0]
  const allowed=Boolean(observed?.admin&&!observed.busy&&!query.isError)
  function edit(value:Settings){
    setEditing(false)
    if(observed?.installed){
      setConfirmation({action:'configure',...value})
    }else{
      setConfirmation({action:'install',...value})
    }
  }
  function toggle(){
    if(!observed)return
    if(observed.installed)setConfirmation({action:'uninstall'})
    else setConfirmation({action:'install',compose:observed.compose.path?undefined:true})
  }
  function sent(){
    setConfirmation(null)
    void cache.invalidateQueries({queryKey:[endpoint]})
  }
  return <div className="agents-grid project-forges docker-project-grid">
    <article className="agent-card forge-card project-configuration-card" aria-labelledby="docker-engine-title">
      <div className="forge-heading">
        <h2 id="docker-engine-title"><RepositoryLogo name="Docker"/>Docker</h2>
        <div className="catalog-provider-actions">
          <button type="button" className="forge-edit" disabled={!allowed||!observed?.settings}
            onClick={()=>setEditing(true)}>Éditer</button>
          <button type="button" className="forge-activation-switch" role="switch"
            aria-checked={Boolean(observed?.installed)} aria-label="Installation Docker" disabled={!allowed}
            onClick={toggle}><span>0</span><span>1</span></button>
        </div>
      </div>
      <div className="forge-card-content">
        {(query.isError||!observed)&&<p role="status">{query.isError?'État Docker indisponible':'Lecture de l’hôte…'}</p>}
        {observed&&!query.isError&&<>
          <dl className="project-configuration-values">
            <Field label="Service Docker">{services[observed.service]??'Indisponible'}</Field>
            {observed.packages.map(item=><Field key={item.name} label={item.name}>{item.version??'Absent'}</Field>)}
            <Field label="Docker Compose">{observed.compose.version??(observed.compose.path?'Version indisponible':'Absent')}</Field>
            <Field label="Dive">{observed.dive.version??(observed.dive.installed===false?'Absent':'Indisponible')}</Field>
            <Field label="Drivers Nvidia">{observed.nvidia.present
              ?<button className="text-button" type="button" onClick={()=>setShowDrivers(true)}>Oui</button>
              :'Non'}</Field>
          </dl>
          {operation&&operation.state!=='completed'&&<Receipt title="Opération Docker" operation={operation}/>}
          {observed.compose.receipt&&<Receipt title="Docker Compose · GitHub" operation={observed.compose.receipt}/>}
          {observed.dive.receipt&&observed.dive.receipt.state!=='completed'&&
            <Receipt title="Dive · GitHub" operation={observed.dive.receipt}/>}
        </>}
      </div>
      {observed&&editing&&<Editor observation={observed} close={()=>setEditing(false)} submit={edit}
        operateTool={operation=>{setEditing(false);setToolOperation(operation)}}/>}
      {toolOperation&&<DockerPackageOperation {...toolOperation} close={()=>setToolOperation(null)}/>}
      {observed&&showDrivers&&<Dialog title="Drivers Nvidia" close={()=>setShowDrivers(false)}>
        <dl className="project-configuration-values">
          <Field label="Pilote actif">{observed.nvidia.active_version??'Non détecté'}</Field>
          <Field label="NVIDIA Container Toolkit">{observed.toolkit??'Absent'}</Field>
        </dl>
        <Versions packages={observed.nvidia.packages}/>
      </Dialog>}
      {confirmation&&<Confirmation request={confirmation}
        close={()=>setConfirmation(null)} sent={sent}/>}
    </article>
  </div>
}
