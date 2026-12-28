// The story, line by line. Two people who grew up in the same children's home, one city, and a notebook full of other people's debts.
// A line is [who, words, how]. "me" is the player and is recorded twice, once for each voice.
export type Line = [who: string, en: string, how?: 'warm' | 'hard' | 'joke' | 'low' | 'scared' | 'sad'];
export type Scene = { /** played when the job is taken */ open: Line[]; /** phone calls, by the step they belong to */ calls: Record<number, Line>; /** played when it is won */ close: Line[] };
export const PROLOGUE: Line[] = [
  ['nour', 'Bed nine, bed ten. That was us. Nine years sharing one wall and one window.', 'low'],
  ['nour', 'I got out first. I came to the coast, and I sent you one postcard with four words on it.', 'low'],
  ['nour', 'Come. Bring nothing. Hurry.', 'warm']];
export const ARRIVAL: Line[] = [
  ['nour', 'You actually brought a bag. I said nothing.', 'joke'], ['me', 'It is a small bag.', 'joke'],
  ['nour', 'Go and see Hassan at the coffeehouse. He feeds strays. He fed me.', 'warm'], ['me', 'And you?'],
  ['nour', 'I drive for people. Tonight I am driving away from some of them. Welcome to Freedom City, Bags.', 'joke']];
export const SCRIPT: Record<string, Scene> = {
  m1: { open: [
      ['hassan', 'So you are the one from bed ten. Nour told me you eat like a horse and never complain.', 'warm'], ['me', 'Half of that is true.', 'joke'],
      ['hassan', 'The place fills up tonight and I am out of coffee. The van is late, and the van is always late.'], ['me', 'Where is the coffee now?'],
      ['hassan', 'At the depot. Three sacks. Bring them back and you have a job, a bed and all the tea you can drink.', 'warm']],
    calls: { 0: ['hassan', 'East side, by the trucks. If a man called Rami asks, you are my nephew.'], 2: ['nour', 'You are carrying beans, Bags. I am so proud I could cry.', 'joke'] },
    close: [['hassan', 'Three sacks, and not one with a hole in it. You are hired.', 'warm'], ['me', 'Who was that man at the back table? He never touched his tea.'], ['hassan', 'Nobody. He comes on the first of the month and he writes in a little book. Leave him be.', 'low']] },
  m2: { open: [
      ['sayed', 'Thirty one years I run this workshop. Thirty one years, and today a boy steals a customer’s car with my own spanner on the seat!', 'hard'], ['me', 'Did you call the police?'],
      ['sayed', 'The police? They would ask me why the owner has three number plates. No. You will ask the boy to stop.', 'low'], ['me', 'And if he does not stop?'], ['sayed', 'Then ask with your bumper.', 'joke']],
    calls: { 0: ['nour', 'I hear you are chasing people now. Stay close behind him, brake late, and he will run out of ideas.'], 1: ['sayed', 'He stopped? Ha! Is my spanner still there?', 'joke'] },
    close: [['sayed', 'The car, the plates, the spanner. You have good hands.', 'warm'], ['me', 'The boy said he owed money to a man with a notebook.'], ['sayed', 'Then he was stealing for his life. Do not say that name in here. Half this street is in that book.', 'low']] },
  m3: { open: [
      ['nour', 'Look at that light. Twenty minutes, and it is gone until tomorrow.', 'warm'], ['me', 'You called me here to look at the sunset?'],
      ['nour', 'I called you here to race it. I film drivers. The clips bring clients, the clients bring money, and money buys us both out of here.'], ['me', 'Out of where? I have only just arrived.', 'joke'],
      ['nour', 'Every light on the corniche, in order, no stopping. Drive like somebody is watching. I will be.', 'joke']],
    calls: { 0: ['nour', 'Camera is rolling. Do not look at me. Fine, look at me once.', 'joke'], 1: ['nour', 'Oh, that was beautiful. I need a coffee and you need new tyres.', 'warm'] },
    close: [['nour', 'Forty thousand people have watched it already. One of them is Tarek.'], ['me', 'Who is Tarek?'], ['nour', 'The door to everything. Listen. Hassan is in the notebook, Bags. A hundred and twenty thousand. He borrowed it for me.', 'sad'], ['me', 'Then we pay it back.'], ['nour', 'Nobody ever finishes paying that man.', 'low']] },
  m5: { open: [
      ['tarek', 'So you are the one from the video. Everybody in that video has a friend who says they can drive.', 'joke'], ['me', 'I did not come to talk about it.', 'hard'],
      ['tarek', 'Good. Up there I have a road with no city under it. Level two. People with better cars than yours have gone home in taxis.'], ['me', 'And if I finish?'],
      ['tarek', 'Then people who never answer their phones will answer yours.', 'low']],
    calls: { 0: ['nour', 'Do not lift on the ramp. Whatever your stomach says, do not lift.', 'hard'], 1: ['tarek', 'I had money against you. Come back down, I want to shake your hand.', 'warm'] },
    close: [['tarek', 'I lost two thousand on you, and I enjoyed every second.', 'joke'], ['me', 'You promised me a name.'], ['tarek', 'Vargas. He lives across the bay, on Puerto Azul. He buys debts the way other men buy watches. And he knows yours.', 'low']] },
  m6: { open: [
      ['sayed', 'Three shops paid them this week. Three, in my own street!', 'hard'], ['me', 'Paid who?'],
      ['sayed', 'Collectors. The notebook changed its rules, and now everybody pays twice. They hit the boy from the bakery. He is fifteen.', 'sad'], ['me', 'Where do they sleep?', 'hard'],
      ['sayed', 'At the mill yard. Take this. I hoped I would never give it to anyone.', 'low']],
    calls: { 0: ['nour', 'I am parked two streets away with the engine running. Say the word.'], 2: ['nour', 'Two cars just left for the depot road. That is the rest of them. Go!', 'hard'], 4: ['sayed', 'The big one is running! Do not let him reach the bridge!', 'hard'], 6: ['sayed', 'The whole street is standing outside. Come home.', 'warm'] },
    close: [['sayed', 'Listen to that. Nobody has sung in this street since my wife died.', 'warm'], ['me', 'They will send others.'], ['sayed', 'Of course they will. But now they will send them to you.', 'low']] },
  m7: { open: [
      ['samira', 'The plane is forty years old, the bay is wide, and the crate stays shut. Can you live with that?'], ['me', 'Who is it for?'],
      ['samira', 'A man called Vargas. Your face just changed. Good, so you know what it costs.', 'low'], ['me', 'I want to see his notebook.', 'hard'],
      ['samira', 'Then keep the nose level, land slowly, and smile when he opens the door.', 'joke']],
    calls: { 0: ['samira', 'She pulls to the left. So do I. You will get used to it.', 'joke'], 1: ['nour', 'You are flying. You, who were sick on the school bus!', 'joke'], 2: ['samira', 'There is the island. Throttle back, long and low. Kiss the ground, do not punch it.'], 4: ['samira', 'That is not a welcome party. Get behind something!', 'scared'], 5: ['samira', 'I knew you would make it. Almost knew.', 'warm'] },
    close: [['samira', 'So? Did you see him?'], ['me', 'He gave me tea. He knew my name, and he knew my bed number.', 'low'], ['samira', 'That is how he does it. He makes you feel expected.', 'low'], ['me', 'He said Hassan’s debt has a new price. One job. Then another.', 'hard']] },
  m4: { open: [
      ['shady', 'I have two buyers at two ends of the city. They only talk if somebody shakes both their hands within the same hour. Do not ask. Rich people are strange.', 'joke'], ['me', 'What are we selling?'],
      ['shady', 'Pages. Somebody photographed eleven pages of a certain notebook.', 'low'], ['me', 'Nour.'], ['shady', 'I never said Nour. Did I say Nour? I have a bad feeling, and my feelings are never wrong. Only my timing.', 'scared']],
    calls: { 0: ['shady', 'Smile, shake hands, do not count anything in front of them.'], 1: ['shady', 'Blue lights! It is a trap! Run, run, run!', 'scared'], 2: ['nour', 'I have Shady on the back seat and he is crying. Meet us at the laundry.'] },
    close: [['shady', 'Six years I kept this laundry clean. Well, not clean.', 'joke'], ['me', 'Who knew about the meeting?', 'hard'], ['shady', 'Me, you, Nour. And the man who wrote the pages. He let them out so he could see who came running.', 'low'], ['nour', 'So now he has seen us.', 'low']] },
  m8: { open: [
      ['shady', 'Nefertiti Street. Six glass cases, one sleepy guard, and a door that sticks.'], ['me', 'Since when do you rob jewellers?'],
      ['shady', 'Since Vargas took everything I own. He sent a price, all of us for one bag of stones. You smash, you grab, you run to the pier.', 'sad'], ['nour', 'I will have the boat warm. Two minutes, Bags. Not three.', 'hard']],
    calls: { 0: ['nour', 'Walk in like you are buying a ring. For me. I like the big ones.', 'joke'], 1: ['shady', 'That is the alarm. Everything you can carry, now!', 'scared'], 2: ['nour', 'I can see you on the corniche. So can everybody else. Faster!', 'hard'], 3: ['nour', 'Do not stop. The sea is the one road they did not close.'], 5: ['shady', 'It is quiet. I love quiet. Bring it to the laundry.', 'warm'] },
    close: [['shady', 'Look at them. I feel sick. I feel wonderful.', 'joke'], ['nour', 'He called while you were driving. The stones only pay the interest.', 'low'], ['me', 'Then we stop paying him.', 'hard'], ['nour', 'Say that again.', 'warm']] },
  m9: { open: [
      ['vargas', 'Bed ten. Sit. Ten years I have looked at that bank across the water, and tomorrow it will look back at us.', 'warm'], ['me', 'And after that, we are finished?', 'hard'],
      ['vargas', 'After that I tear out one page. Hassan sleeps, the girl sleeps, you sleep.', 'low'], ['me', 'You could have said no to him. He is an old man with a coffeehouse.', 'sad'],
      ['vargas', 'I never say no to anyone. That is the whole business. Forty seconds for the vault, then the plane. Do not be a hero.', 'hard']],
    calls: { 0: ['nour', 'The truck is behind the workshop. Sayed painted it himself. He is very proud.', 'joke'], 1: ['nour', 'I will be on the radio the whole way. If I say leave, you leave.', 'hard'], 2: ['nour', 'Forty seconds. Breathe. Watch the door, not the money.', 'low'], 3: ['nour', 'Those are not police. Somebody paid for those men. Somebody knew!', 'scared'], 4: ['nour', 'Every siren in the city, and all of it is for you. Go, go!', 'hard'], 5: ['samira', 'She is fuelled and she is grumpy. Bring my plane back.', 'joke'] },
    close: [['vargas', 'Beautiful. I could weep.', 'warm'], ['me', 'The page.', 'hard'], ['vargas', 'Ah. You see, a page is only paper. What I bought is you.', 'low'], ['me', 'Then you overpaid.', 'hard']] },
  m10: { open: [
      ['nour', 'Hassan is not answering. Two black cars outside the coffeehouse, and Vargas is in one of them.', 'scared'], ['me', 'He came himself?'],
      ['nour', 'He came to close the account. Bags, listen. I have the notebook. Samira took it from his desk while he was watching you. It is under my seat.', 'low'], ['me', 'All of it?'],
      ['nour', 'Every name in this city. Go and get our old man. I will bring the matches.', 'hard']],
    calls: { 0: ['hassan', 'Stay back, child! There are too many of them!', 'scared'], 2: ['nour', 'A second car, end of the street. Stand your ground!', 'hard'], 3: ['nour', 'He is running. After everything, he is running! Do not let him go!', 'hard'], 4: ['me', 'It is over. Tell Hassan to put the kettle on.', 'low'], 5: ['nour', 'Come to the corniche. The light is about to be perfect.', 'warm'] },
    close: [['nour', 'Two hundred and six names. Do you want to light it, or shall I?', 'warm'], ['me', 'Together.', 'warm'], ['nour', 'Bed nine, bed ten.', 'low'], ['me', 'What do we do tomorrow?'], ['nour', 'Anything. That is the whole point of the place, Bags. Look at it. It is ours.', 'warm']] } };
/** how each voice is cast: speaker, pace, pitch */
export const CAST: Record<string, [string, number, number]> = { hassan: ['M5', .98, .93], sayed: ['M2', 1.08, .95], nour: ['F2', 1.08, 1.02], shady: ['M3', 1.14, 1.04], tarek: ['M1', 1.04, 1], samira: ['F1', 1.02, .95], vargas: ['M4', .92, .9], zein: ['M2', 1, 1], police: ['M4', 1.1, 1], me_m: ['M1', 1, .97], me_f: ['F4', 1.02, 1] };
export const NAMES: Record<string, string> = { hassan: 'Uncle Hassan', sayed: 'Usta Sayed', nour: 'Nour', shady: 'Shady', tarek: 'Tarek', samira: 'Captain Samira', vargas: 'Vargas', me: 'You' };
/** what a recording is filed under */
export const spoken = (who: string, en: string, female = false) => (who === 'me' ? (female ? 'me_f|' : 'me_m|') : who + '|') + en;
