export const worlds = {
  orbit:'A miniature observatory dome opens onto stars. Echo a round or luminous detail in the sky.',
  petals:'A night garden. A breeze parts two pale magnolia petals to frame a delicate detail.',
  duet:'A pop-up invitation unfolds into two facing paper birds for a romantic gift.',
  rain:'A train compartment in rain. An old station clock appears beyond the wet window. Everything inside stays dry.',
  sail:'At a seaside loft, a sail fills with wind and clears the horizon. Echo a curve or color of the sea.',
  loom:'A weaving studio. A shuttle crosses a loom and lays a final line of thread. Echo texture or a linear detail.',
  ridge:'A dune at sunrise beyond glass. Wind takes sand off a ridge to reveal a contrasting contour.',
  stage:'Theatre wings part on a miniature stage. Frame the silhouette in a proscenium.',
  fold:'A concertina city of folded paper opens into a sunlit street. Echo crisp edges or a rectangular form.',
  vinyl:'A record coasts to rest beside the product in a listening room. Match grooves or a circular detail.',
  orchard:'A citrus branch springs up after a ripe fruit drops into a canvas sling. Echo color or a rounded detail.',
  eclipse:'In a kinetic sculpture gallery, a copper disc swings across a frosted sun. Reveal a fine outline in profile.'
};
export function design(brief,keys) {
  return [{role:'system',content:'Direct an object-only commercial. Choose three different available sets in order of relevance. Name a short poetic film for each. In detail copy a short visible noun phrase from the brief exactly. In link describe one precise visual relationship between it and the set. Preserve product facts. Return JSON in English.'},
    {role:'user',content:JSON.stringify({brief,sets:Object.fromEntries(keys.map(k=>[k,worlds[k]]))})}];
}
export function closeup(brief,set,detail) {
  return [{role:'system',content:'Photograph one real product detail for a commercial. Write one precise sentence of close-up cinematography in English. Use a specific light modifier and its visible effect on that detail. No camera motion, extra features, people, text or claims. Return JSON with key lighting.'},
    {role:'user',content:JSON.stringify({brief,set:worlds[set],detail})}];
}
