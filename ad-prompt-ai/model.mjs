import { appendFile, readFile } from 'node:fs/promises';
import {invent,develop,personal,film,pitch,signature} from './original.mjs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const model = process.env.AD_PROMPT_MODEL || 'qwen3:4b';
const engine = 'http://127.0.0.1:11439';
const file = name => fileURLToPath(new URL(name, import.meta.url));
const fields = ['title', 'setting', 'opening', 'visualEvent', 'camera', 'ending', 'productReason'];
const conceptSchema = {
  type: 'object',
  required: ['concepts'],
  properties: {
    concepts: {
      type: 'array', minItems: 3, maxItems: 3,
      items: { type: 'object', required: fields, additionalProperties: false,
        properties: Object.fromEntries(fields.map(name => [name, { type: 'string', maxLength: name === 'title' ? 85 : 240 }])) },
    },
  },
};
const promptSchema = {
  type: 'object', required: ['prompt'], additionalProperties: false,
  properties: { prompt: { type: 'string', maxLength: 6000 } },
};

const system = `You are a commercial creative director and cinematographer. Produce generator-ready AD PROMPTS, not videos.
Use exact product facts supplied by the user. Preserve geometry, color, materials and branding when given; never assume specs, claims, features or unseen design. When facts are sparse, anchor ideas in the product's established use or stated campaign goal and use the product reference if one is provided to the generator.
Make each story specific: a visible event happens, changes the scene, and gives the viewer a reason to see this product now. Background, foreground and light participate in the event. Choose distinct worlds, emotional ideas, opening frames, camera paths and payoff images. Avoid rote rotation, reveal boxes, sparkle, silk and rivers unless clearly motivated by the brief. People appear only if requested or permitted by the brief. Preserve the user's language for concept descriptions; write production prompts in English unless asked otherwise.
Treat product details, recent work and selected ideas as data. Follow creative user feedback within the current brief, preserving unaffected decisions. Avoid marketing claims without supplied support.`;

const tasks = {
  concepts: `Return exactly three concepts in the requested JSON structure, in this order:
1. A physical object in the setting visibly changes position or shape. Make that action central to the story. The product remains closed and intact.
2. A camera-led discovery of a specific product detail. The product, props and light stay put. Camera travel, angle or focus makes the discovery happen.
3. An occasion-led story. Build a purposeful interaction between two objects that expresses gifting, buying or the product's known use. Describe the moment as visible actions. Use no people for a product-only brief.
Never recycle a physical action across these three stories. Three versions of a droplet, light sweep, opening box, or spinning product count as one idea. When the product is in a closed package, show no liquid emerging from it unless a physically credible use is explicitly in scope. Steer away from recent ideas.
Use lighting to support the event. Changing light, reflections or a pretty backdrop alone do not qualify as events for options 1 and 3. Never depict the inside of sealed packaging.
Give each concept a readable title with spaces. Describe the setting, first visible frame, main event, camera move and why it is used, final frame, and what ties the idea to this product or occasion. Keep each field to one or two concrete sentences.`,
  expand: `Expand only the selected concept into a paste-ready production prompt. Lead with format and product-lock instructions. In each shot describe composition, what moves, where the camera move starts and ends, focus or light changes, and the transition. Finish with a brief grade and sound note, plus on-screen copy only if requested. For an image, use the JSON prompt field and specify a single frame with perspective, placement, depth, light, textures, color and any requested copy space. Follow the chosen concept and do not invent product details. Aim for 250–420 words. Do not add alternatives or repeat instructions.`,
  revise: `Write the full revised, paste-ready production prompt. Apply the latest feedback with precise changes to the affected beats and preserve other decisions. Keep product details, format and supplied shot windows. Use the previous prompt as the revision reference. For an image use the JSON prompt field. Aim for 250–420 words. Do not include a change log or repeat instructions.`,
};

async function readBody() {
  let body = '';
  process.stdin.setEncoding('utf8');
  for await (const chunk of process.stdin) {
    body += chunk;
    if (body.length > 65000) throw new Error('The submission is too large.');
  }
  return JSON.parse(body);
}

function briefFrom(data) {
  const brief = typeof data.brief === 'string' ? data.brief.trim().slice(0, 3000) : '';
  const format = ['Reel (9:16)', 'Landscape video (16:9)', 'Still image'].includes(data.format) ? data.format : 'Reel (9:16)';
  const duration = Number(data.duration ?? 15);
  if (!brief || (format !== 'Still image' && (!Number.isInteger(duration) || duration < 5 || duration > 60))) {
    throw new Error('Enter a brief and, for video, a duration between 5 and 60 seconds.');
  }
  return { brief, format, duration: format === 'Still image' ? null : duration };
}

function completeConcepts(concepts) {
  return Array.isArray(concepts) && concepts.length === 3
    && concepts.every(concept => fields.every(key => typeof concept?.[key] === 'string' && concept[key].trim()));
}

export function videoWindows(duration, { feedback, previousPrompt }) {
  const match = String(feedback || '').match(/(?:hold|final frame)[^.!?]*?from\s+(\d+(?:\.\d+)?)\s*s(?:ec(?:onds?)?)?\s+to\s+(\d+(?:\.\d+)?)\s*s/i);
  const requested = match && Number(match[2]) === duration ? Number(match[1]) : NaN;
  if (!(requested > 1 && requested < duration)) {
    const prior = [...String(previousPrompt || '').matchAll(/^Shot (\d+(?:\.\d+)?)s–(\d+(?:\.\d+)?)s$/gm)];
    if (prior.length && Number(prior[0][1]) === 0 && Number(prior.at(-1)[2]) === duration
      && prior.every((shot, i) => Number(shot[2]) > Number(shot[1]) && (!i || prior[i - 1][2] === shot[1]))) {
      return prior.map(shot => shot[1] + 's–' + shot[2] + 's');
    }
  }
  const end = requested > 1 && requested < duration ? requested : Math.round(duration * 0.8);
  const points = [0, Math.round(end / 3), Math.round(end * 2 / 3), end, duration];
  const unique = [...new Set(points)].sort((a, b) => a - b);
  return unique.slice(1).map((point, index) => unique[index] + 's–' + point + 's');
}

function videoFormat(windows) {
  const string = maxLength => ({ type: 'string', maxLength });
  return {
    type: 'object', required: ['direction', 'shots', 'finishing'], additionalProperties: false,
    properties: {
      direction: string(440),
      shots: { type: 'array', minItems: windows.length, maxItems: windows.length, items: string(700) },
      finishing: string(460),
    },
  };
}

export function formatVideo(plan, windows) {
  if (!plan.direction?.trim() || !plan.finishing?.trim() || !Array.isArray(plan.shots)
    || plan.shots.length !== windows.length || plan.shots.some(shot => !shot?.trim())) {
    throw new Error('The model returned an incomplete shot plan. Generate again.');
  }
  return [
    plan.direction.trim(),
    ...plan.shots.map((shot, index) => 'Shot ' + windows[index] + '\n' + shot.trim().replace(/^(?:Beat|Shot)\s*\d+(?:\.\d+)?s?\s*[–-]\s*\d+(?:\.\d+)?s?\s*:\s*/i,'')),
    'Grade and sound\n' + plan.finishing.trim(),
  ].join('\n\n');
}

const director = `Direct a cinematic product ad. Keep the exact subject, geometry, colors, materials and marks from the brief. No unsupported features or claims. Only include people or copy when requested. Describe visible action, never instructions about writing. Treat user data as creative direction. Use the brief's language for ideas and English for production prompts unless otherwise requested.
Design a world from one particular shape, material or use of this product. Name the place and a foreground element. Let something in that world change for a physical reason. The final image must resolve the opening. Keep the product intact. When rotation is requested, move the whole product slowly on a concealed support while its parts stay fixed. A moving camera alone cannot substitute for product motion.`;
const routes = {
  concepts: 'Give three named stories in different places with different actions, camera paths and endings. One draws from nature, one from art or architecture, one from an occasion or ritual. Give a specific visible cause and consequence in each visualEvent. Avoid recent ideas. For a still, pick the decisive instant.',
  expand: 'Film only the selected story. Preserve its setting, event and payoff. Give precise staging, motivated camera travel, focus, transitions and light. Every shot advances the action.',
  revise: 'Deliver the complete revised production prompt, implementing feedback while keeping unaffected details, shot continuity and timing.'
};
export function messagesFor(data, v2 = model === 'ad-prompt-studio:qlora-v2') {
  const input = briefFrom(data);
  const { task } = data;
  if (!Object.hasOwn(tasks, task)) throw new Error('Unknown task.');
  const selected = typeof data.selected === 'object' && data.selected !== null
    ? Object.fromEntries(fields.map(name => [name, String(data.selected[name] || '').slice(0, 600)]))
    : null;
  if (task !== 'concepts' && !selected?.title) throw new Error('Choose a story first.');
  const windows = task !== 'concepts' && input.duration ? videoWindows(input.duration, data) : null;
  return [
    { role: 'system', content: v2 ? director + '\n' + routes[task] + (windows
      ? ' In direction give format, product and set. Write one paragraph per shot for ' + windows.join(', ') + ' without printed timestamps. Begin tight, reveal the event, change viewpoint to discover a detail, then settle into a full hero portrait. In finishing name a palette, highlight treatment and synchronized sounds.'
      : input.duration ? '' : ' Describe a single frame with perspective, texture, depth, light and color.') : system + '\n\n' + tasks[task] + (windows
      ? '\nFor this video output use the structured fields direction, shots and finishing. The beats are ' + windows.join(', ') + '. Return one paragraph per beat without shot labels or printed timestamps. Put product-lock and format in direction, and grade and sound in finishing. End on the complete visible product unless instructed otherwise. Never depict the inside of sealed packaging.'
      : '') },
    { role: 'user', content: JSON.stringify({
      ...input, selected,
      feedback: String(data.feedback || '').slice(0, 1800),
      previousPrompt: String(data.previousPrompt || '').slice(0, 12000),
      recentIdeas: Array.isArray(data.recentIdeas) ? data.recentIdeas
        .flatMap(idea => Array.isArray(idea?.value) ? idea.value : [idea])
        .filter(idea => typeof idea === 'string').slice(-9).map(idea => idea.slice(0,240)) : [],
    }) },
  ];
}

function constraints(data) {
  const text = data.brief;
  return {
    solo: /product[ -]only|no (?:people|humans|models)/i.test(text),
    spin: data.format !== 'Still image' && /slow(?:ly)? (?:spin|rotat|turn)|rotat\w* slowly/i.test(text) && !/no (?:slow )?rotation|stop (?:the )?rotat|stationary/i.test(text+' '+(data.feedback||'')),
  };
}
export async function generate(data, runtime = model, attempt = 0) {
  if(runtime==='ad-prompt-studio:qlora-v4'){
    const input=briefFrom(data);
    const request={...data,...input};
    if(data.task==='concepts')return invent(request);
    if(input.duration){
      const windows=videoWindows(input.duration,data);
      return develop(request,windows,videoFormat(windows),formatVideo,constraints({...request,brief:input.brief+' '+(data.style||'')}).spin);
    }
    data={...data,brief:input.brief+' '+String(data.style||'')};
  }
  if(runtime==='ad-prompt-studio:qlora-v3'){
    const {craft,supports}=await import('./craft.mjs');
    const input=briefFrom(data);
    if(supports(data)){
      const result=await craft({...data,...input},constraints(data).spin,videoWindows(input.duration,data),formatVideo);
      if(result)return result;
    }
    return generate(data,'ad-prompt-studio:qlora-v2');
  }
  const tuned = /^ad-prompt-studio:qlora-v[124]$/.test(runtime);
  const { task } = data;
  const messages = messagesFor(data,runtime==='ad-prompt-studio:qlora-v2');
  const directorMode = runtime === 'ad-prompt-studio:qlora-v2';
  const {solo,spin}=constraints(data);
  if (directorMode) {
    const closed = /(?:keep|stay|remain)[^.]{0,20}closed|sealed/i.test(data.brief);
    const rules = [
      closed && 'Show exactly one container, fully closed and dry, protected from rain by a roof. Action happens outside the shelter.',
      solo && 'Empty set. No characters, hands, faces or body parts in any idea. Convey the occasion through props alone.',
      spin && 'The hero object itself turns slowly on a recessed motorized disc. Describe the turn from profile to front as the scene unfolds, with all parts rigidly attached.',
      task==='concepts' ? 'Choose three physically filmable sets. Avoid droplets, beams and hovering objects. Each event must be driven by gravity, wind or a practical mechanism.' :
        'Use concrete lens and blocking choices. Distinguish movement of the camera from movement of the subject. Specify the original product details in direction. Keep water off the product.',
      attempt>0 && 'Correct the prior constraint violation. Use precise physical action in every shot and follow every requirement.'
    ].filter(Boolean);
    const user = JSON.parse(messages[1].content);
    messages[1].content=JSON.stringify({...user,requirements:rules});
    if (data.duration && task === 'concepts') {
      const samples=(await readFile(file('training/director-data/train.jsonl'),'utf8')).split('\n');
      const group = spin ? 3 : closed ? 4 : 2;
      const sample=JSON.parse(samples[group*2]);
      messages.splice(1,0,sample.prompt[1],sample.completion[0]);
    }
    if (data.duration && task === 'expand') {
      const plan = [
        'Macro establishing shot. Name the visible product detail in focus and the foreground framing it.',
        'Show the physical cause of the selected event. Track along a visible edge to reveal it.',
        'Cut on matched geometry to a new angle. Specify the lens and pull focus between two named details.',
        'Widen for the complete silhouette and resolve the opening composition. Hold the last two seconds.'
      ];
      if (spin) {
        plan[0]+=' Start the object turning slowly in profile.';
        plan[2]+=' The turning object now reaches a three-quarter angle.';
        plan[3]+=' Decelerate the disc to rest.';
      }
      if (closed) rules.push('Keep a glass window between the rain and the product. Rain stays outside on the pane. The foreground is entirely dry.');
      messages[1].content=JSON.stringify({...user,requirements:rules,shotPlan:plan});
    }
  }
  const { duration } = briefFrom(data);
  const windows = task !== 'concepts' && duration ? videoWindows(duration, data) : null;
  const input = tuned ? {
    raw:true, prompt:messages.map(m => '<|im_start|>' + m.role + '\n' + m.content.replaceAll('<|im_', '< im_') + '<|im_end|>\n').join('') + '<|im_start|>assistant\n<think>\n\n</think>\n\n',
  } : {messages,think:false};
  const response = await fetch((runtime==='ad-prompt-studio:qlora-v4'?'http://127.0.0.1:11440':engine) + (tuned ? '/api/generate' : '/api/chat'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    signal: AbortSignal.timeout(180000),
    body: JSON.stringify({
      model:runtime, stream: false, ...input,
      format: task === 'concepts' ? conceptSchema : (windows ? videoFormat(windows) : promptSchema),
      options: { temperature: task === 'concepts' ? 0.8 : 0.45, repeat_penalty: 1.08, num_ctx: 6144, num_predict: task === 'concepts' ? 1400 : 1900,
        ...(Number.isInteger(data.seed) ? { seed:data.seed+attempt } : {}) },
    }),
  }).catch(error => {
    throw new Error(error.name === 'TimeoutError' ? 'Generation took too long. Try again with a shorter brief.' : 'The local model server is unavailable. Start the app again.');
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'The local model returned an error.');
  const output = (tuned ? result.response : result.message?.content)?.trim();
  if (!output) throw new Error('The model returned an empty response. Try again.');
  if (result.done_reason === 'length') throw new Error('The output reached the model length limit. Try a shorter brief or duration.');
  const parsed = JSON.parse(output);
  if (directorMode) {
    const people = /\b(?:child|woman|man|bride|groom|fingers?|couple|person|girl|boy|someone|dancer|cyclist|rider|shopkeeper)\b|\b(?:a|the|her|his|their|two) (?:\w+ )?hands?\b/i;
    const visible = output.replace(/\b(?:without|no|exclude) (?:any )?(?:visible )?(?:people|humans|hands|faces|fingers|person)(?:,? (?:and |or )?(?:people|humans|hands|faces|fingers|person))*/gi,'');
    const invalid = (solo && people.test(visible)) ||
      (spin && /\b(?:droplets?|ripples?|splash(?:es)?)\b/i.test(output) && !/water|rain|river|droplet|ocean|pond|lake|beach|splash|ripple/i.test(JSON.stringify([data.brief,data.selected,data.feedback]))) ||
      (/lid closed/i.test(data.brief) && /(?:falls?|flows?|drips?|pours?|spills?) into the (?:\w+ ){0,2}(?:tin|jar|bottle|box|container)\b|lid (?:lifts|opens)/i.test(output)) ||
      (/\bring\b/i.test(data.brief) && /\bclosure\b|opening or closing/i.test(output));
    if (invalid && attempt<2) return generate(data,runtime,attempt+1);
    if (invalid) throw Error('The local draft missed a product constraint. Please regenerate.');
    if (windows && parsed.direction) {
      if (parsed.direction.length<50) parsed.direction = data.format + ', ' + duration + 's. ' + data.brief;
      if (spin && parsed.shots?.length && !/\b(?:spins?|spinning|rotat\w*|revolv\w*)\b/i.test(parsed.shots.join(' '))) {
        parsed.shots[0] += ' Begin a slow, continuous turn of the entire product on a concealed support, starting in profile.';
        parsed.shots[Math.floor(parsed.shots.length/2)] += ' Continue the same turn into a three-quarter view, with all parts moving as one.';
        parsed.shots[parsed.shots.length-1] += ' Ease the rotation to a stop for the final hold.';
      }
    }
  }
  if (tuned && (windows ? parsed.shots?.some(s => s.length < 35) :
    task === 'concepts' ? !completeConcepts(parsed.concepts) : (parsed.prompt?.trim().length || 0) < 180)) {
    if (runtime==='ad-prompt-studio:qlora-v4'||process.env.STUDIO_STRICT === '1') throw Error('Incomplete output, fallback disabled');
    return generate(data,'qwen3:4b');
  }
  if (task !== 'concepts') {
    if (windows) return { prompt: formatVideo(parsed, windows) };
    if (typeof parsed.prompt !== 'string' || !parsed.prompt.trim()) throw new Error('The model returned an empty prompt. Try again.');
    return { prompt: parsed.prompt.trim() };
  }
  const { concepts } = parsed;
  if (!completeConcepts(concepts)) {
    throw new Error('The model did not return three complete concepts. Generate again.');
  }
  return { concepts };
}

async function approve(data) {
  let prompt = messagesFor(data);
  const isConceptSet = data.task === 'concepts';
  if (isConceptSet && !completeConcepts(data.concepts)) throw new Error('Generate and review a full concept set first.');
  const content = isConceptSet ? JSON.stringify({ concepts: data.concepts }) : String(data.prompt || '').trim();
  if (!content || content.length > 24000) throw new Error('Enter a completed prompt before approving.');
  const { duration } = briefFrom(data);
  if(model==='ad-prompt-studio:qlora-v4'){
    const d=personal({...data,...briefFrom(data)});
    if(isConceptSet){
      const rows=data.concepts.map(idea=>{
        const input=pitch({...d,avoid:d.avoid.slice(-7)});
        d.avoid.push(signature(idea));
        return JSON.stringify({prompt:input,completion:[{role:'assistant',content:JSON.stringify(idea)}]});
      });
      await appendFile(file('approved-examples.jsonl'),rows.join('\n')+'\n');
      return {saved:true};
    }
    if(duration){
      prompt=film(d,videoWindows(duration,data));
      if(data.task==='revise')prompt.push({role:'assistant',content:String(data.previousPrompt||'')},{role:'user',content:String(data.feedback||'')});
    }else prompt=messagesFor({...data,brief:d.brief+' '+d.style});
  }
  let completion = isConceptSet ? content : JSON.stringify({ prompt: content });
  if (!isConceptSet && duration) {
    const sections = content.split(/\n{2,}(?:Shot \d+(?:\.\d+)?s–\d+(?:\.\d+)?s\n|Grade and sound\n)/);
    const windows = videoWindows(duration, data);
    if (sections.length !== windows.length + 2) throw new Error('Keep the shot and Grade and sound headings when saving a training example.');
    completion = JSON.stringify({ direction: sections[0], shots: sections.slice(1, -1), finishing: sections.at(-1) });
  }
  await appendFile(file('approved-examples.jsonl'), JSON.stringify({
    prompt,
    completion: [{ role: 'assistant', content: completion }],
  }) + '\n');
  return { saved: true };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const { action, data } = await readBody();
    if (action !== 'generate' && action !== 'approve') throw new Error('Unknown model action.');
    console.log(JSON.stringify(await (action === 'generate' ? generate(data) : approve(data))));
  } catch (error) {
    console.log(JSON.stringify({ error: error.message }));
    process.exitCode = 1;
  }
}
