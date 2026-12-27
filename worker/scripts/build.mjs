import { build } from 'esbuild';
import { readFile, mkdir, writeFile } from 'node:fs/promises';

const widget = await build({entryPoints:['src/widget.mjs'], bundle:true, format:'esm',
  platform:'browser', target:'es2022', minify:true, write:false});
const script = widget.outputFiles[0].text.replaceAll('</script', '<\\/script');
const template = await readFile('src/widget-template.html', 'utf8');
await writeFile('src/widget-generated.mjs', 'export default ' + JSON.stringify(template.replace('/*WIDGET_SCRIPT*/', () => script)) + ';\n');
await mkdir('dist', {recursive:true});
await build({entryPoints:['src/worker.mjs'], outfile:'dist/worker.mjs', bundle:true,
  format:'esm', platform:'browser', target:'es2022', minify:true, legalComments:'eof'});
console.log('Built anonymous image service. Deployment and ChatGPT display are not yet verified.');
