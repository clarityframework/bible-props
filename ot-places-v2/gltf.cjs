// npm install --no-save gltf-validator
const validator=require("gltf-validator");
const fs=require("node:fs");
(async()=>{
 const list=fs.readdirSync("assets").filter(f=>f.endsWith(".glb")).sort();
 if(list.length!==6)throw Error("Expected 6 GLBs");
 for(const file of list){
   const data=fs.readFileSync("assets/"+file);
   const {issues}=await validator.validateBytes(new Uint8Array(data),{uri:file});
   console.log(file,issues.numErrors,"errors",issues.numWarnings,"warnings");
   if(issues.numErrors || issues.numWarnings){
    console.error(issues.messages.filter(m=>m.severity<=1).slice(0,5));
    process.exitCode=1;
   }
 }
})().catch(e=>{console.error(e);process.exitCode=1});
