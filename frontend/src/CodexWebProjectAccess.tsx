import {useState} from 'react'
import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {api} from './api'

const endpoint = 'administration/codex-project-access'
const queryKey = ['codex-web-project-access']
type Association = {
  id: number
  web_account_id: string
  profile_id: string
  state: 'PENDING' | 'CONFIRMED' | 'ACTIVE' | 'REVOKED'
  expires_at: string | null
}
type Project = {id: string; label: string; web_account_id: string | null; reason: string}
type AccessView = {web_accounts: string[]; profiles: string[]; registered_profiles: string[]; associations: Association[]; projects: Project[]}
type Confirmation = {id: number; confirmation: string}
const labels: Record<Association['state'], string> = {
  PENDING: 'Attente du profil', CONFIRMED: 'Profil confirmé', ACTIVE: 'Active', REVOKED: 'Révoquée',
}

export function CodexWebProjectAccess() {
  const client = useQueryClient()
  const access = useQuery({queryKey, queryFn: () => api<AccessView>(endpoint), refetchInterval: 3000})
  const [webAccount,setWebAccount] = useState('')
  const [profile,setProfile] = useState('')
  const [confirmation,setConfirmation] = useState<Confirmation>()
  const create = useMutation({
    mutationFn: () => api<Confirmation>(endpoint + '/associations', {web_account_id:webAccount, profile_id:profile}),
    onSuccess: result => {setConfirmation(result); void client.invalidateQueries({queryKey})},
  })
  const manage = useMutation({
    mutationFn: ({id,operation}: {id: number; operation: 'activate' | 'revoke'}) =>
      api(endpoint + '/associations/' + id + '/' + operation, {}),
    onSuccess: (_, {id}) => {
      setConfirmation(previous => previous?.id === id ? undefined : previous)
      void client.invalidateQueries({queryKey})
    },
  })
  const data = access.data
  return <section aria-labelledby="codex-project-access-title">
    <h2 id="codex-project-access-title">Associations Web–Codex</h2>
    {!data && <p role={access.isError ? 'alert' : 'status'}>{access.isError ? 'Associations indisponibles.' : 'Chargement des associations…'}</p>}
    {data && <>
      <form className="settings-form" onSubmit={event => {event.preventDefault(); create.mutate()}}>
        <label>Compte Web<AccountList accounts={data.web_accounts} selected={webAccount} select={setWebAccount}/></label>
        <label>Profil Codex<AccountList accounts={data.profiles} selected={profile} select={setProfile}/></label>
        <button disabled={!webAccount || !profile || create.isPending} type="submit">Demander la confirmation</button>
      </form>
      {confirmation && data.associations.some(link => link.id === confirmation.id && link.state === 'PENDING') && <div>
        <p>Exécuter depuis le profil Codex sélectionné. La demande expire au bout de 15 minutes.</p>
        <pre><code>{`printf '%s\\n' '${JSON.stringify({confirmation:confirmation.confirmation})}' | cab call codex.web_association.confirm`}</code></pre>
      </div>}
      {(create.error || manage.error) && <p role="alert">{(create.error || manage.error)?.message}</p>}
      {data.associations.length > 0 && <table>
        <thead><tr><th>Compte Web</th><th>Profil Codex</th><th>État</th><th>Actions</th></tr></thead>
        <tbody>{data.associations.map(link => {
          const expired = ['PENDING','CONFIRMED'].includes(link.state) && link.expires_at && Date.parse(link.expires_at) <= Date.now()
          return <tr key={link.id}>
            <td>{link.web_account_id}</td><td>{link.profile_id}</td><td>{expired ? 'Expirée' : labels[link.state]}</td>
            <td>
              {link.state === 'CONFIRMED' && !expired && <button type="button" disabled={manage.isPending}
                onClick={() => manage.mutate({id:link.id,operation:'activate'})}>Activer</button>}
              {link.state !== 'REVOKED' && <button type="button" disabled={manage.isPending}
                onClick={() => manage.mutate({id:link.id,operation:'revoke'})}>Révoquer</button>}
            </td>
          </tr>
        })}</tbody>
      </table>}
      <h3>Projets à résoudre</h3>
      {data.projects.length === 0 && <p>Aucun projet en attente.</p>}
      {data.projects.map(project => <HistoricalProject key={project.id} project={project} accounts={data.web_accounts} profiles={data.registered_profiles}/>)}
    </>}
  </section>
}

function AccountList({accounts,selected,select}: {accounts: string[]; selected: string; select: (account: string) => void}) {
  return <select required value={selected} onChange={event => select(event.target.value)}>
    <option value="">Sélectionner</option>
    {accounts.map(account => <option key={account} value={account}>{account}</option>)}
  </select>
}

function HistoricalProject({project,accounts,profiles}: {project: Project; accounts: string[]; profiles: string[]}) {
  const client = useQueryClient()
  const [account,setAccount] = useState('')
  const [evidence,setEvidence] = useState('')
  const [verified,setVerified] = useState(false)
  const [revokedProfiles,setRevokedProfiles] = useState<string[]>([])
  const resolve = useMutation({
    mutationFn: () => api(endpoint + '/projects/' + encodeURIComponent(project.id) + '/creator',
      {web_account_id:account, evidence, revocations_verified:verified, revoked_profile_ids:revokedProfiles}),
    onSuccess: () => {void client.invalidateQueries({queryKey})},
  })
  if (project.reason === 'association-missing') {
    return <p><strong>{project.label}</strong> — aucune association vérifiée pour {project.web_account_id}.</p>
  }
  return <details>
    <summary>{project.label} — créateur Web et historique des révocations à vérifier</summary>
    <form className="settings-form" onSubmit={event => {event.preventDefault(); resolve.mutate()}}>
      <label>Compte créateur<AccountList accounts={accounts} selected={account} select={setAccount}/></label>
      <label>Référence de la preuve
        <input required minLength={10} maxLength={1000} value={evidence} onChange={event => setEvidence(event.target.value)}/>
      </label>
      <label>Profils dont le droit a été révoqué
        <select multiple value={revokedProfiles} onChange={event => setRevokedProfiles(Array.from(event.target.selectedOptions, option => option.value))}>
          {profiles.map(profile => <option key={profile} value={profile}>{profile}</option>)}
        </select>
      </label>
      <label><input type="checkbox" required checked={verified} onChange={event => setVerified(event.target.checked)}/>
        J’ai vérifié le créateur et la prise en compte des révocations antérieures.
      </label>
      {resolve.isError && <p role="alert">{resolve.error.message}</p>}
      <button type="submit" disabled={!account || evidence.trim().length < 10 || !verified || resolve.isPending}>Valider le créateur</button>
    </form>
  </details>
}
