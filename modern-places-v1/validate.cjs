const fs = require("node:fs")
const validator = require("gltf-validator")
async function check(files) {
  for (const file of files) {
    const bytes = new Uint8Array(fs.readFileSync(file))
    const {issues} = await validator.validateBytes(bytes, {maxIssues: 250})
    console.log(file, issues.numErrors, "errors", issues.numWarnings, "warnings", issues.numInfos, "infos", issues.numHints, "hints")
    for (const m of issues.messages) console.log(m.code, m.pointer, m.message)
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1
  }
}
check(process.argv.length > 2 ? process.argv.slice(2) : fs.readdirSync("models").filter(n=>n.endsWith(".glb")).map(n=>"models/"+n)).catch(error => {
  console.error(error)
  process.exitCode = 1
})
