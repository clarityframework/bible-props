/* Exercise the offline gallery scripts from the final archive. */
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict'), vm=require('node:vm');
const zip='preview/rome-1c-4c-v1.zip';
const paths=new Set(execFileSync("unzip",["-Z1",zip],{encoding:"utf8"}).trim().split("\n"));
class Element {
  constructor(){this.children=[]}
  append(...a){this.children.push(...a)}
  replaceChildren(){this.children=[]}
  setAttribute(k,v){this[k]=v}
  scrollIntoView(){}
}
function open(name) {
  const markup=execFileSync('unzip',['-p',zip,name+'.html'],{encoding:'utf8'});
  const ids={};
  for(const t of markup.matchAll(/id="([^"]+)"/g)) ids[t[1]]=new Element();
  const document={getElementById:id=>ids[id],createElement:()=>new Element(),addEventListener(){}};
  const ctx=vm.createContext({document,Image:Element,setTimeout:f=>f()});
  vm.runInContext(markup.split('<script>')[1].split('</script>')[0],ctx);
  return [ids,ctx];
}
const [g]=open('index'), seen=new Set();
function check(count) {
  assert.equal(g.list.children.length,count);
  for(const item of g.list.children) {
    item.onclick();
    const url=g.image.src;
    assert(paths.has(url) && !seen.has(url));
    seen.add(url);
    assert.equal(url,g.full.href);
    assert.equal(url,g.photo.href);
    g.next.onclick();g.prev.onclick();
    assert.equal(g.image.src,url);
  }
}
check(20);
g.years.children[1].onclick();check(20);
for(let i=1;i<4;i++) {
  g.tabs.children[i].onclick();check([0,4,4,6][i]);
}
assert.equal(seen.size,54);
for(const trial of ['skip','match']) {
  const [g,ctx]=open('test'), cities=vm.runInContext('items',ctx);
  assert.equal(new Set(cities.map(x=>x[0])).size,9);
  for(const label of [0,1,2])assert.equal(cities.filter(x=>x[1]===label).length,3);
  for(const [path,label] of cities) {
    assert.equal(g.picture.src,path);
    assert(paths.has(path));
    assert.equal(g.rows.children.length,0);
    g.actions.children[trial==='skip'?3:label].onclick();
  }
  assert.equal(g.rows.children.length,9);
  assert.equal(g.score.textContent,'9 枚のうち '+(trial==='skip'?0:9)+' 枚が一致');
}
console.log('Gallery and quiz controls passed');
