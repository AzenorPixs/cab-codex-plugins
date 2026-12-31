import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {Link} from '@tanstack/react-router'
import {useState,type CSSProperties,type FormEvent,type ReactNode} from 'react'
import {api,ApiError} from './api'
import {Dialog} from './DevOpsAptPackages'

type Endpoint={server:string;port:number}
export type Instance={id:string;major:string;name:string;directory:string;status:string;protected:boolean;
  settings:Endpoint|null;observed:Endpoint|null}
type DeletionProtection='cab'|'postgresql'|'manual'
type Database={name:string;oid:number;size:number|null;paths:string[];users:string[];template:boolean;devops:boolean;
  settings_editable:boolean;deletion_protection:DeletionProtection|null}
type DatabaseList={admin:boolean;instance:Instance;databases:Database[]}
type Role={identifier:string;protected:boolean;effective:string[];direct:string[]}
type Roles={owner:string;roles:Role[]}
const privileges=['CONNECT','CREATE','TEMPORARY'] as const
const labels={CONNECT:'Connexion',CREATE:'Création de schémas',TEMPORARY:'Objets temporaires'}
const deletionProtectionLabels={
  cab:'Cette base est utilisée par CAB.',
  postgresql:'Cette base sert au fonctionnement de PostgreSQL.',
  manual:'Le drapeau Protégé est activé pour cette base.',
}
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

export function instanceUrl(major:string,name:string){
  return instancesEndpoint+'/'+encodeURIComponent(major)+'/'+encodeURIComponent(name)
}

export function diagnostic(error:unknown){
  const messages:Record<string,string>={
    'database-instance-port-occupied':'Ce port est déjà utilisé sur l’hôte.',
    'database-instance-port-invalid':'Le port doit être compris entre 1 et 65535.',
    'database-instance-name-invalid':'Saisissez un nom de cluster valide, sans espace ni tiret.',
    'database-instance-name-exists':'Un cluster de cette majeure porte déjà ce nom.',
    'database-instance-no-available-port':'Aucun port libre à partir de 5432.',
    'database-instance-service-unverified':'L’état du service PostgreSQL n’a pas pu être confirmé.',
    'database-instance-server-invalid':'Saisissez une adresse IP locale valide.',
    'database-instance-server-unavailable':'Cette adresse ne peut pas être utilisée sur l’hôte.',
    'database-instance-settings-changed':'Les réglages ont changé. Rouvrez l’éditeur.',
    'database-instance-protected':'Le cluster utilisé par CAB est en lecture seule.',
    'database-instance-switch-restored':'La bascule a échoué. Les réglages précédents ont été rétablis.',
    'database-instance-restore-unverified':'La restauration des réglages n’a pas pu être confirmée.',
    'database-instance-offline':'Le cluster est arrêté.',
    'database-instance-ambiguous':'Plusieurs clusters correspondent à cette adresse. Sélectionnez-en un dans Instances.',
    'database-instance-not-found':'Cette instance est introuvable.',
    'database-instance-database-protected':'Cette base PostgreSQL est protégée.',
    'database-instance-database-changed':'La base a changé depuis l’ouverture de la fiche. Actualisez le tableau.',
    'database-instance-database-not-found':'Cette base est introuvable.',
    'database-instance-drop-refused':'PostgreSQL a refusé la suppression. Vérifiez les connexions et le résultat avant de réessayer.',
    'database-instance-cab-privilege-protected':'Ce droit est nécessaire au compte PostgreSQL de CAB.',
    'database-instance-role-protected':'Ce rôle PostgreSQL est protégé.',
    'database-instance-role-invalid':'Saisissez un identifiant PostgreSQL valide (63 octets maximum).',
    'database-instance-password-invalid':'Le nouveau mot de passe est invalide.',
    'database-instance-database-manually-protected':'Le drapeau Protégé empêche la suppression de cette base.',
    'database-instance-owner-changed':'Le propriétaire a changé. Rouvrez l’éditeur pour le vérifier.',
    'database-instance-owner-unverified':'Le transfert de propriété n’a pas pu être confirmé. Actualisez le tableau.',
    'database-instance-role-not-found':'Ce rôle de connexion est introuvable.',
    'database-instance-password-storage-unavailable':'Le chiffrement du mot de passe est indisponible.',
    'database-instance-database-invalid':'Saisissez un nom PostgreSQL valide (63 octets maximum).',
    'database-instance-database-exists':'Une base porte déjà ce nom sur cette instance.',
    'database-instance-role-exists':'Un rôle porte déjà cet identifiant sur cette instance.',
    'database-instance-create-failed':'PostgreSQL a refusé la création.',
    'database-instance-create-unverified':'La création n’a pas pu être confirmée. Actualisez le tableau avant de réessayer.',
  }
  const code=error instanceof ApiError?error.code:error instanceof Error?error.message:''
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

type InstanceSources={
  options:{id:string;label:string}[];current:string;disabled:boolean;select:(id:string)=>void
}

export function InstanceEditor({instance,close,sources}:{
  instance:Instance;close:()=>void;sources?:InstanceSources
}){
  const initial=instance.settings??(instance.protected?instance.observed:null)
  const [server,setServer]=useState(initial?.server??'')
  const [port,setPort]=useState(String(initial?.port??''))
  const [source,setSource]=useState(sources?.current??'')
  const changeSource=Boolean(sources&&!sources.disabled&&source&&source!==sources.current)
  const changeSettings=Boolean(initial&&(initial.server!==server||initial.port!==Number(port)))
  const client=useQueryClient()
  function finish(){
    if(changeSource&&sources) sources.select(source)
    else close()
  }
  const mutation=useMutation({
    mutationFn:()=>api(instanceUrl(instance.major,instance.name)+'/settings',{
      server,port:Number(port),expected_server:initial?.server,expected_port:initial?.port,
    }),
    onSuccess:async()=>{
      await client.invalidateQueries({queryKey:[instancesEndpoint]})
      finish()
    },
  })
  const canSave=!instance.protected&&!mutation.isPending&&(changeSettings||changeSource)
  function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(!canSave)return
    if(changeSettings)mutation.mutate()
    else finish()
  }
  return <Dialog title={'Éditer l’instance '+instance.name} close={close} saving={mutation.isPending}>
    <form onSubmit={submit}>
      <label>Serveur<input required value={server} readOnly={instance.protected} disabled={mutation.isPending}
        onChange={event=>setServer(event.target.value)}/></label>
      <label>Port<input required type="number" min={1} max={65535} value={port}
        readOnly={instance.protected} disabled={mutation.isPending}
        onChange={event=>setPort(event.target.value)}/></label>
      {sources&&<label>Source<select value={source} disabled={sources.disabled||mutation.isPending}
        onChange={event=>setSource(event.target.value)}>
        {!sources.current&&<option value="">Provenance indéterminée</option>}
        {sources.options.map(option=><option key={option.id} value={option.id}>{option.label}</option>)}
      </select></label>}
      {mutation.isError&&<p role="alert">{diagnostic(mutation.error)}</p>}
      <button type="submit" disabled={!canSave}>Enregistrer</button>
    </form>
  </Dialog>
}

function size(value:number|null){
  if(value===null) return 'Indisponible'
  const units=['o','Kio','Mio','Gio','Tio']
  const unit=Math.min(units.length-1,Math.floor(Math.log(Math.max(1,value))/Math.log(1024)))
  return number.format(value/1024**unit)+' '+units[unit]
}

function DatabaseEditor({base,database,close,refresh,editRole,allowRoleEdit}:{
  base:string;database:Database;close:()=>void;refresh:()=>Promise<void>;editRole:(role:string)=>void
  allowRoleEdit:boolean
}){
  const path=base+'/roles?database='+encodeURIComponent(database.name)
  const [enabled,setEnabled]=useState(database.devops)
  const [protectedFromDeletion,setProtectedFromDeletion]=useState(database.deletion_protection==='manual')
  const [nextOwner,setNextOwner]=useState('')
  const client=useQueryClient()
  const query=useQuery({queryKey:[path],queryFn:()=>api<Roles>(path)})
  const mutation=useMutation({
    mutationFn:(input:{role:string;privilege:string;grant:boolean})=>
      api<Roles>(base+'/privileges',{database:database.name,...input}),
    onSuccess:async result=>{
      client.setQueryData([path],result)
      await refresh()
    },
  })
  const flag=useMutation({
    mutationFn:(input:{key:'devops'|'protection';enabled:boolean})=>
      api(base+'/'+input.key,{database:database.name,oid:database.oid,enabled:input.enabled}),
    onSuccess:refresh,
  })
  const ownership=useMutation({
    mutationFn:(input:{owner:string;expected_owner:string})=>
      api(base+'/owner',{database:database.name,oid:database.oid,...input}),
    onSuccess:async()=>{
      await Promise.all([client.invalidateQueries({queryKey:[path]}),refresh()])
      setNextOwner('')
    },
  })
  const saving=mutation.isPending||flag.isPending||ownership.isPending
  const owner=query.data?.owner
  const canChangeOwner=Boolean(owner&&nextOwner&&owner!==nextOwner)
  const currentProtection=database.deletion_protection==='manual'
  return <Dialog title={'Éditer la base '+database.name} close={close} saving={saving}>
    {owner&&!database.settings_editable&&<p>Propriétaire <strong>{owner}</strong></p>}
    {database.settings_editable&&<>
      {owner&&<form onSubmit={event=>{
        event.preventDefault()
        if(!saving&&canChangeOwner) ownership.mutate({owner:nextOwner,expected_owner:owner})
      }}>
        <label>Propriétaire
          <select value={nextOwner||owner} disabled={saving} onChange={event=>setNextOwner(event.target.value)}>
            {!query.data?.roles.some(role=>role.identifier===owner)&&<option value={owner}>{owner}</option>}
            {query.data?.roles.map(role=><option key={role.identifier} value={role.identifier}>{role.identifier}</option>)}
          </select>
        </label>
        {ownership.isError&&<p role="alert">{diagnostic(ownership.error)}</p>}
        <button type="submit" disabled={saving||!canChangeOwner}>Changer le propriétaire</button>
      </form>}
      <form onSubmit={event=>{
        event.preventDefault()
        if(!saving&&enabled!==database.devops) flag.mutate({key:'devops',enabled})
      }}>
        <label className="historical-consent">
          <input type="checkbox" checked={enabled} disabled={saving}
            onChange={event=>setEnabled(event.target.checked)}/>
          Utilisable pour les tests DevOps
        </label>
        {flag.isError&&flag.variables?.key==='devops'&&<p role="alert">{diagnostic(flag.error)}</p>}
        <button type="submit" disabled={saving||enabled===database.devops}>Enregistrer le drapeau Devops</button>
      </form>
      <form onSubmit={event=>{
        event.preventDefault()
        if(!saving&&protectedFromDeletion!==currentProtection) flag.mutate({key:'protection',enabled:protectedFromDeletion})
      }}>
        <label className="historical-consent">
          <input type="checkbox" checked={protectedFromDeletion} disabled={saving}
            onChange={event=>setProtectedFromDeletion(event.target.checked)}/>
          Protégé
        </label>
        {flag.isError&&flag.variables?.key==='protection'&&<p role="alert">{diagnostic(flag.error)}</p>}
        <button type="submit" disabled={saving||protectedFromDeletion===currentProtection}>Enregistrer la protection</button>
      </form>
    </>}
    <h3>Utilisateurs et droits</h3>
    {query.isPending&&<p role="status">Lecture des droits…</p>}
    {query.isError&&<p role="alert">{diagnostic(query.error)}</p>}
    {mutation.isError&&<p role="alert">{diagnostic(mutation.error)}</p>}
    {query.data&&<table>
      <thead><tr><th>Utilisateur</th>{privileges.map(privilege=><th key={privilege}>{labels[privilege]}</th>)}</tr></thead>
      <tbody>{query.data.roles.map(role=><tr key={role.identifier}>
        <th scope="row">{role.protected||!allowRoleEdit?role.identifier:<button type="button" className="text-button"
          disabled={saving} onClick={()=>editRole(role.identifier)}>{role.identifier}</button>}</th>
        {privileges.map(privilege=>{
          const direct=role.direct.includes(privilege)
          const effective=role.effective.includes(privilege)
          return <td key={privilege}>
            <label>
              <input type="checkbox" checked={direct} disabled={role.protected||saving}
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

function DatabaseDeletion({base,instance,database,close,refresh}:{
  base:string;instance:Instance;database:Database;close:()=>void;refresh:()=>Promise<void>
}){
  const deletion=useMutation({
    mutationFn:()=>api(base+'/delete',{database:database.name,oid:database.oid,confirmed:true}),
    onSuccess:async()=>{
      await refresh()
      close()
    },
  })
  if(database.deletion_protection) return <Dialog title={'Base protégée · '+database.name} close={close}>
    <p>{deletionProtectionLabels[database.deletion_protection]} La suppression est impossible.</p>
  </Dialog>
  return <Dialog title={'Supprimer la base '+database.name} close={close} closeLabel="Annuler" saving={deletion.isPending}>
    <p>La base <strong>{database.name}</strong> de l’instance <strong>{instance.name} · PostgreSQL {instance.major}</strong> sera définitivement supprimée.</p>
    {deletion.isError&&<p role="alert">{diagnostic(deletion.error)}</p>}
    <button type="button" className="danger" disabled={deletion.isPending}
      onClick={()=>deletion.mutate()}>Supprimer définitivement</button>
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

const passwordFamilies=[
  'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
  'abcdefghijklmnopqrstuvwxyz',
  '0123456789',
  '!@#$%&*+-=?_',
]

function randomIndex(max:number){
  const sample=new Uint32Array(1)
  const limit=2**32-2**32%max
  do { crypto.getRandomValues(sample) } while (sample[0]>=limit)
  return sample[0]%max
}

function generateDatabasePassword(){
  const all=passwordFamilies.join('')
  const password=passwordFamilies.map(family=>family[randomIndex(family.length)])
  while(password.length<22) password.push(all[randomIndex(all.length)])
  for(let index=password.length-1;index>0;index--){
    const swap=randomIndex(index+1)
    const character=password[index]
    password[index]=password[swap]
    password[swap]=character
  }
  return password.join('')
}

function DatabaseCreation({base,instance,close,refresh}:{
  base:string;instance:Instance;close:()=>void;refresh:()=>Promise<void>
}){
  const [database,setDatabase]=useState('')
  const [identifier,setIdentifier]=useState('')
  const [password,setPassword]=useState('')
  const [visible,setVisible]=useState(false)
  const [devops,setDevops]=useState(false)
  const [protectDeletion,setProtectDeletion]=useState(false)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(busy||!database.trim()||!identifier.trim()||!password) return
    setBusy(true)
    setError('')
    try{
      await api(base+'/create',{database,identifier,password,devops,protect_deletion:protectDeletion})
      setPassword('')
      await refresh()
      close()
    }catch(reason){
      setError(diagnostic(reason))
    }finally{
      setBusy(false)
    }
  }
  const visibilityLabel=visible?'Masquer le mot de passe':'Afficher le mot de passe'
  return <Dialog title="Ajouter une base de données" close={close} closeLabel="Annuler" saving={busy}>
    <p>Instance <strong>{instance.name} · PostgreSQL {instance.major}</strong></p>
    <form onSubmit={submit}>
      <label>Nom de la base de données
        <input required maxLength={63} value={database} disabled={busy}
          onChange={event=>setDatabase(event.target.value)}/>
      </label>
      <label>Identifiant de l’utilisateur
        <input required maxLength={63} value={identifier} disabled={busy} autoComplete="off"
          onChange={event=>setIdentifier(event.target.value)}/>
      </label>
      <fieldset disabled>
        <legend>Droits du propriétaire</legend>
        {privileges.map(privilege=><label key={privilege} className="historical-consent">
          <input type="checkbox" checked readOnly/>
          {labels[privilege]}
        </label>)}
      </fieldset>
      <label htmlFor="database-creation-password">Mot de passe de l’utilisateur</label>
      <div style={{display:'flex',gap:'.4rem',alignItems:'center'}}>
        <input id="database-creation-password" style={{minWidth:0,flex:1}}
          required maxLength={1024} type={visible?'text':'password'} autoComplete="new-password"
          value={password} disabled={busy} onChange={event=>setPassword(event.target.value)}/>
        <button type="button" className="forge-edit" aria-label={visibilityLabel} title={visibilityLabel}
          disabled={busy} onClick={()=>setVisible(!visible)}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
            <path d="M2 12s4-6 10-6 10 6 10 6-4 6-10 6-10-6-10-6Z"/>
            <circle cx="12" cy="12" r="2.5"/>
            {visible&&<path d="M4 20 20 4"/>}
          </svg>
        </button>
        <button type="button" className="secondary-button" disabled={busy}
          onClick={()=>setPassword(generateDatabasePassword())}>Générer</button>
      </div>
      <label className="historical-consent">
        <input type="checkbox" checked={devops} disabled={busy}
          onChange={event=>setDevops(event.target.checked)}/>
        Devops
      </label>
      <label className="historical-consent">
        <input type="checkbox" checked={protectDeletion} disabled={busy}
          onChange={event=>setProtectDeletion(event.target.checked)}/>
        Protégé
      </label>
      {error&&<p role="alert">{error}</p>}
      <button type="submit" disabled={busy||!database.trim()||!identifier.trim()||!password}>Créer</button>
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
  const [dialog,setDialog]=useState<{oid:number;delete?:boolean;role?:string;fromEditor?:boolean}|null>(null)
  const [creating,setCreating]=useState(false)
  if(query.isPending) return <p role="status">Lecture des bases de données…</p>
  if(query.isError||!query.data) return <p role="alert">{diagnostic(query.error)}</p>
  const data=query.data
  const protectedInstance=instance.protected||data.instance.protected
  const base=instanceUrl(major,data.instance.name)
  const close=()=>setDialog(null)
  const refresh=()=>client.invalidateQueries({queryKey:[path]})
  const selected=data.databases.find(database=>database.oid===dialog?.oid)
  const columns=['Nom','Utilisateur(s)','Chemin','Taille','Devops','Actions']
  return <>
    <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',flexWrap:'wrap',gap:'.6rem'}}>
      <p><Link to="/devops/database">Instances</Link> · PostgreSQL {major} · {data.instance.name}{protectedInstance&&' · Instance protégée'}</p>
      {data.admin&&<button type="button" style={{marginInlineStart:'auto'}} onClick={()=>setCreating(true)}>
        Ajouter une base de données
      </button>}
    </div>
    {data.admin&&creating&&<DatabaseCreation base={base} instance={data.instance}
      close={()=>setCreating(false)} refresh={refresh}/>}
    <div className="table-wrap">
      <table className="monitor-table" aria-label="Bases de données">
        <thead><tr>{columns.map(column=><th key={column} scope="col">{column}</th>)}</tr></thead>
        <tbody>
          {data.databases.map(database=>{
            const protectedDatabase=Boolean(database.deletion_protection)
            const deleteLabel='Supprimer la base '+database.name+(protectedDatabase?' · Base protégée':'')
            return <tr key={database.oid}>
              <td data-label="Nom"><strong>{database.name}</strong></td>
              <td data-label="Utilisateur(s)">{database.users.length?database.users.map(role=>
                <div key={role}>{protectedInstance||!data.admin?role:<button type="button" className="text-button"
                  onClick={()=>setDialog({oid:database.oid,role})}>{role}</button>}</div>):'—'}</td>
              <td data-label="Chemin">{database.paths.length?database.paths.map(pathname=>
                <div key={pathname}><code style={{overflowWrap:'anywhere'}}>{pathname}</code></div>):'Indisponible'}</td>
              <td data-label="Taille">{size(database.size)}</td>
              <td data-label="Devops">
                {database.devops?<span role="img" aria-label="Utilisable pour les tests DevOps"
                  style={{color:'var(--success,#258552)',fontWeight:700}}>✓</span>:
                  <span role="img" aria-label="Indisponible pour les tests DevOps"
                    style={{color:'#fff',background:'#48555b',borderRadius:4,padding:'0 .22em'}}>—</span>}
              </td>
              <td data-label="Actions"><div className="session-actions">
                <DatabaseEditButton label={'Éditer la base '+database.name}
                  disabled={!data.admin} open={()=>setDialog({oid:database.oid})}/>
                <button type="button" className="forge-edit" aria-label={deleteLabel} title={deleteLabel}
                  style={protectedDatabase?{color:'var(--muted)'}:undefined}
                  disabled={!data.admin} onClick={()=>setDialog({oid:database.oid,delete:true})}>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
                    <path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/>
                  </svg>
                </button>
              </div></td>
            </tr>
          })}
          {!data.databases.length&&<tr><td className="empty" colSpan={columns.length}>Aucune base de données.</td></tr>}
        </tbody>
      </table>
    </div>
    {data.admin&&dialog&&selected&&(dialog.role
      ?!protectedInstance&&<RoleEditor key={dialog.role} base={base} role={dialog.role} refresh={refresh}
        close={dialog.fromEditor?()=>setDialog({oid:selected.oid}):close}/>
      :dialog.delete
        ?<DatabaseDeletion key={selected.oid} base={base} instance={data.instance}
          database={selected} close={close} refresh={refresh}/>
        :<DatabaseEditor key={selected.oid} base={base} database={selected} close={close} refresh={refresh}
          allowRoleEdit={!protectedInstance} editRole={role=>setDialog({oid:selected.oid,role,fromEditor:true})}/>)}
  </>
}
