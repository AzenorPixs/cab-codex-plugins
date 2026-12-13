import {Shape,ShapeStream} from '@electric-sql/client'
import {useQueryClient} from '@tanstack/react-query'
import {createContext,useContext,useEffect,useState,type ReactNode} from 'react'
import {api} from './api'

type PinState = {keys: Set<string>; ready: boolean}
const Pins = createContext<PinState>({keys:new Set(),ready:false})
const pinKey = (projectId:string,runId:string) => JSON.stringify([projectId,runId])

export function SessionPins({children}:{children:ReactNode}){
  const client=useQueryClient()
  const [pins,setPins]=useState<PinState>({keys:new Set(),ready:false})
  const [error,setError]=useState(false)
  const [authGeneration,setAuthGeneration]=useState(0)

  useEffect(()=>{
    function reset(){
      setPins({keys:new Set(),ready:false})
      client.removeQueries({queryKey:['session-pins']})
      setAuthGeneration(value=>value+1)
    }
    window.addEventListener('cab-auth-changed',reset)
    return ()=>window.removeEventListener('cab-auth-changed',reset)
  },[client])

  useEffect(()=>{
    const controller=new AbortController()
    const stream=new ShapeStream({
      url:new URL('/api/v1/sync/session-pins',location.origin).href,
      signal:controller.signal,
      onError:()=>{setError(true);return {}},
    })
    const shape=new Shape(stream)
    const unsubscribe=shape.subscribe(({rows})=>{
      const keys=new Set<string>()
      for(const row of rows){
        if(typeof row.project_id==='string'&&typeof row.run_key==='string'){
          keys.add(pinKey(row.project_id,row.run_key))
        }
      }
      setPins({keys,ready:true})
      setError(false)
      void client.invalidateQueries({queryKey:['session-pins']})
    })
    return ()=>{unsubscribe();controller.abort()}
  },[authGeneration,client])

  return <Pins.Provider value={pins}>
    {error&&<p role="status">Synchronisation des épingles temporairement indisponible.</p>}
    {children}
  </Pins.Provider>
}

export function useSessionPins(){return useContext(Pins)}

export function SessionPinHeader(){
  return <th className="session-pin-column" scope="col" aria-label="Épinglage">
    <span className="session-pin-star is-pinned" aria-hidden="true">★</span>
  </th>
}

export function SessionPinCell({projectId,runId}:{projectId:string;runId:string}){
  const pins=useSessionPins()
  const client=useQueryClient()
  const pinned=pins.keys.has(pinKey(projectId,runId))
  return <PinCell pinned={pinned} ready={pins.ready} identity={runId}
    pinLabel="Épingler la session" unpinLabel="Désépingler la session"
    onToggle={async()=>{
      await api('projects/'+encodeURIComponent(projectId)+'/runs/'+encodeURIComponent(runId)+'/pin',{pinned:!pinned})
      await client.invalidateQueries({queryKey:['session-pins']})
    }}/>
}

export function PinCell({pinned,ready,identity,pinLabel,unpinLabel,onToggle}:{
  pinned:boolean;ready:boolean;identity:string;pinLabel:string;unpinLabel:string;onToggle:()=>Promise<unknown>
}){
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const label=pinned?unpinLabel:pinLabel

  async function toggle(){
    setBusy(true)
    setError('')
    try{
      await onToggle()
    }catch(error){
      setError(error instanceof Error?error.message:'Impossible de modifier l’épingle.')
    }finally{
      setBusy(false)
    }
  }

  return <td className="session-pin-column">
    <button className="session-pin-button" type="button" aria-pressed={pinned}
      aria-label={label+' '+identity} title={label} disabled={!ready||busy} onClick={toggle}>
      <span className={'session-pin-star'+(pinned?' is-pinned':'')} aria-hidden="true">★</span>
    </button>
    {error&&<small role="alert" className="session-pin-error">{error}</small>}
  </td>
}
