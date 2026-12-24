"""Who and what is in the pictures of 末班车守则. Everyone is an invented adult described in words; no real person is named or used as a reference."""
PORTRAIT = "film still, waist up shot, upper body, arms down, {}, facing camera, neutral, mouth closed, soft side light, plain grey backdrop, space around"
STAGED = "cinematic film still, {}, dim cold white light, deep shadows, photorealistic, film grain"
PEOPLE = {
 'yu': '26 year old Chinese woman, black hair tied back in a low ponytail, pale oval face, sharp watchful eyes, bare natural face, charcoal grey wool coat over black turtleneck',
 'qing': '26 year old Chinese woman, long wavy dark brown hair, warm bright eyes, gentle natural face, deep red wool coat, cream knitted scarf',
 'shen': '42 year old Chinese woman, neat jaw length black hair with side part, elegant calm kind face, faint smile lines, beige trench coat, silver chain necklace',
 'tao': '25 year old Chinese woman, honey brown dyed hair in two loose low pigtails, rosy makeup, big round eyes, pink jacket with cream fluffy collar, white top',
 'bei': '22 year old Chinese man, soft messy black hair with fringe, gentle tired eyes, slim boyish face, yellow hooded rain jacket, grey shirt',
 'gu': '34 year old Chinese man, slicked back black hair, sharp jaw, arrogant handsome face, dark grey tailored suit, burgundy shirt, open collar',
 'zhou': '54 year old Chinese man, greying buzz cut, heavy bags under eyes, ruddy weathered broad face, stubble, worn brown leather jacket, dark sweater',
 'qin': '63 year old Chinese man, thin grey hair combed back, kind deeply wrinkled narrow face, navy blue railway uniform jacket, white shirt, dark tie, small badge',
}
CAR = "modern subway train car interior at night, steel poles, blue bench seats along both sides"
PLACES = {
 'train': f'empty {CAR}, cool fluorescent light, dark windows, looking down the aisle',
 'traindark': f'empty {CAR}, lights off, only a dim red emergency lamp, very dark',
 'car4': f'empty old {CAR}, dark, one flickering tube light at the far end, dirty floor, eerie',
 'cab': 'driver cab of a modern subway train, control desk with small glowing buttons, dark tunnel ahead through windscreen, empty',
 'platform': 'modern Chinese subway platform at night, empty, train with open doors, warm light inside',
 'platformday': 'open air train station platform at sunrise, pale pink and blue sky, wide view, city skyline, empty, soft light',
 'hospital': 'small simple nursing home room, one bed, pale green wall, window, soft early morning light, empty',
 'tunnel': 'long dark round concrete subway tunnel, two rails, small lamps along the wall, empty, nobody',
 'tunnel_go': 'view from the front of a speeding subway train in a dark tunnel, motion blur, streaks of light, rails',
 'pass': 'bright empty subway platform seen through a train window, strong horizontal motion blur, nobody',
 'ghost': 'abandoned dark subway station platform seen through a train window, dust, broken tiles, old benches, dim green light, nobody',
 'depot': 'subway train depot hall at night, rows of parked trains, wet floor, dim lamps, nobody',
 'police_room': 'bare police interview room, table with papers and a pen, two chairs, single lamp, nobody',
 'headlight': 'dark round subway tunnel, two blinding bright white headlights of an oncoming works train far ahead, lens flare, rails',
 'stopped': 'dark round subway tunnel, no platform, a yellow maintenance train with two bright headlights standing very close, front view, smoke, rails',
 'clinic_road': 'narrow street in a small Chinese town at dawn, old white tiled three storey clinic building, tangled electric wires, parked scooters, pale light, nobody',
 'hospital_window': 'sunrise seen through a window with thin white curtains, dark room, warm golden first light, small Chinese town rooftops',
 'door4': 'closed grey metal door with a small dark window at the end of a subway train car, number 4 on the wall, dim cold light, nobody',
 'door4_open': 'half open metal door at the end of a subway train car, pitch black darkness beyond it, dim cold light, nobody',
}
YU = "young Chinese woman with black low ponytail, charcoal grey wool coat"
QING = "young woman with long wavy brown hair, bright red wool coat"
SHEN = "middle aged Chinese woman with short jaw length black hair, beige trench coat"
TAO = "young Chinese woman with brown pigtails, pink jacket with cream fluffy collar"
BEI = "young Chinese man with messy black hair, yellow hooded rain jacket"
GU = "Chinese man with slicked back black hair, dark grey suit, burgundy shirt"
ZHOU = "older Chinese man with grey buzz cut, brown leather jacket"
QIN = "old Chinese man with grey hair, navy blue uniform"
SCENES = {
 'seven': f'seven strangers sitting far apart in a subway train car at night, wide shot from the end of the aisle, a woman in pink jacket, a man in yellow jacket, a man in black suit, a woman in beige coat, everyone looking down',
 'board': f'back view of {YU}, standing on an empty subway platform at night in front of open train doors, bright light inside the train',
 'handle': f'{GU}, angry, pulling a red emergency handle on the wall of a subway train car, side view, waist up',
 'qin_walk': f'back view of {QIN} and cap, holding a flashlight, walking down the aisle of a dim subway train car toward a dark door',
 'empty': f'back view of {YU}, sitting alone on a blue bench in an empty subway train car, dark window beside her',
 'group': 'group of frightened Chinese passengers standing close together in a subway train car, a young woman in fluffy pink jacket, a man in black suit, an older man in brown leather jacket, a woman in beige trench coat, all staring at something',
 'tao_live': f'{TAO}, holding a smartphone on a selfie stick, sitting in an empty subway train car at night, face lit by the phone',
 'red_platform': f'a lone woman with long hair in a bright red coat standing still on a dark abandoned subway platform, seen from far away through a train window, face in shadow, eerie',
 'gu_smash': f'{GU}, furious, shouting, fist raised at a loudspeaker on the ceiling of a subway train car, low angle',
 'surround': f'high angle, {YU}, standing in the middle of a subway train car, head down, surrounded by four people, a man in black suit, a woman in pink, a woman in beige coat',
 'yu_stand': f'{YU}, standing alone in the aisle of a subway train car, facing camera, cold determined face, waist up, cold light from above',
 'sisters': f'two young Chinese women laughing together at a small home dining table with a birthday cake with candles, one with long wavy brown hair in red sweater, one with black ponytail, warm amber light, evening',
 'booth': f'young Chinese woman with long wavy brown hair, red sweater, headphones, speaking into a studio microphone in a small recording booth, warm light, side view',
 'qing_cake': f'{QING}, cream scarf, smiling, holding a white cake box with ribbon, standing in a subway train car at night, warm amber light',
 'gu_drunk': f'drunk {GU}, grabbing the wrist of a frightened young woman in fluffy pink jacket, subway train car at night, warm amber light',
 'group_past': 'passengers on a subway train at night looking away, turning their heads, an older man in brown jacket, a young man in yellow jacket looking at the floor, warm amber light',
 'gu_shove': f'{GU}, pushing a woman in a bright red coat away from him, she falls backwards toward a steel pole, subway train car, motion blur, warm amber light',
 'red_fall': f'{QING}, lying unconscious on the floor of a subway train car, hair covering her face, white cake box beside her, seen from above, warm dim light',
 'shen_kneel': f'{SHEN}, kneeling on the floor beside a woman in a bright red coat lying still, feeling her wrist, subway train car, warm dim light',
 'red_eyes': f'close-up of {QING}, lying on the floor of a dark train car, weak, eyes open looking up at camera, one hand reaching out, dim light',
 'qin_meet': f'{QIN}, sitting on a bench opposite {YU}, small noodle shop at night, serious talk, warm light, side view',
 'run': f'back view of {YU}, running down the aisle of a subway train car, motion blur, cold light',
 'qin_floor': f'{QIN}, lying unconscious on the floor of a train driver cab, eyes closed, dim blue light, seen from above',
 'whisper': f'close side view, {BEI}, leaning to whisper into the ear of a {YU}, subway train car, dark, tense',
 'bei_tied': f'{BEI}, sitting on the floor of a subway train car, hands tied to a steel pole with a scarf, head down',
 'yu_enter': f'back view of {YU}, stepping through a metal door into a pitch black train car',
 'yu_dark': f'{YU}, crouching in a pitch black train car, holding up a phone flashlight, scared face lit by it',
 'yu_knock': f'{YU}, seen through the small dirty window of a metal door, desperate, hand pressed flat on the glass, dark',
 'untie': f'{TAO}, kneeling, untying the hands of a {BEI}, subway train car',
 'light_gap': 'pitch black train car, a metal door being forced open, bright line of light through the gap, several hands of different people gripping the edge of the door',
 'shen_cab': f'{SHEN}, standing in a dark train driver cab, faint smile, lit from below by the control panel, seen through a glass door',
 'shen_ghost': f'{SHEN}, standing alone on a dark abandoned subway platform, one hand raised waving, dim green light, seen from a train window',
 'handle_line': f'{ZHOU}, reaching up with one arm to grip a red emergency handle on the wall of a subway train car, determined, side view',
 'dawn_doors': 'silhouettes of six people stepping out of open subway train doors onto an elevated platform at dawn, soft pink light, seen from behind, hopeful',
 'shen_gate': f'back view of {SHEN}, pounding with both fists on a closed grey metal roller shutter in a dark abandoned subway station',
 'police_shen': f'{SHEN}, head down, walking between two Chinese police officers in dark uniform, subway station entrance at dawn, blue light',
 'bei_carry': f'{BEI}, carrying an unconscious woman in a bright red coat on his back, running through a dark subway depot at night, rain, amber lamps',
 'bei_deliver': f'back view of {BEI}, helmet, riding a delivery scooter through a rainy Chinese city street at night, warm bokeh lights',
 'hospital_bed': f'young Chinese woman with short dark hair asleep in a nursing home bed, white blanket, {YU}, sitting beside holding her hand, soft dawn light',
}
PROPS = {
 'rules': 'one blank sheet of old white paper taped with four strips of tape to a grey metal train door, front view, centered, flat, dim cold light',
 'speaker': 'round metal loudspeaker grille in the ceiling of a subway train car, close up, dim cold light, dust',
 'cap': 'one old navy blue peaked railway conductor cap with black shiny visor and gold band lying on the grey floor of a subway train car, close up, low angle',
 'ticket': 'one plain blank beige cardboard card held between finger and thumb, nothing printed on it, empty surface, front view, close up, dark blurred subway train interior background',
 'bag': 'personal things spilled on a grey floor, one red lipstick, a bunch of silver keys, one red marker pen, a pack of tissues, seen from above, close up',
 'badge': 'one blank white plastic ID card with a navy neck strap lying on a grey floor, the card large in the centre, seen from above, close up',
 'coat': 'bright red long wool coat on a white faceless shop mannequin with a long black wig, standing on a dark abandoned subway platform',
 'cake': 'two empty white dinner plates on a bare dark wooden kitchen table beside a window, cold blue early dawn light, nothing else on the table, lonely, close up',
 'cake2': 'small white birthday cake with one lit candle on a bedside table in a hospital room, soft dawn light, close up',
 'statements': 'a stack of old typed paper documents in a brown folder on a noodle shop table, warm lamp light, close up',
 'panel': 'smashed train control desk, cracked plastic, broken buttons, torn cables hanging out, burnt, close up',
 'schedule': 'blank white paper sheet on a clipboard hanging on a metal wall in a train cab, front view, centered, dim light',
 'wristband': 'white plastic hospital wristband with a wide blank white label lying flat on a grey metal floor, seen from above, close up',
 'phone_broken': 'smashed smartphone with shattered black screen lying on the grey floor of a train, close up, seen from above',
 'chain_floor': 'thin snapped silver chain without pendant lying loose on a dark dirty metal floor, glinting in a flashlight beam, macro',
 'chain_hand': 'macro close up of an open palm of one hand, a thin delicate broken silver necklace chain lying loosely across the palm, dark blurred subway train background',
 'hands': 'many hands of different people together prying at the edge of a grey metal train door, close up, one pink sleeve, one yellow sleeve, one black suit sleeve, one brown leather sleeve',
 'handle_in': 'red emergency brake handle in a small box on the wall of a subway train car, close up, dramatic light',
 'recorder': "small black digital voice recorder in an old man's wrinkled hand, navy blue uniform sleeve, close up, dim light",
 'hand_rail': "a pale thin woman's hand resting on the metal side rail of a hospital bed, white blanket, soft golden dawn light, close up, macro",
}
AVOID = "illustration, cartoon, anime, 3d render, painting, plastic skin, airbrushed, deformed, extra fingers, text, watermark, logo, celebrity, nude, revealing clothes, blood, gore"
# whose generated face guides a scene. Two people: [name, x0, y0, x1, y1] in fractions of the frame
FACES = dict(handle='gu', tao_live='tao', gu_smash='gu', yu_stand='yu', booth='qing', qing_cake='qing', gu_drunk='gu', shen_kneel='shen', red_eyes='qing', qin_floor='qin', bei_tied='bei', yu_dark='yu', yu_knock='yu', untie='tao', shen_cab='shen', handle_line='zhou', police_shen='shen', bei_carry='bei',
             sisters=[['qing', 0, 0, .5, 1], ['yu', .5, 0, 1, 1]], qin_meet=[['qin', 0, 0, .5, 1], ['yu', .5, 0, 1, 1]], whisper=[['bei', 0, 0, .5, 1], ['yu', .5, 0, 1, 1]], hospital_bed=[['qing', 0, .45, 1, 1], ['yu', 0, 0, 1, .45]])
# three years ago is warm, and the morning is soft: these are not lit like the train
WARM = "cinematic film still, {}, photorealistic, film grain"
WARMSET = "platformday clinic_road hospital_window sisters booth qing_cake gu_drunk group_past gu_shove red_fall shen_kneel qin_meet dawn_doors police_shen bei_carry bei_deliver hospital_bed cake cake2 hand_rail statements".split()
