/* Exercise the actual archive's offline event handlers. */
const {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict'), vm=require('node:vm')
const zip='preview/journeys-v2.zip'
const paths=new Set(execFileSync("unzip",["-Z1",zip],{encoding:'utf8'}).trim().split("\n"))
class Element {
  constructor(){
    this.children=[]
    this.style={setProperty:(name,v)=>this[name]=v}
    this.classList={toggle:()=>this.two=!this.two}
  }
  append(...a){this.children.push(...a)}
  add(...a){this.append(...a)}
  replaceChildren(){this.children=[]}
  setAttribute(k,v){this[k]=v}
  querySelector(){return this.children[0]}
  focus(){}
}
function open(name) {
  const html=execFileSync('unzip',['-p',zip,name+'.html'],{encoding:'utf8'})
  const ids={}
  for(const t of html.matchAll(/id="([^"]+)"/g)) ids[t[1]]=new Element()
  const document={getElementById:id=>ids[id],createElement:()=>new Element()}
  const ctx=vm.createContext({document,Image:Element,Option:Element,window:{scrollTo(){}}})
  vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
  return ids
}
const g=open('index'), seen=new Set()
assert.equal(g.list.children.length,32)
for(const option of g.list.children){
  option.onclick()
  for(const time of [...g.hours.children]){
    time.onclick()
    const p=g.layer.src,q=g.base.src
    assert(paths.has(p)&&paths.has(q))
    assert(p.startsWith('before/')&&q.startsWith('after/'))
    assert.equal(p.slice(7),q.slice(6))
    assert.equal(g.one.href,p)
    assert.equal(g.two.href,q)
    seen.add(p);seen.add(q)
  }
}
assert.equal(seen.size,80)
g.next.onclick()
assert.equal(g.view.value,0)
g.prev.onclick()
assert.equal(g.view.value,31)
g.blind.checked=true
g.blind.onchange({target:g.blind})
assert(g.docs.hidden&&g.one.hidden&&g.two.hidden)
assert.equal(g.right.textContent,"B")
g.slider.oninput({target:{value:63}})
assert.equal(g.stage['--reveal'],'63%')
g.pair.onclick()
assert.equal(g.pair['aria-pressed'],true)
const test=open('test'), locations=new Set()
const next=()=>test.form.onsubmit({preventDefault(){}})
test.what.value='  '
next()
assert.equal(test.number.textContent,'1 / 9')
for(let i=0;i<9;i++){
  assert.equal(test.results.children.length,0)
  assert(seen.has(test.scene.src)&&!locations.has(test.scene.src))
  locations.add(test.scene.src)
  test.what.value='不明';test.why.value='記録'+i
  next()
}
assert(test.screen.hidden&&!test.done.hidden)
assert.equal(test.results.children.length,9)
assert.equal(new Set(test.results.children.map(r=>r.children[3].textContent)).size,9)
assert.equal(test.results.children[8].children[2].textContent,'記録8')
console.log('40 pairs and nine unlabelled locations exercised')
