import { spawn } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';

const fallback = 'qwen3:4b';
const tuned = process.argv[2] || 'ad-prompt-studio:qlora-v1';
const path = fileURLToPath(new URL('../model.mjs', import.meta.url));
const report = process.argv[3] || new URL('./run-01/comparison.json', import.meta.url);
const cases = [
  { brief:'Rainy-season gifting video for a clear square tea tin with a red paper label. Keep the lid closed. Product only. In English.', duration:15, format:'Reel (9:16)' },
  { brief:'Minimal weekend still ad for a mustard-yellow bicycle bell with a domed body and a single black thumb lever. Product only. In English.', duration:null, format:'Still image' },
  { brief:'A 10s product-only craftsmanship film for an unbranded rose-gold hexagonal hair clip with two parallel prongs.', duration:10, format:'Reel (9:16)' },
];

async function call(model, request) {
  const child = spawn(process.execPath, [path], {
    env:{...process.env, AD_PROMPT_MODEL:model}, stdio:['pipe','pipe','inherit'], windowsHide:true,
  });
  const done = once(child,'close');
  const chunks = [];
  child.stdout.on('data', chunk => chunks.push(chunk));
  child.stdin.end(JSON.stringify({ action:'generate', data:{...request, seed:224} }));
  const [code] = await done;
  const result = JSON.parse(Buffer.concat(chunks).toString('utf8'));
  if (code || result.error) throw Error(result.error || 'Local model exited with ' + code);
  return result;
}

const results = [];
for (const model of (process.argv.includes('--tuned-only') ? [tuned] : [fallback,tuned])) {
  for (const brief of cases) {
    const row = {model,brief};
    try {
      row.concepts = (await call(model, {...brief,task:'concepts'})).concepts;
      row.prompt = (await call(model, {...brief,task:'expand',selected:row.concepts[0]})).prompt;
    } catch (error) {
      row.error = error.message;
    }
    results.push(row);
    await writeFile(report, JSON.stringify(results,null,2)+'\n');
    console.log(model + ' | ' + (row.error || row.concepts.map(c=>c.title).join(' / ')));
  }
}
if (results.some(row => row.model === tuned && row.error)) process.exitCode = 1;
