const fs = require("node:fs")
const validator = require("gltf-validator")
validator.validateBytes(new Uint8Array(fs.readFileSync("House.glb")), {maxIssues: 250}).then(({issues}) => {
  console.log(issues.numErrors, "errors", issues.numWarnings, "warnings", issues.numInfos, "infos", issues.numHints, "hints")
  for (let m of issues.messages) console.log(m.code, m.pointer, m.message)
  if (issues.numErrors || issues.numWarnings) process.exitCode=1
})
