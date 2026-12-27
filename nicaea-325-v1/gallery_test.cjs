/* Exercise the offline gallery scripts from the final archive. */
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict'), vm=require('node:vm');
const zip='preview/nicaea-325-v1.zip';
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
const [g] = open('index'), seen=new Set();
assert.equal(g.groups.children.length,4);
for(let i=0;i<18;i++){
 assert(paths.has(g.frame.src));seen.add(g.frame.src);
 g.zoom.onclick();assert.equal(g.frame.className,'big');
 g.zoom.onclick();assert.equal(g.frame.className,'');
 g.next.onclick()
}
assert.equal(seen.size,18);
assert.equal(g.frame.src,'stills/aula-dawn-0.jpg');
const [test]=open('compare');
for(const id of ['one','two']){
 assert.equal(test[id].children.length,3);
 for(const img of test[id].children)assert(paths.has(img.src))
}
const before=test.one.children[0].src;
test.answer.onclick();assert(test.key.textContent.includes('325'));
test.again.onclick();assert.equal(test.key.textContent,'');
assert.equal(test.two.children[0].src,before);
console.log('All 18 views, zoom and comparison passed');
