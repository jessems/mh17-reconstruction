// A small Markdown renderer covering what the study notes use:
// headings, paragraphs, nested lists, tables, code, links, images and emphasis.
function markdown(source, linkTo) {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
  const slug = s => s.toLowerCase().replace(/<[^>]+>|&\w+;/g, '').replace(/[^\p{L}\p{N}\s-]/gu, '').trim().replace(/\s/g, '-')
  function inline(text) {
    const kept = [], keep = html => '\u0001' + (kept.push(html) - 1) + '\u0002'
    text = text.replace(/`([^`]+)`/g, (_, c) => keep('<code>' + esc(c) + '</code>'))
    text = text.replace(/(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:[^()\s]|\([^()]*\))+)\)/g, (_, bang, label, href) => {
      if (bang) return linkTo(href) ? keep(`<img src="${esc(href)}" alt="${esc(label)}" loading="lazy">`) : label
      const to = linkTo(href)
      return to ? keep(`<a href="${esc(to.href)}"${to.blank ? ' target="_blank" rel="noopener"' : ''}>`) + label + keep('</a>') : label
    })
    text = esc(text).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/(^|[^\w*])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>')
    for (let i = 0; i < 3; i++) text = text.replace(/\u0001(\d+)\u0002/g, (_, i) => kept[i])
    return text
  }
  const lines = source.replace(/\r/g, '').split('\n'), out = []
  const cells = row => row.trim().replace(/^\||\|$/g, '').split(/(?<!\\)\|/).map(c => c.trim())
  const item = /^(\s*)([-*+]|\d+\.)\s+(.*)$/
  let i = 0
  while (i < lines.length) {
    const line = lines[i]
    if (!line.trim()) { i++; continue }
    let m
    if (/^```/.test(line)) {
      const code = []
      while (++i < lines.length && !/^```/.test(lines[i])) code.push(lines[i])
      i++; out.push('<pre><code>' + esc(code.join('\n')) + '</code></pre>')
    } else if ((m = line.match(/^(#{1,5})\s+(.*)$/))) {
      const html = inline(m[2]), n = Math.min(4, Math.max(2, m[1].length))
      out.push(`<h${n} id="${slug(html)}">${html}</h${n}>`); i++
    } else if (/^\s*\|/.test(line) && /^\s*\|?[\s:|-]+$/.test(lines[i + 1] || '')) {
      const align = cells(lines[i + 1]).map(c => /-:$/.test(c) ? ' style="text-align:right"' : '')
      const row = (r, tag) => '<tr>' + cells(r).map((c, j) => `<${tag}${align[j] || ''}>${inline(c)}</${tag}>`).join('') + '</tr>'
      let html = '<thead>' + row(line, 'th') + '</thead><tbody>'
      for (i += 2; i < lines.length && /^\s*\|/.test(lines[i]); i++) html += row(lines[i], 'td')
      out.push('<div class="scroll"><table>' + html + '</tbody></table></div>')
    } else if (item.test(line)) {
      const stack = []
      while (i < lines.length) {
        const t = lines[i].match(item)
        if (t) {
          const depth = t[1].length, tag = /\d/.test(t[2]) ? 'ol' : 'ul'
          while (stack.length && stack.at(-1).depth > depth) out.push('</li></' + stack.pop().tag + '>')
          if (!stack.length || stack.at(-1).depth < depth) { stack.push({depth, tag}); out.push('<' + tag + '>') } else out.push('</li>')
          out.push('<li>' + inline(t[3])); i++
        } else if (/^\s{2,}\S/.test(lines[i])) { out.push(' ' + inline(lines[i].trim())); i++ }
        else break
      }
      while (stack.length) out.push('</li></' + stack.pop().tag + '>')
    } else if (/^\s*(---+|\*\*\*+)\s*$/.test(line)) { out.push('<hr>'); i++ }
    else {
      const text = [line.replace(/^>\s?/, '')]
      while (++i < lines.length && lines[i].trim() && !/^(#{1,5}\s|```|\s*\|)/.test(lines[i]) && !item.test(lines[i])) text.push(lines[i].replace(/^>\s?/, ''))
      out.push('<p>' + inline(text.join(' ')) + '</p>')
    }
  }
  return out.join('\n')
}
if (typeof module !== 'undefined') module.exports = markdown
