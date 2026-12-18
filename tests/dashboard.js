// Minimal DOM for testing the offline data interactions with Node.js.
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('Dashboard.html','utf8')
const nodes = {}
class Option {constructor(name,value){this.value=value}}
class Element {
 constructor(){this.children=[];this.value='';this.style={};this.firstChild={}}
 add(o){this.children.push(o)}
 append(o){this.children.push(o)}
 replaceChildren(){this.children=[]}
 querySelectorAll(){return [new Element(),new Element()]}
 set selectedIndex(i){this.value=this.children[i].value}
}
const document={createElement:()=>new Element(),getElementById:id=>nodes[id]??=new Element()}
document.getElementById('query').value='Money Heist'
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],{document,Option})
assert.match(nodes.cards.innerHTML,/8,807/)
nodes.country.value='United States'
nodes.country.onchange()
assert.match(nodes.cards.innerHTML,/3,690/)
nodes.reset.onclick()
assert.match(nodes.cards.innerHTML,/8,807/)
nodes.query.value='Unknown (2011)'
nodes.query.oninput()
assert.equal(nodes.matches.children.length,5)
assert.equal(nodes.seed.textContent,'Unknown (2011)')
console.log('Dashboard logic passed')
