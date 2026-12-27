// The solo campaign: ten chapters in three acts, told through the missions in catalog.ts.
import { MISSIONS, KEY_NPCS } from './catalog.ts'; import * as W from './world.ts';
export type Chapter = { id: string; act: number; hook: string };
export const ACTS = ['Nobody', 'A name in the street', 'The city is yours'];
export const STORY: Chapter[] = [
  { id: 'm1', act: 0, hook: 'You arrived with a bag and fifteen hundred pounds. Uncle Hassan needs a pair of hands.' },
  { id: 'm2', act: 0, hook: 'Hassan told his friends about you. Usta Sayed has lost a car, and he is not calling the police.' },
  { id: 'm3', act: 0, hook: 'Nour films the city at night. She needs a driver who does not ask why.' },
  { id: 'm5', act: 1, hook: 'Everybody who matters drives for Tarek first. The Sky Track is how he says hello.' },
  { id: 'm6', act: 1, hook: 'Somebody is squeezing the shops in Sayed’s street. He asked for you by name.' },
  { id: 'm7', act: 1, hook: 'Captain Samira flies things that nobody writes down. One crate, one island, one man called Vargas.' },
  { id: 'm4', act: 1, hook: 'Shady heard you came back from the island alive. He has two buyers and a bad feeling.' },
  { id: 'm8', act: 2, hook: 'The trap cost Shady everything. Six glass cases on Nefertiti Street would fix that.' },
  { id: 'm9', act: 2, hook: 'Vargas has watched one bank for ten years. Now he has somebody who can walk into it.' },
  { id: 'm10', act: 2, hook: 'Vargas kept the money and sent his men to the one place that ever welcomed you. Hassan is alone.' }];
export const missionOf = (id: string) => MISSIONS.find(m => m.id === id)!;
/** index of the next chapter, or STORY.length when the campaign is finished */
export const chapterAt = (done: string[]) => { const i = STORY.findIndex(c => !done.includes(c.id)); return i < 0 ? STORY.length : i; };
export const nextMission = (done: string[]) => { const c = STORY[chapterAt(done)]; return c && missionOf(c.id); };
/** where the person who gives a chapter usually is */
export const giverAt = (key: string): [number, number] => { const k = KEY_NPCS[key]; if (k.pos) return [k.pos[0], k.pos[1]]; const p = W.placeById[k.place!]; return W.toWorld(p, 0, p.d / 2 + 1.5) as [number, number]; };
