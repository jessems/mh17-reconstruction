function initIssues(){
  const {issues,refs}=issueLog
  const status=$('#issueStatus'),topic=$('#issueTopic'),list=$('#issueList')
  function showIssues(){
    const items=issues.filter(row=>(row.status===status.value||!status.value)&&row.id.startsWith(topic.value))
    $('#issueCount').textContent=items.length+' of '+issues.length
    list.replaceChildren()
    for(const row of items){
      const item=document.createElement('details')
      const summary=document.createElement('summary')
      const key=document.createElement('b')
      key.textContent=row.id+' · '+row.status+' · '+row.type
      if(row.status==='Explained')key.style.color=ice
      summary.append(key,document.createTextNode(row.title))
      item.append(summary)
      for(const para of [row.record,row.impact,'Check — '+row.check]){
        const p=document.createElement('p')
        p.textContent=para
        item.append(p)
      }
      const citations=document.createElement('p')
      for(const id of row.refs){
        const [label,url]=refs[id],a=document.createElement(url.startsWith('https:')?'a':'span')
        if(a.tagName==='A'){a.href=url;a.target='_blank';a.rel='noopener'}
        a.textContent=label
        if(citations.childNodes.length)citations.append(' · ')
        citations.append(a)
      }
      item.append(citations)
      item.open=!list.children.length
      list.append(item)
    }
    $('#issueDialog').scrollTop=0
  }
  $('#issues').onclick=()=>{showIssues();$('#issueDialog').showModal();$('#issueDialog').scrollTop=0}
  status.onchange=topic.onchange=showIssues
  if(location.hash==='#issues')$('#issues').click()
}
