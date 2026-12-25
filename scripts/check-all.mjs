// Run the static checks one process at a time so large older viewers are
// released before the next test. CHROME optionally enables the hub browser run.
import {readdirSync} from 'node:fs'
import {spawnSync} from 'node:child_process'
// These modules take their data and browser page from check-hub. Running them
// as standalone processes would count an empty invocation as another test.
const inHub = new Set(['check-colour.mjs','check-rear.mjs','check-spacing.mjs','check-later.mjs'])
const jobs = readdirSync('scripts').filter(k=>/^check.*\.mjs$/.test(k) && k!=='check-all.mjs' && !inHub.has(k)).sort()
const failures=[]
for(const job of jobs){
  const run = spawnSync(process.execPath, ['--max-old-space-size=870','scripts/'+job], {encoding:'utf8'})
  if(run.status===0) {
    console.log('OK', job)
    if(job==='check-hub.mjs'||job==='check-centres.mjs')process.stdout.write(run.stdout)
  }else{
    failures.push(job)
    console.error('FAILED',job,run.error||run.signal||run.status)
    console.error(run.stdout.slice(-1500),run.stderr.slice(-2400))
  }
}
if(failures.length) {
  console.error('Failures',failures.join(', '))
  process.exitCode=1
} else console.log('Passed all',jobs.length,'JavaScript suites.')
