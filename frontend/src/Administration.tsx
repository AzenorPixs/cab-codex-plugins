import {newRequestId} from './requestId'
import {filterTableRows,TableFiller,TableNavigation,tablePage,useTableSearch} from './TableNavigation'
import {CompletionCatalog} from './AgentCatalogLive'
import {AgentCatalog,AgentNavigation,type CatalogPage} from './AgentCatalog'
import {McpVersions} from './McpConnections'
import {AgentUsers} from './AgentUsers'
import {AgentMcpConfigurations} from './AgentMcpConfigurations'
import {useEffect,useState,type ReactNode} from 'react'
import {Shape,ShapeStream} from '@electric-sql/client'
import {Link,useRouterState} from '@tanstack/react-router'
import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {api,ApiError} from './api'
import {InterfaceSettings} from './InterfaceSettings'
import {CodexWebProjectAccess} from './CodexWebProjectAccess'

type Section='agents'|'agent-administration'|'database'|'devops'|'interface'|'projects'|'web-server'
const pages=[['agents','Agents'],['database','Base de données'],['binaries','Binaires'],['devops','DevOps'],['export','Export'],['git','Git'],['interface','Interface'],['update','Mise à jour'],['projects','Projets'],['web-server','Serveur Web']] as const
export function AdministrationShell({children}:{children:ReactNode}){
  const path=useRouterState({select:state=>state.location.pathname})
  return <div className="administration-layout administration-shell"><aside className="administration-sidebar"><h2>Administration</h2><nav aria-label="Administration">{pages.map(([id,label])=><Link key={id} to={`/administration/${id}`} activeOptions={{exact:true}} className={path===`/administration/${id}`?'selected':''}>{label}</Link>)}</nav></aside><div className="administration-content">{children}</div></div>
}
type Configuration={path:string;revision:string;configuration:Record<string,unknown>;restart_required:boolean;pending_fields:string[];secret_placeholder:string;logging_levels:string[]}
type Agent={runtime:{running:boolean;mcp_running:boolean;mcp_connected:boolean;mcp_state:string};release:{version?:string;url?:string;provider_label?:string;status?:string;checked_at?:number;next_check?:number};connector_path:string;connector_agent:string;agent:string;label:string;path:string;resolved_path:string;state:string;version:string|null;mcp_configurations:{path:string;account:string;state:string;servers:{name:string;state:string;runtime:string}[]}[]}
type Inventory={agents:Agent[];runtime_notice:string}
type AgentStatus={id:string;label:string;position:number;installed:boolean|null;running:boolean|null;local_version:string|null;mcp_connected:boolean|null;mcp_versions:string[]}
type AgentStatuses={agents:AgentStatus[]}
type Field={key:string;label:string;kind?:'list'|'port'|'secret'|'logging';help?:string;required?:boolean;pattern?:string;min?:number;max?:number}
const networkFields:Field[]=[
  {key:'web_listen_host',label:'Adresse d’écoute',required:true,help:'Saisir * pour toutes les interfaces ou une adresse IP locale, par exemple 127.0.0.1.'},
  {key:'web_listen_port',label:'Port TCP',kind:'port',required:true,min:1,max:65535},
]
const projectSettingsColumns: Field[][] = [
  [
    {key:'development_tools_root',label:'Chemin absolu des outils de développements'},
    {key:'projects_root',label:'Chemin absolu des projets'},
    {key:'projects_directory_mode',label:'Droits POSIX des dossiers',pattern:'[0-7]{4}'},
    {key:'projects_file_mode',label:'Droits POSIX des fichiers non exécutables',pattern:'[0-7]{4}'},
  ],
  [
    {key:'projects_user',label:'Compte POSIX'},
    {key:'projects_group',label:'Groupe POSIX'},
    {key:'projects_executable_mode',label:'Droits POSIX des fichiers exécutables',pattern:'[0-7]{4}'},
    {key:'projects_executable_extensions',label:'Extensions de fichiers exécutables',required:false,help:'Extensions séparées par une virgule. Elles imposent le mode 0770.'},
  ],
]
const fields:Record<Section,Field[]>={
  agents:[],
  'agent-administration':[],
  database:[{key:'database_host',label:'Hôte PostgreSQL'},{key:'database_port',label:'Port PostgreSQL',kind:'port'},{key:'database',label:'Nom de la base'},{key:'database_user',label:'Compte applicatif'},{key:'database_password',label:'Mot de passe applicatif',kind:'secret'},{key:'migrator_user',label:'Compte de migration'},{key:'migrator_password',label:'Mot de passe de migration',kind:'secret'},{key:'electric_user',label:'Compte de réplication Electric'},{key:'electric_password',label:'Mot de passe Electric',kind:'secret'}],
  devops:[],
  interface:[],
  projects:projectSettingsColumns.flat(),
  'web-server':[{key:'web_public_urls',label:'URLs des virtual hosts déclarés',kind:'list',help:'Une origine complète par ligne, par exemple https://cab.example.org. Aucun proxy ni certificat n’est créé.'},{key:'web_allowed_hosts',label:'Noms d’hôtes supplémentaires autorisés',kind:'list',help:'Un nom DNS ou une adresse IP par ligne. Les noms des URLs déclarées sont également autorisés.'},{key:'web_csrf_trusted_origins',label:'Origines CSRF de confiance',kind:'list',help:'Une origine http:// ou https:// par ligne, avec le port si nécessaire. La protection CSRF reste active.'},{key:'electric_port',label:'Port interne Electric',kind:'port'},{key:'electric_secret',label:'Secret interne Electric',kind:'secret'},{key:'logging',label:'Niveau de journalisation',kind:'logging'}],
}
export function ConfigurationAccess({login,section,selectedAgent,catalog}:{login:ReactNode;section:Section;selectedAgent?:string;catalog?:CatalogPage}){
  if(section==='projects')return <ProjectSettings login={login}/>
  if(section==='devops')return <DevOpsSettings login={login}/>
  return <ServiceConfigurationAccess login={login} section={section} selectedAgent={selectedAgent} catalog={catalog}/>
}
function ServiceConfigurationAccess({login,section,selectedAgent,catalog}:{login:ReactNode;section:Section;selectedAgent?:string;catalog?:CatalogPage}){
  const [notice,setNotice]=useState('')
  const query=useQuery({queryKey:['service-configuration'],queryFn:()=>api<Configuration>('administration/configuration')})
  if(query.isPending)return <p role="status">Chargement de la configuration…</p>
  if(query.error)return login
  const initial=query.data
  if(section==='agents'||section==='agent-administration')return <Agents selectedAgent={selectedAgent} catalog={catalog} administration={section==='agent-administration'}/>
  return <section className="administration"><h1>{pages.find(([id])=>id===section)?.[1]}</h1>
    {notice&&<p role="status">{notice}</p>}
    {initial.restart_required&&<p role="status" className="pending-configuration">Redémarrage nécessaire pour appliquer : {initial.pending_fields.map(key=>networkFields.find(field=>field.key===key)?.label??key).join(', ')}. La configuration active est conservée jusque-là.</p>}
    {section==='interface'?<InterfaceSettings/>:<SettingsForm key={section+initial.revision} initial={initial} fields={fields[section]} network={section==='web-server'} onSaved={()=>setNotice('Configuration enregistrée.')}/>}
  </section>
}

const devopsSettings = 'administration/devops'
const devopsGroups = [
  {title:'Conteneur LXC', keys:['LXC_IP','LXC_USER','LXC_PASSWORD']},
  {title:'PostgreSQL de test', keys:['PG_HOST','PG_PORT','PG_DATABASE','PG_USERNAME','PG_PASSWORD']},
]
type DevOpsConfiguration = {revision:string;configuration:Record<string,string>;secret_placeholder:string}

function DevOpsSettings({login}:{login:ReactNode}){
  const cache=useQueryClient()
  const query=useQuery({queryKey:[devopsSettings],queryFn:()=>api<DevOpsConfiguration>(devopsSettings)})
  const save=useMutation({
    mutationFn:(value:{revision:string;configuration:Record<string,string>})=>api<DevOpsConfiguration>(devopsSettings,value),
    onSuccess:value=>cache.setQueryData([devopsSettings],value),
  })
  if(query.isPending)return <p role="status">Chargement des réglages DevOps…</p>
  if(query.error instanceof ApiError&&['authentication-required','administrator-required'].includes(query.error.code))return login
  if(!query.data)return <p role="alert">Réglages DevOps indisponibles.</p>
  const current=query.data
  return <section className="administration">
    <h1>DevOps</h1>
    <form key={current.revision} className="settings-form" onSubmit={event=>{
      event.preventDefault()
      const values=new FormData(event.currentTarget)
      save.mutate({revision:current.revision,configuration:Object.fromEntries(devopsGroups.flatMap(group=>
        group.keys.map(key=>[key,String(values.get(key)??'')])) )})
    }}>
      <div className="project-settings-columns">
        {devopsGroups.map(group=><fieldset key={group.title}>
          <legend>{group.title}</legend>
          {group.keys.map(key=><label key={key}>{key}
            <input name={key} type={key.endsWith('_PASSWORD')?'password':'text'}
              autoComplete={key.endsWith('_PASSWORD')?'new-password':'off'}
              defaultValue={current.configuration[key]??''} disabled={save.isPending} />
          </label>)}
        </fieldset>)}
      </div>
      {save.isError&&<p role="alert">{save.error.message}</p>}
      {save.isSuccess&&<p role="status">Réglages DevOps enregistrés.</p>}
      <button type="submit" disabled={save.isPending}>{save.isPending?'Enregistrement…':'Enregistrer'}</button>
    </form>
  </section>
}

type ProjectConfiguration={revision:string;configuration:Record<string,string>}
const projectSettingsPath='administration/project-settings'
const projectSettingsKey=[projectSettingsPath]
const posixRefreshPath=projectSettingsPath+'/posix-refresh'
const posixRefreshKey=[posixRefreshPath]
type PosixRefreshState='queued'|'running'|'completed'|'partial'|'superseded'
type PosixRefresh={available:boolean;job:{request_id:string;state:PosixRefreshState;origin:'manual'|'automatic'}|null}
const posixRefreshMessages:Record<PosixRefreshState,string>={
  queued:'Réactualisation POSIX demandée.',
  running:'Réactualisation POSIX en cours…',
  completed:'Réactualisation POSIX terminée.',
  partial:'Passe POSIX terminée avec des entrées indisponibles.',
  superseded:'Les réglages POSIX ont changé avant la passe. Relancez la réactualisation.',
}

function ProjectSettings({login}:{login:ReactNode}){
  const client=useQueryClient()
  const [draft,setDraft]=useState<ProjectConfiguration>()
  const [notice,setNotice]=useState('')
  const query=useQuery({queryKey:projectSettingsKey,queryFn:()=>api<ProjectConfiguration>(projectSettingsPath),networkMode:'always'})
  const ready=Boolean(query.data)
  const refreshStatus=useQuery({queryKey:posixRefreshKey,queryFn:()=>api<PosixRefresh>(posixRefreshPath),
    enabled:ready,networkMode:'always',refetchInterval:2000})
  const refresh=useMutation({
    networkMode:'always',
    mutationFn:()=>api<PosixRefresh>(posixRefreshPath,{request_id:newRequestId()}),
    onSuccess:value=>client.setQueryData(posixRefreshKey,value),
    onSettled:()=>client.invalidateQueries({queryKey:posixRefreshKey}),
  })
  const refreshState=refreshStatus.data?.job?.state
  const refreshing=refresh.isPending||refreshState==='queued'||refreshState==='running'
  useEffect(()=>{
    if(!ready)return
    const controller=new AbortController()
    const stream=new ShapeStream({url:new URL('/api/v1/sync/administration/projects',location.origin).href,signal:controller.signal,onError:()=>({})})
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(({rows})=>{
      const row=rows.find(value=>value.key==='projects')
      if(!row||typeof row.revision!=='string'||!row.settings||typeof row.settings!=='object')return
      const settings=row.settings as Record<string,unknown>
      const configuration:Record<string,string>={}
      for(const {key} of fields.projects){
        const value=settings[key]
        if(typeof value!=='string')return
        configuration[key]=value
      }
      client.setQueryData<ProjectConfiguration>(projectSettingsKey,{revision:row.revision,configuration})
    })
    return ()=>{unsubscribe();controller.abort()}
  },[client,ready])
  const save=useMutation({
    networkMode:'always',
    mutationFn:(value:ProjectConfiguration)=>api<ProjectConfiguration>(projectSettingsPath,value),
    onSuccess:value=>{
      client.setQueryData(projectSettingsKey,value)
      client.invalidateQueries({queryKey:['projects-settings']})
      client.invalidateQueries({queryKey:posixRefreshKey})
      setDraft(undefined)
      setNotice('Configuration enregistrée.')
    },
    onError:()=>client.invalidateQueries({queryKey:projectSettingsKey}),
  })
  if(query.error instanceof ApiError&&['authentication-required','administrator-required'].includes(query.error.code))return login
  const live=query.data
  const current=draft??live
  const stale=Boolean(draft&&live&&draft.revision!==live.revision)
  const saveError=save.error instanceof ApiError&&save.error.code==='project-settings-projection-pending'
    ? 'Le fichier a été enregistré. La synchronisation de la base est en attente.'
    : save.error?.message
  const renderField = ({key, label, help, required = true, pattern}: Field) => current && <label key={key}>{label}
    <input name={key} type="text" autoComplete="off" required={required} pattern={pattern} inputMode={pattern ? 'numeric' : undefined} disabled={save.isPending} value={current.configuration[key]} onChange={event => {
      setNotice('')
      setDraft({...current, configuration:{...current.configuration, [key]:event.target.value}})
    }}/>
    {help && <span className="field-help">{help}</span>}
  </label>
  return <section className="administration">
    <h1>Projets</h1>
    {!current&&<p role={query.isError?'alert':'status'}>{query.isError?'Réglages des projets indisponibles.':'Chargement de la configuration…'}</p>}
    {notice&&<p role="status">{notice}</p>}
    {current&&<form className="settings-form" onSubmit={event=>{event.preventDefault();if(!stale)save.mutate(current)}}>
      <div className="project-settings-columns project-posix-settings">
        {projectSettingsColumns.map(column => <div key={column[0].key}>{column.map(renderField)}</div>)}
      </div>
      {stale&&<p role="alert">Les réglages ont changé pendant la saisie. <button type="button" onClick={()=>{setDraft(undefined);save.reset()}}>Afficher les valeurs actuelles</button></p>}
      {saveError&&!stale&&<p role="alert">{saveError}</p>}
      <div className="form-actions">
        <button disabled={save.isPending||stale} type="submit">{save.isPending?'Enregistrement…':'Enregistrer'}</button>
        <button type="button" className="secondary-button"
          disabled={save.isPending||Boolean(draft)||refreshing||!refreshStatus.data?.available}
          onClick={()=>refresh.mutate()}>Réactualiser les droits POSIX</button>
      </div>
      {refresh.isError ? <p role="alert">{refresh.error instanceof ApiError&&refresh.error.code==='projects-posix-policy-required'
        ? 'Enregistrez les réglages POSIX avant de lancer une réactualisation.' : refresh.error.message}</p>
        : refreshState&&<p role="status">{posixRefreshMessages[refreshState]}</p>}
    </form>}
    {current && <ProjectDefaultLicenseSettings/>}
    <CodexWebProjectAccess/>
  </section>
}

type DefaultProjectLicense = {license: string; revision: string}
type ProjectLicenseCatalogue = DefaultProjectLicense & {licenses: string[]}
const projectLicensePath = 'administration/project-default-license'
const projectLicenseKey = [projectLicensePath]

function ProjectDefaultLicenseSettings() {
  const client = useQueryClient()
  const [draft, setDraft] = useState<DefaultProjectLicense>()
  const query = useQuery({
    queryKey: projectLicenseKey,
    queryFn: () => api<ProjectLicenseCatalogue>(projectLicensePath),
  })
  const save = useMutation({
    mutationFn: (value: DefaultProjectLicense) => api<DefaultProjectLicense>(projectLicensePath, value),
    onSuccess: value => {
      client.setQueryData<ProjectLicenseCatalogue>(projectLicenseKey, previous => previous && {...previous, ...value})
      setDraft(undefined)
    },
    onError: error => {
      if (error instanceof ApiError && error.code === 'configuration-revision-stale') {
        client.invalidateQueries({queryKey: projectLicenseKey})
      }
    },
  })
  const catalogue = query.data
  if (!catalogue) {
    return <p role={query.isError ? 'alert' : 'status'}>
      {query.isError ? 'Catalogue des licences indisponible.' : 'Chargement des licences…'}
    </p>
  }
  const current = draft ?? catalogue
  const unavailable = !catalogue.licenses.includes(current.license)
  const stale = current.revision !== catalogue.revision
  return <div className="settings-form project-settings-columns">
    <form onSubmit={event => {
      event.preventDefault()
      if (draft && !unavailable && !stale) save.mutate(draft)
    }}>
      <label>Licence par défaut
        <select name="default_project_license" value={current.license} disabled={save.isPending} onChange={event => {
          save.reset()
          setDraft({license: event.target.value, revision: catalogue.revision})
        }}>
          {unavailable && <option value={current.license} disabled>{current.license} (indisponible)</option>}
          {catalogue.licenses.map(license => <option key={license} value={license}>{license}</option>)}
        </select>
      </label>
      {stale && <p role="alert">La licence enregistrée a changé. <button type="button" onClick={() => {
        setDraft(undefined)
        save.reset()
      }}>Afficher le choix actuel</button></p>}
      {save.isError && !stale && <p role="alert">Impossible d’enregistrer la licence par défaut.</p>}
      {save.isSuccess && <p role="status">Licence par défaut enregistrée.</p>}
      <button type="submit" disabled={!draft || draft.license === catalogue.license || unavailable || stale || save.isPending}>
        {save.isPending ? 'Enregistrement…' : 'Enregistrer la licence'}
      </button>
    </form>
  </div>
}

function SettingsForm({initial,fields:otherFields,network,onSaved}:{initial:Configuration;fields:Field[];network:boolean;onSaved:()=>void}){
  const client=useQueryClient()
  const items=network?[...networkFields,...otherFields]:otherFields
  const [values,setValues]=useState<Record<string,string>>(()=>Object.fromEntries(items.map(field=>{const value=initial.configuration[field.key];return [field.key,field.kind==='list'?(Array.isArray(value)?value.join('\n'):''):field.kind==='logging'?String((value as {level?:string})?.level||'INFO'):String(value??'')]})))
  const save=useMutation({mutationFn:()=>{const configuration:Record<string,unknown>={};for(const field of items){const value=values[field.key];if(value===''&&initial.configuration[field.key]===undefined&&field.kind!=='list')continue;configuration[field.key]=field.kind==='list'?value.split('\n').map(item=>item.trim()).filter(Boolean):field.kind==='port'?Number(value):field.kind==='logging'?{level:value}:value}return api<Configuration>('administration/configuration',{revision:initial.revision,configuration})},onSuccess:value=>{client.setQueryData(['service-configuration'],value);client.invalidateQueries({queryKey:['agents-inventory']});client.invalidateQueries({queryKey:['projects-settings']});onSaved()}})
  const renderField=(field:Field)=><label key={field.key}>{field.label}{field.kind==='list'?<textarea name={field.key} rows={4} spellCheck={false} value={values[field.key]} onChange={event=>setValues(previous=>({...previous,[field.key]:event.target.value}))}/>:field.kind==='logging'?<select name={field.key} value={values[field.key]} onChange={event=>setValues(previous=>({...previous,[field.key]:event.target.value}))}>{initial.logging_levels.map(level=><option key={level}>{level}</option>)}</select>:<input name={field.key} type={field.kind==='secret'?'password':field.kind==='port'?'number':'text'} autoComplete="off" required={field.required} min={field.min} max={field.max} value={values[field.key]} onChange={event=>setValues(previous=>({...previous,[field.key]:event.target.value}))}/>}<span className="field-help">{field.help|| (field.kind==='secret'?'La valeur masquée conserve le secret actuel.':'')}</span></label>
  return <form className="settings-form" onSubmit={event=>{event.preventDefault();save.mutate()}}>
    {network&&<fieldset><legend>Réseau</legend>{networkFields.map(renderField)}</fieldset>}
    {otherFields.map(renderField)}<p className="configuration-help">Les réglages des projets et chemins des agents s’appliquent à chaud. La journalisation est rechargée à l’enregistrement. Les paramètres techniques nécessitent un redémarrage du service.</p>{save.error&&<p role="alert">{save.error.message}</p>}<button disabled={save.isPending} type="submit">{save.isPending?'Enregistrement…':'Enregistrer'}</button></form>
}
type ReminderSettings={seconds:number;second_seconds:number;last_seconds:number}
function AgentReminders(){
  const path='administration/agent-reminders'
  const client=useQueryClient()
  const settings=useQuery({queryKey:[path],queryFn:()=>api<ReminderSettings>(path)})
  const [draft,setDraft]=useState<ReminderSettings|null>(null)
  const values=draft??settings.data
  const navigation=useTableSearch()
  const save=useMutation({
    mutationFn:(value:ReminderSettings)=>api<ReminderSettings>(path,value),
    onSuccess:value=>{client.setQueryData([path],value);setDraft(null)},
  })
  if(!values)return settings.error?<p role="alert">Réglages des rappels indisponibles.</p>:null
  const fields=[['seconds','Relances 1 à 3'],['second_seconds','Quatrième relance'],['last_seconds','Dernière relance']] as const
  const matching=filterTableRows([...fields],navigation.query,([key,label])=>[label,values[key]])
  const {rows,current,pages}=tablePage(matching,navigation.page)
  return <section className="agent-card">
    <h2>Rappels d’inactivité</h2>
    <p>Le délai court depuis la dernière activité ou le dernier rappel. Saisir 0 au premier délai désactive les rappels.</p>
    <form onSubmit={event=>{event.preventDefault();save.mutate(values)}}>
      <div className="table-wrap"><table className="monitor-table" aria-label="Rappels d’inactivité">
        <thead><tr><th scope="col">Relance</th><th scope="col">Délai (secondes)</th></tr></thead>
        <tbody>{rows.map(([key,label])=><tr key={key}>
          <td data-label="Relance"><label htmlFor={'agent-reminder-'+key}>{label}</label></td>
          <td data-label="Délai (secondes)"><input id={'agent-reminder-'+key} type="number" required min={key==='seconds'?0:30} max={86400} step={1} value={values[key]}
            onChange={event=>setDraft({...values,[key]:event.target.valueAsNumber})}/></td>
        </tr>)}
          <TableFiller count={rows.length} columns={2} empty="Aucun résultat."/>
        </tbody>
      </table></div>
      <TableNavigation {...navigation} label="Pagination des rappels" searchLabel="Rechercher dans les rappels"
        current={current} pages={pages} total={matching.length}/>
      <button type="submit" disabled={!draft||save.isPending}>Enregistrer les rappels</button>
      {save.isError&&<p role="alert">Saisir des délais croissants. Le premier délai est compris entre 30 secondes et un jour, ou vaut 0.</p>}
      {save.isSuccess&&!draft&&<p role="status">Délais enregistrés.</p>}
    </form>
  </section>
}

function Agents({selectedAgent,catalog,administration}:{selectedAgent?:string;catalog?:CatalogPage;administration:boolean}){
  const client=useQueryClient()
  const status=useQuery({queryKey:['agent-status'],queryFn:()=>api<AgentStatuses>('administration/agent-status')})
  const query=useQuery({queryKey:['agents-inventory'],queryFn:()=>api<Inventory>('administration/agents'),enabled:!catalog})
  useEffect(()=>{
    const controller=new AbortController()
    const boolean=(value:unknown):boolean|null=>value===true||value==='true'?true:value===false||value==='false'?false:null
    const versions=(value:unknown):string[]=>{if(Array.isArray(value))return value.filter((item):item is string=>typeof item==='string');if(typeof value==='string'){try{const parsed:unknown=JSON.parse(value);return Array.isArray(parsed)?parsed.filter((item):item is string=>typeof item==='string'):[]}catch{return []}}return []}
    const stream=new ShapeStream({url:new URL('/api/v1/sync/agents',location.origin).href,signal:controller.signal,onError:()=>({})})
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(({rows})=>{if(rows.length)client.setQueryData<AgentStatuses>(['agent-status'],{agents:rows.map(row=>({id:String(row.id),label:String(row.label),position:Number(row.position),installed:boolean(row.installed),running:boolean(row.running),local_version:row.local_version==null?null:String(row.local_version),mcp_connected:boolean(row.mcp_connected),mcp_versions:versions(row.mcp_versions)})).sort((a,b)=>a.position-b.position||a.id.localeCompare(b.id))})})
    return ()=>{unsubscribe();controller.abort()}
  },[client])
  if(status.isPending)return <p role="status">Chargement des agents…</p>
  if(status.error)return <p role="alert">Statut des agents indisponible : {status.error.message}</p>
  const paths:Record<string,string>={codex_desktop:'codex',codex:'codex-cli',opencode:'opencode'}
  const selected=status.data.agents.find(agent=>agent.id===selectedAgent)
  const placeholder:Agent|undefined=selected?{agent:selected.id,label:selected.label,runtime:{running:false,mcp_running:false,mcp_connected:false,mcp_state:'unverified'},release:{},connector_path:'',connector_agent:'',path:'',resolved_path:'',state:'loading',version:null,mcp_configurations:[]}:undefined
  const displayedAgents=selectedAgent&&selected?[query.data?.agents.find(agent=>agent.agent===selectedAgent)||placeholder!]:query.data?.agents||[]
  const overview=<section className={selectedAgent?'administration agent-detail':'administration agents-overview'}>{(selectedAgent||administration)&&<div className="agent-title"><h1 className={selected?.installed===true?'agent-installed':selected?.installed===false?'agent-missing':undefined}>{selected?.label||'Agents'}</h1>{selected?.installed===true&&<>{selected.running!==null&&<span className={'status-dot '+(selected.running?'status-up':'status-down')} role="img" aria-label={selected.running?'Agent démarré':'Agent arrêté'} title={selected.running?'Agent démarré':'Agent arrêté'}/>}<span className="installed-version" aria-label="Version installée">{selected.local_version||'Version inconnue'}</span></>}{selected&&<><span className={'mcp-live-badge agent-mcp-line '+(selected.mcp_connected===true?'':'mcp-not-connected')} title={selected.mcp_connected===true?'MCP connecté':selected.mcp_connected===false?'MCP déconnecté ; dernière version observée':'État MCP non observé'}><span className={'status-dot '+(selected.mcp_connected===true?'status-up':selected.mcp_connected===false?'status-down':'status-unknown')} role="img" aria-label={selected.mcp_connected===true?'MCP connecté':selected.mcp_connected===false?'MCP déconnecté':'État MCP non observé'}/>MCP {selected.label}{selected.mcp_versions.length>0&&' '+selected.mcp_versions.join(', ')}</span></>}</div>}{query.isPending&&<p role="status">Chargement des informations détaillées…</p>}{query.error&&<p role="alert">Inventaire des agents indisponible : {query.error.message}</p>}<div className={selectedAgent?'agents-grid agent-detail-grid':'agents-grid'}>{displayedAgents.map(agent=>{
    const installed=agent.state==='available';const runtime=agent.runtime;const release=agent.release
    return <div key={agent.agent} className={selectedAgent?'agent-detail-blocks':undefined}><section className="agent-card" data-agent={agent.agent}>
      {selectedAgent&&<h2 className="agent-block-heading">Informations</h2>}
      {!selectedAgent&&<div className="agent-title"><h2 className={installed?'agent-installed':'agent-missing'}>{agent.label}</h2>{installed&&<><span className={'status-dot '+(runtime.running?'status-up':'status-down')} role="img" aria-label={runtime.running?'Agent démarré':'Agent non démarré'} title={runtime.running?'Processus de l’agent détecté':'Aucun processus de l’agent détecté'}/><span className="installed-version" aria-label="Version installée">{agent.version||'Version inconnue'}</span>{release.version&&release.version!==agent.version&&<a className="available-version" href={release.url} target="_blank" rel="noreferrer" title="Dernière version disponible observée">{release.provider_label||(agent.agent==='codex_desktop'?'APT ChatGPT':'GitHub')} : {release.version}</a>}</>}<div className="agent-mcp-line"><McpVersions agent={agent.connector_agent}/></div></div>}
      <div className={selectedAgent?'agent-card-content':undefined}>{selectedAgent&&(agent.state==='loading'?<p role="status">Chargement des informations détaillées…</p>:<><div className="agent-info binary-info"><span>Binaire</span><code>{installed?agent.path:'Non installé'}</code></div>
      <div className="agent-info connector-info"><span>MCP</span><code>{agent.connector_path} mcp --agent {agent.connector_agent}</code></div></>)}
      {release.status==='unavailable'&&<p className="release-note">Vérification des versions indisponible ; dernière valeur connue conservée.</p>}
      {!release.version&&<p className="release-note">Vérification quotidienne des versions planifiée.</p>}
      </div>
    </section>{selectedAgent&&<><AgentUsers agent={agent.agent}/><AgentMcpConfigurations agent={agent.agent}/><section className="agent-card"><h2 className="agent-block-heading">Configuration Générale</h2><div className="agent-card-content"/></section><section className="agent-card"><h2 className="agent-block-heading">Configuration Plugins</h2><div className="agent-card-content"/></section></>}</div>
  })}</div>{administration&&<div className="agent-administration-grid"><AgentReminders/><CompletionCatalog/></div>}</section>
  if(administration)return overview
  return <div className="administration-layout">
    <aside className="administration-sidebar"><h2>Agents</h2>
      <nav aria-label="Liste des agents">{status.data.agents.map(agent=><Link to={'/agents/'+paths[agent.id]}
        key={agent.id} className={selectedAgent===agent.id?'selected':''}
        aria-current={selectedAgent===agent.id?'page':undefined}>{agent.label}</Link>)}</nav>
    </aside>
    <div className="administration-content"><AgentNavigation/>{catalog?<AgentCatalog page={catalog}/>:overview}</div>
  </div>
}
