import { readFile, writeFile } from 'node:fs/promises';
import { formatVideo, messagesFor, videoWindows } from '../model.mjs';

const dir = new URL('./', import.meta.url);
const file = name => new URL(name, dir);
const fields = ['title', 'setting', 'opening', 'visualEvent', 'camera', 'ending', 'productReason'];
const source = await readFile(file('creative-examples.txt'), 'utf8');
const [training, holdout] = source.split('# HOLDOUT');
const treatments = [
  ['A clean 75 mm tabletop view. Keep the envelope in the near focal plane and the ring just beyond it.',
   'The ribbon clears the fold before the card swings upright. Rack from the card edge to the stone only once the ring is visible.',
   'Cut along the curve from the departing ribbon to the heart silhouette. Glide a few centimeters at setting height with no product rotation.',
   'At the final angle keep the prong tips, shank and stone outline in the same readable focal region.',
   'Grade ivory and plum with neutral metal reflections. Use a quiet paper hinge sound and one low felt-piano note on the match cut.'],
  ['Set the bottle on graphite slate. Begin at label height with a reflection strip just beyond the square shoulder.',
   'Travel along the label plane at constant height until the near amber corner appears. Hold the cap shut. Maintain the same label typography and layout as the reference.',
   'Ease around the near corner so the front and side surfaces are visibly separate. Pull focus from opaque paper to the outer glass edge. Use a straight cut on the point where the label clears frame edge.',
   'Settle at three-quarter. Leave the square body and cap outlined against the softly graded background.',
   'Use restrained amber and slate colors with a warm strip reflection and clean shadows. Leave the close-up mostly quiet with a subtle low room tone.'],
  ['Start overhead with a blank patch of linen beside the lone folded napkin. A window shadow sits diagonally across the empty place.',
   'The napkin unfolds once and lies flat. Cut as its corner stops. The mug enters on the tray in the next angle with its handle facing frame-right.',
   'Follow the tray inches above table level and settle as the mug reaches the napkin. Shift focus from the linen edge to the brown rim.',
   'Lock the overhead composition with the broad handle and brown rim both unobscured. Keep the morning shadows still.',
   'Keep the linen a neutral cream and the window light softly warm. Use fabric rustle, a quiet ceramic contact and faint room tone.'],
  ['Open almost at floor level. Frame the chalk-strip edge on a diagonal leading toward the shoe, with the navy heel out of focus.',
   'A loose paper carrier attached to the chalk strip lifts and passes out of frame. The sneaker never leaves the floor. Track forward a few centimeters as the obstruction clears.',
   'Match the carrier edge to the ribbed sole and cut to a low heel-level slide across it. Catch the navy tab only after the ribs are clearly readable.',
   'Stop in three-quarter with the ribbed sole and navy heel tab aligned against clean graphite.',
   'Use cool grey court tones, a neutral white upper, and crisp navy separation. Let the lifted paper snap softly. Keep the final hold quiet.'],
  ['Open a few inches below the loop height. Keep the loop outlined against a clear pale area rather than the bottle body.',
   'Lower the camera without moving the bottle or its lid. The changing view carries the loop opening across the neutral horizon.',
   'Pull focus from the loop edge to the green matte neck as the camera transitions to a side quarter. Maintain the same light through the cut.',
   'Finish at mid-body height with the entire bottle in frame and a clean shadow under its base.',
   'Use a restrained cool grade and soft edge separation on the matte green finish. Use quiet room tone and no literal nature sounds.'],
  ['Start at shelf height, framing the loose keys and the lower edge of the wall peg.',
   'The tote drops onto the peg by its two long handles and makes one small settling swing. Keep the pocket facing the camera.',
   'Track behind the foreground shelf edge as the keys slide from it into the patch pocket. Cut at contact to a clean full bag portrait.',
   'Hold until the handles and pocket seam are entirely still. Keep the navy canvas neutral and the background quiet.',
   'Use soft doorway light, a short fabric movement and a restrained key tick. Keep the handle shape and stitching true to the reference.'],
];

function parseGroups(text) {
  return text.split(/\r?\n\s*\r?\n/).flatMap(block => {
    const lines = block.split(/\r?\n/).map(line => line.trim()).filter(line => line && !line.startsWith('#'));
    if (!lines.length) return [];
    const [product, goal] = lines.shift().split('|');
    if (!product || !goal || lines.length !== 3) throw Error('Invalid product group: ' + product);
    const concepts = lines.map(line => {
      const parts = line.split('|');
      if (parts.length !== fields.length || parts.some(part => !part.trim())) throw Error('Invalid concept: ' + line);
      return Object.fromEntries(fields.map((key, index) => [key, parts[index]]));
    });
    return [{ product, goal, concepts }];
  });
}

function row(request, answer) {
  return { prompt: messagesFor(request), completion: [{ role: 'assistant', content: JSON.stringify(answer) }] };
}

function examples({product, goal, concepts}, index) {
  const brief = (index % 3 === 1 ? 'Product-only ad. ' : '') + product + '. ' + goal + '.';
  const duration = [15, 15, 10, 20, 15, 30][index % 6];
  const format = index % 6 === 5 ? 'Landscape video (16:9)' : 'Reel (9:16)';
  const conceptRequest = { brief, duration, format, task: 'concepts' };
  const selected = concepts[index % 3];
  const second = concepts[(index+1) % 3];
  const expand = { ...conceptRequest, task:'expand', selected };
  const shotPlan = {
    direction: format + ', exactly ' + duration + ' seconds. Product-only. Keep the supplied ' + product +
      ' consistent across every shot. Set the action in ' + selected.setting + '. Match the finish and any visible markings to the product reference.',
    shots: [
      selected.opening + '. Establish the spatial relationship between the near foreground, product position and set. Ease the move in so the opening shape has time to register.',
      selected.visualEvent + '. Hold the product scale and angle through the action. Let the visible movement complete before the cut so its consequence is clear.',
      selected.camera + '. Keep the lens aimed at the detail relevant to this shot. Match the lighting direction and product placement as the frame changes.',
      selected.ending + '. Settle the camera early in the beat and leave a steady, readable final frame.',
    ],
    finishing: 'Controlled highlights on the product and restrained contrast in the background. Sound follows the real motion of the props, with quiet room tone between beats. Leave the frame clean of added copy.',
  };
  if (index < treatments.length) {
    shotPlan.shots = treatments[index].slice(0, 4);
    shotPlan.finishing = treatments[index][4];
  }
  const previousPrompt = formatVideo(shotPlan,videoWindows(duration,expand));
  const feedback = 'Hold the final frame from ' + (duration - 2) + 's to ' + duration +
    's. No music. Keep the same reveal and angle.';
  const revise = {...expand, task:'revise', previousPrompt, feedback};
  const revised = {...shotPlan, shots:[...shotPlan.shots.slice(0,3),
    selected.ending + '. Lock camera and focus and keep the product still throughout the final two seconds.'],
    finishing:shotPlan.finishing + ' Use prop sounds and room tone only. Leave out music.'};
  const still = { ...expand, format:'Still image', duration:null, selected:second };
  const stillPrompt = 'Create one high-end product still for ' + goal + '. Product lock: the supplied ' + product +
    ' keeps its proportions, visible finish, construction and markings. Stage the frame in ' + second.setting + '. ' +
    second.ending + '. Place the product clear of competing foreground objects. Use the placement and side light to make its defining detail readable. ' +
    second.productReason + '. Use a shallow angle close enough to see texture, with a soft background and restrained highlights. Hold exposure on the product and leave the scene free of added text.';
  const selectedAlt = concepts[(index+2) % 3];
  const otherBrief = { ...conceptRequest, format:'Still image', duration:null, brief:brief + ' One image. Keep the main visual event readable in one frozen frame.' };
  const snapshot = {
    ...selectedAlt, opening: selectedAlt.ending, visualEvent: selectedAlt.visualEvent + '. Show the moment after it settles as a single composition.',
  };
  return [
    row(conceptRequest, { concepts }),
    row(expand, shotPlan),
    row(revise, revised),
    row(still, { prompt:stillPrompt }),
    row(otherBrief, { concepts:[concepts[0],concepts[1],snapshot] }),
  ];
}

const trainRows = parseGroups(training).flatMap(examples);
const evalRows = parseGroups(holdout).flatMap((group, index) => examples(group, index + 100));
const publicShots = (await readFile(file('public-shots.txt'),'utf8')).split(/\r?\n/)
  .filter(line => line && !line.startsWith('#'));
for (const line of publicShots) {
  const [id, brief, title, prompt] = line.split('|');
  if (!id || !brief || !title || !prompt) throw Error('Invalid public-shot example: ' + line);
  const request = {
    task:'expand', format:'Still image', brief,
    selected:{title, setting:'Product studio', opening:'Single product composition', visualEvent:'Frozen campaign still',
      camera:'Stable product photography frame', ending:'Product profile and design are clearly readable',
      productReason:'Preserve and feature the product as described in the brief.'},
  };
  trainRows.push({...row(request,{prompt}), source:{dataset:'poloclub/diffusiondb', id, license:'CC0-1.0'}});
}
const approved = new URL('../approved-examples.jsonl', dir);
let approvedCount = 0;
try {
  const text = await readFile(approved, 'utf8');
  for (const line of text.trim().split(/\r?\n/).filter(Boolean)) {
    const item = JSON.parse(line);
    if (!Array.isArray(item.prompt) || !Array.isArray(item.completion)) throw Error('Invalid approved example.');
    trainRows.push(item);
    approvedCount++;
  }
} catch (error) { if (error.code !== 'ENOENT') throw error; }

for (const [name, rows] of [['train.jsonl',trainRows], ['eval.jsonl',evalRows]]) {
  if (!rows.length) throw Error('Empty split: ' + name);
  await writeFile(file(name), rows.map(item => JSON.stringify(item)).join('\n') + '\n');
}
console.log(JSON.stringify({ trainingRows:trainRows.length, holdoutRows:evalRows.length, approvedRows:approvedCount, publicDatasetRows:publicShots.length }));
