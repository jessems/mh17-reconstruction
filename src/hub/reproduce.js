// A file stays in the browser. The lookup uses the exact bytes regardless of name.
// The 311 camera files, their small working copies and the separate source register
// have different roles. Some records describe the same exposure.
function sourceList(sources,albums) {
  const rows=Object.entries(sources).map(([id,r])=>{
    const parent=r.parent?sources[r.parent]:null
    const src=r.page || (parent?parent.urls[0]+'#page='+r.pdfPage:r.urls[0])
    return {id,...r,src,kind:parent?'Image inside a PDF':r.dimensions?'Published image':'Document'}
  })
  for(const p of albums) rows.push({id:p.id,bytes:+p.original_bytes,sha256:p.original_sha256,src:p.url,
    dimensions:[+p.width,+p.height],member:p.member,time:p.exif_local_time,kind:'Camera file',
    credit:'Jeroen Akkermans',album:p.album,small:p.analysis_sha256,smallBytes:+p.analysis_bytes,
    smallSize:[+p.analysis_width,+p.analysis_height]})
  return rows
}

async function identifyPhoto(file,records,subtle) {
  const choices=records.filter(r=>r.bytes===file.size||r.smallBytes===file.size)
  if(!choices.length)return {status:'size'}
  if(!subtle)return {status:'unavailable'}
  const bytes=await file.arrayBuffer()
  const digest=await subtle.digest('SHA-256',bytes)
  const hash=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')
  const record=choices.find(r=>r.sha256===hash||r.small===hash)
  if(!record)return {status:'bytes',hash}
  return {status:'match',id:record.id,small:record.small===hash,hash}
}

function sourceReuse(tasks){
  const columns=['J007','J012','J015','C','B']
  const byImage=id=>id==='J'?'J012':id==='C-web'?'C':id
  const views=tasks.filter(t=>t.sources.some(k=>columns.includes(byImage(k))))
  const body=views.map(t=>{
    const known=new Set(t.sources.map(byImage))
    const saved=['widths','panel'].includes(t.task)
    const cells=columns.map(v=>{
      const label=known.has(v)?saved?'Saved geometry':'Photograph':'No direct input'
      return `<td><span class="${known.has(v)?saved?'saved':'read':'none'}" aria-label="${v} · ${label}" title="${v} · ${label}">${known.has(v)?saved?'◇':'●':'–'}</span></td>`
    })
    return `<tr><th scope="row"><a href="#/reproduce/${t.task}">${t.task}</a></th>${cells.join('')}</tr>`
  }).join('')
  return `<details class="reuse">
    <summary>Which calculations reuse the same photographs?</summary>
    <p>These five exposures recur in the window studies. A filled dot means the calculation uses pixels from that exposure. A diamond marks the width tests, which start from stored camera solutions and tracings. A dash leaves that exposure out of the direct inputs.</p>
    <table aria-label="Photographs used by each test"><thead><tr><th scope="col">Test</th>${columns.map(n=>`<th scope="col"><a href="#/reproduce/${n}">${n}</a></th>`).join('')}</tr></thead><tbody>${body}</tbody></table>
    <p>J is a crop of J012. C and C-web are two encodings of one press photograph. B comes from a PDF. Select an ID to see the exact files. Other inputs, including extra views and calibration data, appear in the individual records.</p>
    <p>Agreement between rows can come from shared pixels, selected features or earlier readings. A new formula cannot turn an old photograph into an independent observation.</p>
  </details>`
}

function reproduce(initial){
  layout('wide')
  page.classList.add('reproduce')
  const guide=D.studies.find(s=>s.id==='reproduce')
  const records=sourceList(D.catalogue.sources,D.catalogue.albums)
  const tasks=D.catalogue.tasks
  const selected=tasks.find(r=>r.task===initial)||tasks.find(r=>r.sources.includes(initial))||tasks[0]
  const source=records.find(r=>r.id===initial)||records.find(r=>r.id===selected.sources[0])
  const lookup=new Map(records.map(r=>[r.id,r]))
  const external=(href,text)=>`<a href="${esc(href)}" target="_blank" rel="noopener">${esc(text)}</a>`
  column.innerHTML=`<h1>Repeat a measurement</h1>
    <p class="lead">Start with the photographs, find the choices we made and run the calculation yourself. The first comparison works offline with three small crops.</p>
    <p>${external(D.story.repository+'/releases/latest','Download the research kit')} · ${external(D.story.repository,'Source on GitHub')} · ${external(D.story.repository+'/blob/main/releases/VERIFICATION.md','Verification record')} · ${external(D.story.repository+'/blob/main/NOTICE.md','Credits and licences')}</p>
    <p>For a fresh reading of the round marks, <a href="read-centres.html" target="_blank" rel="noopener">open the unlabelled photographs first</a>. Save your CSV before <a href="#/story/centres">comparing the results</a>.</p>
    <div class="repro-entry">
      ${sourceReuse(tasks)}
      <details class="reuse"><summary>Run the full set of checks</summary>
        <p>In a fresh Python 3.11 environment, run the two lines below from the project folder. The second works offline with the supplied photographs.</p>
        <pre><code>python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/check_all.py</code></pre>
        <p>Add <code>--fetch</code> to the second line to check registered downloads and include the laboratory studies. Camera originals and five archived ring images are handled separately. Read the source guide below for details.</p>
        <p>The new directory contains <b>summary.csv</b>, <b>inputs.csv</b>, <b>tables.csv</b> and the individual runs. A match checks whether the measurements repeat under the same assumptions.</p></details>
    </div>
    <div class="repro-grid">
      <section class="repro-task" aria-labelledby="test-label">
        <label for="test-id" id="test-label">Choose a test</label>
        <select id="test-id">${tasks.map(t=>`<option value="${t.task}">${esc(t.title)}</option>`).join('')}</select>
        <div data-instructions></div>
      </section>
      <section class="repro-record" aria-labelledby="record-label">
        <div class="repro-head"><label for="find-record" id="record-label">Find a source</label><span data-repro-count></span></div>
        <div class="record-picks">
          <input type="search" id="find-record" placeholder="ID, filename or credit" autocomplete="off">
          <select aria-label="Source record" data-record-id></select>
        </div>
        <div data-record></div>
        <div class="verify-file">
          <label for="file-check">Check your copy</label>
          <p>Choose one original JPEG, working copy or PDF. This page checks it locally. The file stays on your device.</p>
          <input type="file" id="file-check">
          <p role="status" data-file-result></p>
        </div>
      </section>
    </div>
    <div class="md repro-guide">${markdown(guide.md.replace(/^# .*\n/,''),linkTo)}</div>`
  const search=$('#find-record'),select=$('[data-record-id]'),test=$('#test-id'),file=$('#file-check')
  const report=$('[data-file-result]')
  let current=source.id,generation=0
  const address=key=>history.replaceState(null,'','#/reproduce/'+encodeURIComponent(key))
  function inspect(id){
    const r=lookup.get(id)
    if(!r)return
    current=id
    const links=[external(r.src,r.parent?'Open report page':r.page||r.album?'Public page':'Public file')]
    if(r.page && !r.parent && r.urls && r.src!==r.urls[0])links.push(external(r.urls[0],'Source file'))
    if(r.urls?.length>1)links.push(...r.urls.slice(1).map(u=>external(u,'Other copy')))
    const parent=r.parent?`<p>PDF page ${r.pdfPage} · image object ${r.xref} · <button class="link" data-find-id="${r.parent}">See PDF record</button></p>`:''
    const same=[['J','J012'],['K','J006'],['H','N068'],['C','C-web']].find(pair=>pair.includes(id))||[id]
    const used=tasks.filter(t=>t.sources.some(k=>same.includes(k)))
    const alias=same.find(key=>key!==id)
    $('[data-record]').innerHTML=`
      <h2>${id} <span>${r.kind}</span></h2>
      <p><strong>${esc(r.credit)}</strong>${r.album?' · '+r.album:''}</p>
      ${r.member?`<p>${esc(r.member)}<br>Camera time · ${esc(r.time||'not recorded')}</p>`:''}
      ${parent}
      ${alias?`<p>Same exposure as <button class="link" data-find-id="${alias}">${alias}</button>. Count it once.</p>`:''}
      <p>${r.dimensions?r.dimensions.join(' × ')+' px · ':''}${r.bytes.toLocaleString('en-US')} bytes</p>
      <p>${links.join(' · ')}</p>
      ${r.note?'<p>'+esc(r.note)+'</p>':''}
      <div class="digest"><b>SHA-256</b><code>${r.sha256}</code></div>
      ${r.small?`<details><summary>Working copy · ${r.smallSize.join(' × ')} px</summary><div class="digest"><b>${r.smallBytes.toLocaleString('en-US')} bytes</b><code>${r.small}</code></div></details>`:''}
      ${used.length?`<p class="used-by">Related tests by exposure · ${used.map(t=>`<button class="link" data-use-test="${t.task}">${t.task}</button>`).join(' · ')}</p>`:''}`
    for(const b of $$('[data-find-id]')) b.setAttribute('aria-pressed',String(b.dataset.findId===id))
  }
  function list(id){
    const q=search.value.trim().toLowerCase()
    const rows=records.filter(r=>[r.id,r.member,r.src,r.credit,r.sha256,r.small,r.album].join(' ').toLowerCase().includes(q))
    const exact=rows.find(r=>r.id.toLowerCase()===q)
    const choice=exact||rows.find(r=>r.id===id)||rows[0]
    $('[data-repro-count]').textContent=rows.length+' of '+records.length+' records'
    select.innerHTML=rows.map(r=>`<option value="${r.id}">${r.id} · ${esc(r.album||r.credit)}</option>`).join('')
    select.disabled=!rows.length
    if(choice){select.value=choice.id;inspect(choice.id)}
    else $('[data-record]').innerHTML='<p>No match. Try J012, AFP or NASA.</p>'
  }
  function choose(id){
    search.value=''
    list(id)
    address(id)
  }
  function showTask(task){
    test.value=task.task
    const deps=['ring','rear','later'].includes(task.task)?'requirements-geometry':['triangles','perspective','centres','spacing'].includes(task.task)?'requirements-core':'requirements'
    const kit='python -m pip install -r reproduction/'+deps+'.txt'
    const cmd='python reproduction/run.py '+task.command
    const canUseLocal=['field','colour','spacing','rim','layers'].includes(task.task)
    $('[data-instructions]').innerHTML=`
      <p>${esc(task.text)}</p>
      <div class="source-hits" role="group" aria-label="Related sources">${task.sources.map(k=>`<button data-find-id="${k}" aria-pressed="${k===current}">${k}</button>`).join('')}</div>
      <h2>Run with Python 3.11</h2>
      <p>In a fresh environment, run these commands from the project folder or the research kit.</p>
      ${canUseLocal?'<label class="source-mode"><input type="checkbox" data-local> Use the supplied photos offline</label>':''}
      <pre tabindex="0" aria-label="Commands"><code data-commands></code></pre>
      <p class="copy-commands"><button class="link" data-copy>Copy commands</button><span role="status"></span></p>
      <p><b>Check your result</b></p><p>${esc(task.expect)}</p>
      <div class="repro-links"><a href="#/story/${task.note}">Try the viewer</a>
        <a href="#/study/${task.note}">Read the method</a>
        ${external(task.table,'Result table')}</div>`
    const code=$('[data-commands]'), mode=$('[data-local]'), message=$('.copy-commands span')
    const commands=()=>{
      code.textContent=kit+'\n'+(mode?.checked?cmd.replace(' --fetch',''):cmd)
      message.textContent=''
    }
    if(mode)mode.onchange=commands
    commands()
    $('[data-copy]').onclick=async()=>{
      try{
        await navigator.clipboard.writeText(code.textContent)
        message.textContent='Copied'
      }catch{
        const range=document.createRange()
        range.selectNodeContents(code)
        getSelection().removeAllRanges()
        getSelection().addRange(range)
        message.textContent='Selected. Use Copy on your device.'
      }
    }
  }
  test.onchange=()=>{
    const t=tasks.find(r=>r.task===test.value)
    showTask(t);choose(t.sources[0]);address(t.task)
  }
  select.onchange=()=>{inspect(select.value);address(select.value)}
  search.oninput=()=>{list(current);if(select.value)address(select.value)}
  $('.repro-grid').onclick=e=>{
    const find=e.target.closest('[data-find-id]'),use=e.target.closest('[data-use-test]')
    if(find){choose(find.dataset.findId);if(matchMedia('(max-width:820px)').matches)$('#record-label').scrollIntoView({block:'start'})}
    if(use){showTask(tasks.find(t=>t.task===use.dataset.useTest));address(use.dataset.useTest);$('#test-id').focus()}
  }
  file.onchange=async()=>{
    const token=++generation,f=file.files?.[0]
    report.className=''
    if(!f){report.textContent='';return}
    report.textContent='Checking file…'
    try{
      const hit=await identifyPhoto(f,records,globalThis.crypto?.subtle)
      if(token!==generation||!file.isConnected)return
      if(hit.status==='match'){
        report.className='ok'
        report.textContent='Exact match for '+hit.id+' · '+(hit.small?'1024 px working copy':lookup.get(hit.id).kind.toLowerCase())+'.'
        choose(hit.id)
      } else if(hit.status==='unavailable'){
        report.textContent='Local hashing is unavailable here. Use the Python commands below.'
      } else {
        report.textContent=hit.status==='size'?'No listed image or PDF has this byte count. Use the Python tools for ZIP files.':
          'No exact match. A resize or metadata change can alter the result. Your SHA-256 is '+hit.hash
      }
    }catch{
      if(token===generation)report.textContent='The file could not be read here. The Python tools below can check local copies.'
    }
  }
  showTask(selected);list(source.id)
  document.title='Repeat a measurement | MH17'
}
