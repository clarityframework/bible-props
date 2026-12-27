// Optional second implementation of the binary checks.
const fs = require('node:fs')
const {validateBytes} = require('gltf-validator')
async function run() {
  const report = {}
  for (const name of fs.readdirSync('examples').filter(x => x.endsWith('.glb')).sort()) {
    const buffer = fs.readFileSync('examples/' + name)
    const result = await validateBytes(new Uint8Array(buffer))
    const {numErrors, numWarnings, numInfos, messages} = result.issues
    report[name] = {numErrors, numWarnings, numInfos, notes: [...new Set(messages.map(m => m.code))]}
    if (numErrors || numWarnings) throw Error(name + JSON.stringify(messages.slice(0,5)))
    console.log(name, numErrors, numWarnings)
  }
  fs.writeFileSync('validation.json', JSON.stringify(report,null,2)+'\n')
}
run().catch(error => { console.error(error);process.exitCode = 1 })
