export const tokenFields=[
  ['input_tokens','Te','Tokens d’entrée hors cache'],
  ['output_tokens','Ts','Token/Sortant'],
  ['cache_read_tokens','Tr','Tokens lus dans le cache'],
  ['cache_write_tokens','Tw','Tokens écrits dans le cache'],
] as const
type TokenField=typeof tokenFields[number][0]
type TokenRole='coder'|'orchestrator'
export type TokenCounts=Partial<Record<TokenField,string|null>>
export type CycleTokens=Partial<Record<TokenRole,TokenCounts>> & {
  uncached_input_tokens?:Partial<Record<TokenRole,string|null>>
}
export type CycleTokenCosts=Partial<Record<TokenRole,Partial<Record<TokenField,string|null>>>>

const formatter=new Intl.NumberFormat('fr-FR',{maximumFractionDigits:2})
const magnitudes=[[1_000_000_000n,'B'],[1_000_000n,'M'],[1_000n,'K']] as const

export function formatTokens(value:string|null|undefined){
  if(!value||!/^\d+$/.test(value))return '—'
  const tokens=BigInt(value)
  const magnitude=magnitudes.find(([size])=>tokens>=size)
  if(!magnitude)return formatter.format(tokens)
  const [size,suffix]=magnitude
  const hundredths=(tokens*100n+size/2n)/size
  const fraction=String(hundredths%100n).padStart(2,'0').replace(/0+$/,'')
  return formatter.format(hundredths/100n)+(fraction?','+fraction:'')+'\u202f'+suffix
}

export function formatCycleTokens(tokens:CycleTokens|undefined,role:TokenRole,field:TokenField){
  return formatTokens(field==='input_tokens'?tokens?.uncached_input_tokens?.[role]:tokens?.[role]?.[field])
}

const roles=(piloted:boolean):TokenRole[]=>piloted?['coder','orchestrator']:['coder']
export const tokenColumnCount=(piloted:boolean)=>roles(piloted).length*tokenFields.length
const roleLabel:Record<TokenRole,string>={coder:'Codeur',orchestrator:'Orchestrateur'}

export function TokenRoleHeaders(){
  return <>{roles(true).map(role=><th key={role} colSpan={tokenFields.length*2}>{roleLabel[role]}</th>)}</>
}

export function FixedStageValue({value,sample,title}:{value:string;sample:string;title?:string}){
  return <span className="stage-cycle-slot" data-size-example={sample} title={title}><span>{value}</span></span>
}

function tokenSlot(value:string,fixed:boolean,title?:string){
  return fixed?<FixedStageValue value={value} sample={'999\u202f999,9999\u00a0\u00a0\u00a0'} title={title}/>:value
}

export function formatCostValue(value:string|null|undefined){
  const parts=/^(\d+)(?:\.(\d+))?$/.exec(value??'')
  if(!parts)return ''
  const digits=(parts[2]??'').padEnd(5,'0')
  const units=BigInt(parts[1])*10000n+BigInt(digits.slice(0,4))+(digits[4]>='5'?1n:0n)
  return `${units/10000n},${String(units%10000n).padStart(4,'0')}`
}

function tokenCost(costs:CycleTokenCosts|undefined,role:TokenRole,field:TokenField){
  return formatCostValue(costs?.[role]?.[field])
}

export function TokenColumns({tokens,costs,piloted=false,header=false,includeCosts=false}:{
  tokens?:CycleTokens;costs?:CycleTokenCosts;piloted?:boolean;header?:boolean;includeCosts?:boolean
}){
  return <>{roles(piloted).flatMap(role=>[
    ...tokenFields.map(([field,abbreviation,label])=>{
    const key=role+field
    const value=formatCycleTokens(tokens,role,field)
    return header
      ? <th key={key} scope="col" title={label}>{tokenSlot(abbreviation,includeCosts)}{piloted&&!includeCosts&&<small>{roleLabel[role]}</small>}</th>
      : <td key={key} className="cycle-token-value">{tokenSlot(value,includeCosts,value)}</td>
    }),
    ...(includeCosts?tokenFields.map(([field,abbreviation,label])=>{
      const key=role+field+'-cost'
      const cost=tokenCost(costs,role,field)
      return header
        ? <th key={key} scope="col" title={'Coût · '+label}>{tokenSlot('C'+abbreviation,true)}</th>
        : <td key={key} className="cycle-token-value">{tokenSlot(cost,true,cost||undefined)}</td>
    }):[]),
  ])}</>
}

export function TokenCostSummary({costs,piloted=false}:{costs?:CycleTokenCosts;piloted?:boolean}){
  return <>{roles(piloted).map(role=><span key={role} className="cycle-token-group">
    {piloted&&<strong>{roleLabel[role]}</strong>}
    {tokenFields.map(([field,,label])=><span key={field} title={'Coût · '+label}>Coût : {tokenCost(costs,role,field)||'—'}</span>)}
  </span>)}</>
}

export function TokenSummary({tokens,piloted=false,withCosts=false,costs,totalCost}:{
  tokens?:CycleTokens;piloted?:boolean;withCosts?:boolean;costs?:CycleTokenCosts;totalCost?:string|null
}){
  return <>{roles(piloted).map(role=><span key={role} className="cycle-token-group">
    {piloted&&<strong>{roleLabel[role]}</strong>}
    {tokenFields.map(([field,,label])=>withCosts?<span key={field} className="cycle-token-with-cost">
      <span>{label}</span><span> : {formatCycleTokens(tokens,role,field)}</span>
      <span>Coût</span><span> : {tokenCost(costs,role,field)||'—'}</span>
    </span>:<span key={field}>{label} : {formatCycleTokens(tokens,role,field)}</span>)}
  </span>)}{withCosts&&<strong>Coût total : {formatCostValue(totalCost)||'—'}</strong>}</>
}
