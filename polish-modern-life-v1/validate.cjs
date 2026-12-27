const fs = require('fs');
const validator = require('gltf-validator');
(async () => {
  const rows = ["glb,errors,warnings,infos"];
  for (const n of fs.readdirSync("models").filter(a=>a.endsWith(".glb")).map(a=>a.slice(0,-4))) {
    const data = new Uint8Array(fs.readFileSync('models/' + n + '.glb'));
    const { issues } = await validator.validateBytes(data, {maxIssues:1000});
    rows.push([n+".glb", issues.numErrors, issues.numWarnings, issues.numInfos].join(","));
    console.log(n, issues.numErrors, issues.numWarnings, issues.numInfos);
    if (issues.numErrors || issues.numWarnings) {
      console.error(issues.messages);
      process.exitCode = 1;
    }
  }
  if (rows.length !== 7) throw Error("expected 6 glb");
  if (!process.exitCode) fs.writeFileSync("checks/validation.csv",rows.join("\n")+"\n");
})().catch(e => { console.error(e); process.exitCode = 1; });
