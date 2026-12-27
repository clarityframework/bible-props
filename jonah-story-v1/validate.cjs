const fs = require("fs");
const validator = require("gltf-validator");
(async function validateFiles(){
  if (process.argv.length < 3) throw Error("Pass one or more local GLB files");
  for (const name of process.argv.slice(2)) {
    const bytes = new Uint8Array(fs.readFileSync(name));
    const {issues} = await validator.validateBytes(bytes);
    console.log(name, issues.numErrors, issues.numWarnings, issues.numInfos);
    if (issues.numErrors || issues.numWarnings) {
      console.log(issues.messages.slice(0, 4));
      process.exitCode = 1;
    }
  }
})();
