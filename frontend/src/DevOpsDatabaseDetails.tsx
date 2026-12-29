import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {useState,type CSSProperties,type FormEvent,type ReactNode} from 'react'
import {api} from './api'
import {Dialog} from './DevOpsAptPackages'

type Endpoint={server:string;port:number}
export type Instance={id:string;major:string;name:string;directory:string;status:string;protected:boolean;
  settings:Endpoint|null;observed:Endpoint|null}
type Database={name:string;size:number|null;paths:string[];users:string[];template:boolean}
type DatabaseList={admin:boolean;instance:Instance;databases:Database[]}
type Role={identifier:string;protected:boolean;effective:string[];direct:string[]}
type Roles={roles:Role[]}
const privileges=['CONNECT','CREATE','TEMPORARY'] as const
const labels={CONNECT:'Connexion',CREATE:'Création de schémas',TEMPORARY:'Objets temporaires'}
const number=new Intl.NumberFormat('fr-FR',{maximumFractionDigits:1})
export const instancesEndpoint='devops/database-instances'
const legacyMajorRoute=/^postgresql-[0-9]+(?:\.[0-9]+)?$/

export function useDatabaseInstances(){
  return useQuery({
    queryKey:[instancesEndpoint],queryFn:()=>api<Instance[]>(instancesEndpoint),refetchInterval:15000,
  })
}

export function DatabaseInstanceLink({instance,instances,distinguishHomonyms=false,className,style}:{
  instance:Instance;instances:Instance[];distinguishHomonyms?:boolean;className?:string;style?:CSSProperties
}){
  const homonym=instances.some(other=>other.name===instance.name&&other.major!==instance.major)
  const label=distinguishHomonyms&&homonym?instance.name+' · PostgreSQL '+instance.major:instance.name
  return homonym||legacyMajorRoute.test(instance.name)
    ?<Link to="/devops/database/$instance/$major"
      params={{instance:instance.name,major:instance.major}} activeOptions={{exact:true}} className={className} style={style}>{label}</Link>
    :<Link to="/devops/database/$instance"
      params={{instance:instance.name}} activeOptions={{exact:true}} className={className} style={style}>{label}</Link>
}

function instanceUrl(major:string,name:string){
  return instancesEndpoint+'/'+encodeURIComponent(major)+'/'+encodeURIComponent(name)
}

function diagnostic(error:unknown){
  const messages:Record<string,string>={
    'database-instance-port-occupied':'Ce port est déjà utilisé sur l’hôte.',
    'database-instance-port-invalid':'Le port doit être compris entre 1 et 65535.',
    'database-instance-server-invalid':'Saisissez une adresse IP locale valide.',
    'database-instance-server-unavailable':'Cette adresse ne peut pas être utilisée sur l’hôte.',
    'database-instance-settings-changed':'Les réglages ont changé. Rouvrez l’éditeur.',
    'database-instance-protected':'Le cluster utilisé par CAB est en lecture seule.',
    'database-instance-switch-restored':'La bascule a échoué. Les réglages précédents ont été rétablis.',
    'database-instance-restore-unverified':'La restauration des réglages n’a pas pu être confirmée.',
    'database-instance-offline':'Le cluster est arrêté.',
    'database-instance-ambiguous':'Plusieurs clusters correspondent à cette adresse. Sélectionnez-en un dans Instances.',
    'database-instance-not-found':'Cette instance est introuvable.',
    'database-instance-role-protected':'Ce rôle PostgreSQL est protégé.',
    'database-instance-role-invalid':'Saisissez un identifiant PostgreSQL valide (63 octets maximum).',
    'database-instance-password-invalid':'Le nouveau mot de passe est invalide.',
  }
  const code=error instanceof Error?error.message:''
  return messages[code]??'L’opération PostgreSQL n’a pas pu être vérifiée.'
}

export function DatabaseField({label,children}:{label:string;children:ReactNode}){
  return <div style={{gridTemplateColumns:'min(14ch,38%) minmax(0,1fr)'}}>
    <dt>{label}</dt><dd style={{minInlineSize:0,overflowWrap:'anywhere'}}>{children}</dd>
  </div>
}

export function DatabaseEditButton({label,disabled=false,open}:{
  label:string;disabled?:boolean;open:()=>void
}){
  return <button type="button" className="forge-edit" aria-label={label} title={label}
    disabled={disabled} onClick={open}>
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path d="M4 20l4-.8L19 8.2 15.8 5 4.8 16zM14.8 6l3.2 3.2M3 21h18"/>
    </svg>
  </button>
}

export function InstanceEditor({instance,close}:{instance:Instance;close:()=>void}){
  const initial=instance.settings
  const [server,setServer]=useState(initial?.server??'')
  const [port,setPort]=useState(String(initial?.port??''))
  const client=useQueryClient()
  const mutation=useMutation({
    mutationFn:()=>api(instanceUrl(instance.major,instance.name)+'/settings',{
      server,port:Number(port),expected_server:initial?.server,expected_port:initial?.port,
    }),
    onSuccess:async()=>{
      await client.invalidateQueries({queryKey:[instancesEndpoint]})
      close()
    },
  })
  function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(initial&&!mutation.isPending) mutation.mutate()
  }
  return <Dialog title={'Éditer l’instance '+instance.name} close={close} saving={mutation.isPending}>
    <form onSubmit={submit}>
      <label>Serveur<input required value={server} disabled={mutation.isPending}
        onChange={event=>setServer(event.target.value)}/></label>
      <label>Port<input required type="number" min={1} max={65535} value={port} disabled={mutation.isPending}
        onChange={event=>setPort(event.target.value)}/></label>
      {mutation.isError&&<p role="alert">{diagnostic(mutation.error)}</p>}
      <button type="submit" disabled={!initial||mutation.isPending}>Enregistrer</button>
    </form>
  </Dialog>
}

function size(value:number|null){
  if(value===null) return 'Indisponible'
  const units=['o','Kio','Mio','Gio','Tio']
  const unit=Math.min(units.length-1,Math.floor(Math.log(Math.max(1,value))/Math.log(1024)))
  return number.format(value/1024**unit)+' '+units[unit]
}

function DatabaseRights({base,database,close,refresh}:{
  base:string;database:string;close:()=>void;refresh:()=>Promise<void>
}){
  const path=base+'/roles?database='+encodeURIComponent(database)
  const client=useQueryClient()
  const query=useQuery({queryKey:[path],queryFn:()=>api<Roles>(path)})
  const mutation=useMutation({
    mutationFn:(input:{role:string;privilege:string;grant:boolean})=>
      api<Roles>(base+'/privileges',{database,...input}),
    onSuccess:async result=>{
      client.setQueryData([path],result)
      await refresh()
    },
  })
  return <Dialog title={'Droits · '+database} close={close} saving={mutation.isPending}>
    {query.isPending&&<p role="status">Lecture des droits…</p>}
    {query.isError&&<p role="alert">{diagnostic(query.error)}</p>}
    {mutation.isError&&<p role="alert">{diagnostic(mutation.error)}</p>}
    {query.data&&<table>
      <thead><tr><th>Utilisateur</th>{privileges.map(privilege=><th key={privilege}>{labels[privilege]}</th>)}</tr></thead>
      <tbody>{query.data.roles.map(role=><tr key={role.identifier}>
        <th scope="row">{role.identifier}</th>
        {privileges.map(privilege=>{
          const direct=role.direct.includes(privilege)
          const effective=role.effective.includes(privilege)
          return <td key={privilege}>
            <label>
              <input type="checkbox" checked={direct} disabled={role.protected||mutation.isPending}
                aria-label={role.identifier+' · '+labels[privilege]+' directe'}
                onChange={event=>mutation.mutate({role:role.identifier,privilege,grant:event.target.checked})}/>
              {direct?'Direct':effective?'Effectif via un autre droit':'Absent'}
            </label>
          </td>
        })}
      </tr>)}</tbody>
    </table>}
  </Dialog>
}

function RoleEditor({base,role,close,refresh}:{
  base:string;role:string;close:()=>void;refresh:()=>Promise<void>
}){
  const [identifier,setIdentifier]=useState(role)
  const [password,setPassword]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(busy) return
    setBusy(true)
    setError('')
    try{
      await api(base+'/role',{role,identifier,password:password||null})
      setPassword('')
      await refresh()
      close()
    }catch(reason){
      setError(diagnostic(reason))
    }finally{
      setBusy(false)
    }
  }
  return <Dialog title={'Utilisateur · '+role} close={close} saving={busy}>
    <form onSubmit={submit}>
      <p>Identifiant actuel <strong>{role}</strong></p>
      <p>Les modifications s’appliquent à ce rôle sur toutes les bases de l’instance.</p>
      <label>Identifiant<input required value={identifier} disabled={busy}
        onChange={event=>setIdentifier(event.target.value)}/></label>
      <label>Nouveau mot de passe<input type="password" autoComplete="new-password" value={password}
        disabled={busy} onChange={event=>setPassword(event.target.value)}/></label>
      {error&&<p role="alert">{error}</p>}
      <button type="submit" disabled={busy||identifier===role&&!password}>Enregistrer</button>
    </form>
  </Dialog>
}

export function DevOpsDatabaseDetails({instance,major}:{instance:string;major?:string}){
  const inventory=useDatabaseInstances()
  const legacy=!major&&legacyMajorRoute.test(instance)
  const matches=legacy?[]:(inventory.data??[]).filter(row=>row.name===instance&&(!major||row.major===major))
  const selected=matches.length===1?matches[0]:undefined
  if(legacy) return <p role="alert">Instance PostgreSQL introuvable.</p>
  if(inventory.isPending) return <p role="status">Lecture des instances PostgreSQL…</p>
  if(inventory.isError) return <p role="alert">{diagnostic(inventory.error)}</p>
  if(!selected) return <p role="alert">Instance PostgreSQL introuvable.</p>
  return <DatabaseDetails key={selected.id} instance={selected}/>
}

function DatabaseDetails({instance}:{instance:Instance}){
  const {major,name}=instance
  const client=useQueryClient()
  const path=instancesEndpoint+'/'+encodeURIComponent(major)+'?cluster='+encodeURIComponent(name)
  const query=useQuery({queryKey:[path],queryFn:()=>api<DatabaseList>(path),retry:false,networkMode:'always'})
  const [dialog,setDialog]=useState<{database:string;role?:string}|null>(null)
  if(query.isPending) return <p role="status">Lecture des bases de données…</p>
  if(query.isError||!query.data) return <p role="alert">{diagnostic(query.error)}</p>
  const data=query.data
  const protectedInstance=instance.protected||data.instance.protected
  const base=instanceUrl(major,data.instance.name)
  const close=()=>setDialog(null)
  const refresh=()=>client.invalidateQueries({queryKey:[path]})
  return <>
    <p><Link to="/devops/database">Instances</Link> · PostgreSQL {major} · {data.instance.name}{protectedInstance&&' · Instance protégée'}</p>
    <div className="agent-administration-grid">
      {data.databases.map(database=><article key={database.name} className="agent-card forge-card devops-system-card">
        <div className="forge-heading">
          <h2>{database.name}</h2>
          {!protectedInstance&&<DatabaseEditButton label={'Éditer les droits de '+database.name}
            disabled={!data.admin||database.template} open={()=>setDialog({database:database.name})}/>}
        </div>
        <div className="forge-card-content"><dl className="project-configuration-values">
          <DatabaseField label="Utilisateur(s)">{database.users.length?database.users.map(role=>
            <div key={role}>{protectedInstance?role:<button type="button" className="text-button"
              onClick={()=>setDialog({database:database.name,role})}>{role}</button>}</div>):'—'}</DatabaseField>
          <DatabaseField label="Donnée">{database.paths.length?database.paths.map(pathname=>
            <div key={pathname}><code>{pathname}</code></div>):'Indisponible'}</DatabaseField>
          <DatabaseField label="Taille">{size(database.size)}</DatabaseField>
        </dl></div>
      </article>)}
    </div>
    {!protectedInstance&&dialog&&(dialog.role
      ?<RoleEditor key={dialog.role} base={base} role={dialog.role} close={close} refresh={refresh}/>
      :<DatabaseRights key={dialog.database} base={base} database={dialog.database} close={close} refresh={refresh}/>)}
  </>
}
