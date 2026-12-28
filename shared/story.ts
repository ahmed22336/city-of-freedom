// The solo campaign: ten chapters in three acts, told through the missions in catalog.ts.
import { MISSIONS, KEY_NPCS } from './catalog.ts'; import * as W from './world.ts';
export type Chapter = { id: string; act: number; hook: string };
export const ACTS = ['One bag', 'The notebook', 'Paid in full'];
export const STORY: Chapter[] = [
  { id: 'm1', act: 0, hook: 'One bag, one postcard, one name. Uncle Hassan feeds strays, and tonight he needs a pair of hands.' },
  { id: 'm2', act: 0, hook: 'Usta Sayed has lost a car he cannot report. The boy who took it is running from something worse.' },
  { id: 'm3', act: 0, hook: 'Nour races the sunset for a living. She has a secret to tell you when the light is gone.' },
  { id: 'm5', act: 1, hook: 'A hundred and twenty thousand pounds. To earn that kind of money you need Tarek, and Tarek needs convincing.' },
  { id: 'm6', act: 1, hook: 'The notebook changed its rules. In Sayed’s street, everybody now pays twice.' },
  { id: 'm7', act: 1, hook: 'The man with the notebook lives across the bay. Captain Samira is flying a crate to his front door.' },
  { id: 'm4', act: 1, hook: 'Somebody photographed eleven pages. Shady has two buyers and a bad feeling.' },
  { id: 'm8', act: 2, hook: 'The trap cost Shady everything. Six glass cases on Nefertiti Street would pay the interest.' },
  { id: 'm9', act: 2, hook: 'Vargas will tear out one page for one bank. Nobody believes him. You go anyway.' },
  { id: 'm10', act: 2, hook: 'What he bought was you. Now he has come to the one place that ever took you in.' }];
export const missionOf = (id: string) => MISSIONS.find(m => m.id === id)!;
/** index of the next chapter, or STORY.length when the campaign is finished */
export const chapterAt = (done: string[]) => { const i = STORY.findIndex(c => !done.includes(c.id)); return i < 0 ? STORY.length : i; };
export const nextMission = (done: string[]) => { const c = STORY[chapterAt(done)]; return c && missionOf(c.id); };
/** where the person who gives a chapter usually is */
export const giverAt = (key: string): [number, number] => { const k = KEY_NPCS[key]; if (k.pos) return [k.pos[0], k.pos[1]]; const p = W.placeById[k.place!]; return W.toWorld(p, 0, p.d / 2 + 1.5) as [number, number]; };
