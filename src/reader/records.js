// Shared by the standalone exercise and the results viewer. Files stay local.
const readingHeader='tile,rgb_sha256,state,x,y'
function parseCentreCSV(text,tiles){
  const lines=text.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/)
  if(lines.shift()!==readingHeader||lines.length!==tiles.length)throw Error('Choose a CSV saved from this exercise.')
  return lines.map((line,i)=>{
    const [id,hash,state,x,y,...extra]=line.split(',')
    const t=tiles[i]
    if(extra.length||id!==t.tile||hash!==t.rgb_sha256||!['read','uncertain','skip','empty'].includes(state))throw Error('Unexpected file contents at image '+(i+1)+'.')
    if(state==='skip'||state==='empty'){
      if(x!==''||y!=='')throw Error('Missing status for coordinates.')
      return {state,x:null,y:null}
    }
    if(![x,y].every(s=>/^\d+(\.\d+)?$/.test(s)&&Number.isInteger(4*Number(s))&&Number(s)<t.side&&Number(s)<=t.side-1))
      throw Error('Invalid point at image '+(i+1)+'.')
    return {state,x:Number(x),y:Number(y)}
  })
}
