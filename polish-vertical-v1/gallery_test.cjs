/* Exercise the offline gallery scripts from the final archive. */
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict'), vm=require('node:vm');
const zip='preview/polish-vertical-v1.zip';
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
const [g]=open('index');
for(let round=0;round<20;round++){
  g.reset.onclick();
  const seen=new Set();
  for(let i=0;i<3;i++){
    assert.equal(g.ranking.hidden,true);
    for(const el of [g.left,g.right]){
      assert(paths.has(el.src)&&!seen.has(el.src));
      seen.add(el.src);
    }
    const left=Number(g.left.src.match(/[0-9]+/)[0]);
    assert.equal(Number(g.right.src.match(/[0-9]+/)[0]),left^1);
    g.notes.value='result '+i;
    (left%2?g.a:g.b).onclick();
  }
  assert.equal(g.ranking.hidden,false);
  assert(g.ranking.textContent.includes('3 / 3'));
  g.back.onclick();
  assert.equal(g.notes.value,'result 2');
  g.equal.onclick();
  assert(g.ranking.textContent.includes('2 / 3'));
}
const stills=execFileSync('unzip',['-p',zip,'stills.html'],{encoding:'utf8'});
const links=Array.from(stills.matchAll(/(?:href|src|poster)="([^"]+)"/g),t=>t[1]);
for(const p of links)assert(paths.has(p));
assert.equal(new Set(links.filter(s=>s.endsWith('.jpg'))).size,10);
assert.equal(links.filter(s=>s.endsWith('.mp4')).length,2);
console.log('20 shuffled comparisons, 9 stills and a lettering example, two films');
