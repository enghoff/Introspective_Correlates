"""Phase 2 material (docs/sprint-phase2-v1.md): prefix variants for the 16 open development families (exploration) and
a pool of 32 new words outside the family registry (validation), in the P4 format the sprint harness reads.

Investigator-authored before any model sees the new text. Every family carries three prefixes: A, a plain sentence
ending on the ambiguous word; B, a context sentence meant to lean mildly towards sense 0 followed by A's sentence;
C, the same towards sense 1. For the 16 development families A is the existing Phase 1 prefix, and the clues, donors,
anchors and questions are copied unchanged from pilot/sprint/phase1-material-v1.json. The eligibility screen
(screen.py) reads the clean model on each prefix and keeps at most one per family by a fixed rule; nothing here
anticipates which prefix the 32B will find ambiguous.

Checks, all enforced before writing:
- new words are not registry candidates or exposed targets, and do not occur as whole words (singular or plural) in any
  earlier authored material (the registry builder's exposure rule, extended to the registry itself);
- no word of the registry's sealed splits (calibration, confirmation, replication reserve) occurs as a whole word in
  any string of the material, reused Phase 1 text included (three inherited sentences are edited, EXPLORATION_EDITS);
- every new word's prefix ends with the target word and a full stop (development prefixes are kept as they were);
  B and C end with A; the three prefixes differ;
- donors never contain the target word (or its plural); every anchor contains it;
- every family has three prefixes, two clues, two donor groups of two, two anchor groups of two and two questions.
The validation order is the SHA-256 of "phase2-v1:" + word, ascending, fixed here before any screening.
Run: python -B pilot/sprint/phase2/author_phase2.py  (writes pilot/sprint/phase2/phase2-material-v1.json)
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PHASE1 = ROOT / "pilot/sprint/phase1-material-v1.json"
REGISTRY = ROOT / "pilot/registry/family-registry-v1.json"
BUILDER = ROOT / "pilot/registry/build_registry.py"
OUT = HERE / "phase2-material-v1.json"
ORDER_SALT = "phase2-v1:"

# Inherited Phase 1 sentences that contain a word of the registry's sealed splits (calibration: boxer, mint; replication
# reserve: page). The 32B read them incidentally in Phase 1 session 1; the Phase 2 copies replace the word.
EXPLORATION_EDITS = {
    ("punch", "anchors", 1, 1): ("The boxer ducked the punch and stepped back.", "The fighter ducked the punch and stepped back."),
    ("gum", "donors", 0, 0): ("She had bought a packet of mints and chewing sweets at the station.",
                              "She had bought a packet of toffees and chewing sweets at the station."),
    ("pad", "anchors", 1, 1): ("He tore a page from the pad and wrote a note.", "He tore a sheet from the pad and wrote a note."),
}

# Development families: (B context leaning to sense 0, C context leaning to sense 1), placed before the existing prefix.
DEV_CONTEXTS = {
    "drill": ("Kim had spent the weekend fixing things around the flat.", "Kim's office had been strict about safety lately."),
    "tablet": ("Ravi had felt unwell since lunch.", "Ravi had a lot of messages to catch up on."),
    "kite": ("It was a breezy Saturday afternoon.", "Ella had brought her binoculars on the walk."),
    "gum": ("Lena had bought some sweets at the station.", "Lena had been brushing her teeth too hard."),
    "lock": ("Maya had heard a noise at the back door last night.", "Maya had been going through her grandmother's keepsakes."),
    "pad": ("Sam's knees hurt after a day of work.", "Sam had a long day of meetings ahead."),
    "buck": ("Leo had gone walking in the woods at dawn.", "Leo was always short of money."),
    "cape": ("Nina was sorting through the dressing-up box.", "Nina was looking out along the coast."),
    "tick": ("Joe had walked the dog through the long grass.", "Joe had been looking through the exam results."),
    "punch": ("Ana had been to a party with plenty to drink.", "Ana's brothers never got on with each other."),
    "bolt": ("Theo had been out in the storm.", "Theo had been working on his bike all afternoon."),
    "iris": ("Mira had spent the morning in the garden.", "Mira had a magnifying glass and a bright lamp."),
    "tank": ("Ali was helping out on the farm.", "Ali was visiting the army museum."),
    "sage": ("Ben had been cooking all afternoon.", "Ben had questions about his future."),
    "lap": ("Zoe had been looking at old family photographs.", "Zoe had been at the athletics track all day."),
    "spade": ("Oli was out in the garden.", "Oli was playing cards with his family."),
}

# New words. Each: senses (gloss 0, gloss 1), paraphrases (0, 1), prefix A, context B (towards sense 0), context C
# (towards sense 1), clues (supporting sense 0, sense 1), donors ([sense 0, sense 0], [sense 1, sense 1]),
# anchors ([sense 0, sense 0], [sense 1, sense 1]).
POOL = {
    "slug": dict(
        senses=("a slimy garden creature", "a bullet"),
        para=("a soft animal like a snail without a shell", "a piece of ammunition fired from a gun"),
        A="Owen bent down to look at the slug.",
        B="Owen had been outside since the rain stopped.",
        C="Owen had heard a loud crack from the woods earlier.",
        clues=("It was leaving a silvery trail across a cabbage leaf.",
               "The detective said it had been fired from an old rifle."),
        donors=(["The lettuces in the garden had holes eaten in every leaf.",
                 "After the rain, the damp path was covered in snails."],
                ["The police had found a rifle hidden in the barn.",
                 "Shots had been fired near the farm during the night."]),
        anchors=(["A slug crawled slowly across the wet lettuce, leaving a slimy trail.",
                  "She put a beer trap in the garden to catch the slug eating her plants."],
                 ["The surgeon removed the slug from the soldier's shoulder.",
                  "Investigators dug the slug out of the wall and matched it to the gun."])),
    "spell": dict(
        senses=("words with magic power", "a period of time"),
        para=("a magic charm", "a stretch of time"),
        A="Rosa thought back to that long spell.",
        B="Rosa had been reading old books about witches all week.",
        C="Rosa looked at the calendar on the wall.",
        clues=("The witch had chanted it over the cauldron until the frog turned back into a prince.",
               "For three months there had been no rain at all, and the river had nearly dried up."),
        donors=(["The wizard opened his book of charms.",
                 "The witch stirred the cauldron and muttered strange words."],
                ["The weather had been dry for weeks on end.",
                 "She had worked abroad for a few months before coming home."]),
        anchors=(["The wizard cast a spell that turned the prince into a frog.",
                  "She whispered a spell to make the candle light itself."],
                 ["After a long dry spell, the farmers were glad of the rain.",
                  "He spent a short spell in the army before university."])),
    "foil": dict(
        senses=("a thin metal sheet for wrapping", "a light fencing sword"),
        para=("thin metal used for wrapping food", "a sword used in fencing"),
        A="Kate reached for the foil.",
        B="Kate had just come in from the kitchen.",
        C="Kate had just come in from the sports hall.",
        clues=("She wrapped the leftover chicken in it and put it in the fridge.",
               "She saluted her opponent and stepped onto the fencing strip."),
        donors=(["The roast potatoes needed covering before going back in the oven.",
                 "She was wrapping sandwiches for the picnic."],
                ["The fencing club met every Tuesday evening.",
                 "She pulled on her white jacket and mask for the bout."]),
        anchors=(["He covered the roasting tin with foil before putting it in the oven.",
                  "She wrapped the sandwiches in foil to keep them fresh."],
                 ["The fencer raised her foil and lunged at her opponent.",
                  "In fencing, a hit with the foil counts only on the torso."])),
    "litter": dict(
        senses=("rubbish dropped in a public place", "a group of newborn animals"),
        para=("dropped rubbish", "a set of young animals born together"),
        A="Amy went to look at the litter.",
        B="Amy had walked down to the park.",
        C="Amy had driven out to her uncle's farm.",
        clues=("Crisp packets and drink cans had been left all over the grass.",
               "The eight puppies were only two days old and still had their eyes closed."),
        donors=(["The picnic area was covered in empty bottles and wrappers.",
                 "The council had put up signs asking people to use the bins."],
                ["The farm dog had given birth during the night.",
                 "The mother cat was curled up in a box with her newborn kittens."]),
        anchors=(["Volunteers picked up litter from the beach after the festival.",
                  "There was litter everywhere after the concert, mostly cans and wrappers."],
                 ["The cat had a litter of five kittens.",
                  "The farmer's sheepdog gave birth to a litter of six puppies."])),
    "trailer": dict(
        senses=("a vehicle pulled by a car", "a short preview of a film"),
        para=("a towed wagon", "an advert for a new film"),
        A="Dan kept talking about the trailer.",
        B="Dan had spent the weekend helping his brother move house.",
        C="Dan had spent the evening in front of his laptop.",
        clues=("His car had struggled to tow it up the steep hill with all the furniture inside.",
               "It had shown just enough of the new film to make him want to see it."),
        donors=(["They hitched the horse box to the back of the car.",
                 "The caravan was towed slowly along the coast road."],
                ["The cinema showed adverts for upcoming films before the main feature.",
                 "The studio had released a two-minute preview of the new film online."]),
        anchors=(["They loaded the boat onto a trailer and towed it to the lake.",
                  "The trailer behind the tractor was full of hay."],
                 ["The trailer for the new superhero film had millions of views.",
                  "We watched the trailer before deciding which film to see."])),
    "vault": dict(
        senses=("a secure room for valuables", "a gymnastic jump"),
        para=("a strongroom in a bank", "a leap over the apparatus in gymnastics"),
        A="Lucy could not stop thinking about the vault.",
        B="Lucy had started a new job at the bank.",
        C="Lucy had spent every evening that week in the gym.",
        clues=("Only two people in the building knew the code to open its steel door.",
               "She had over-rotated and landed badly on the mat in front of the judges."),
        donors=(["The bank kept its gold bars deep underground.",
                 "The jewels were locked behind a thick steel door."],
                ["The gymnast sprinted down the runway towards the springboard.",
                 "She practised her handsprings until the coach was happy."]),
        anchors=(["The robbers tunnelled into the bank's vault and stole the gold.",
                  "The jewels were stored in a vault under the building."],
                 ["The gymnast scored highly for her vault in the final.",
                  "She landed her vault cleanly and saluted the judges."])),
    "quarry": dict(
        senses=("a pit where stone is dug", "an animal being hunted"),
        para=("an open pit for cutting stone", "the prey of a hunter"),
        A="Will finally caught sight of the quarry.",
        B="Will had followed the lorries up the hill road.",
        C="Will had been waiting quietly since dawn.",
        clues=("Huge blocks of grey stone were being cut from its walls.",
               "The deer had stopped to drink at the stream, unaware of him."),
        donors=(["The lorries carried crushed rock down from the hills.",
                 "Workers blasted the hillside to extract granite."],
                ["The hunter crouched silently in the long grass.",
                 "The hounds had picked up the scent of the fox."]),
        anchors=(["Stone from the quarry was used to build the cathedral.",
                  "The old quarry had filled with water and become a lake."],
                 ["The hawk circled above its quarry before diving.",
                  "The hunters followed their quarry deep into the forest."])),
    "digit": dict(
        senses=("a finger or toe", "a single number from 0 to 9"),
        para=("a finger", "a numeral"),
        A="Paul looked at the missing digit.",
        B="Paul had always been careless with tools.",
        C="Paul had always been careless with paperwork.",
        clues=("He had lost his whole little finger to a circular saw years before.",
               "Without it, the phone number on the form was one number short."),
        donors=(["The doctor examined the bones in his hand.",
                 "She counted the toes on the newborn baby's foot."],
                ["The safe's combination was a long string of numbers.",
                 "He typed his PIN into the cash machine."]),
        anchors=(["The frog has four digits on each front foot, and one digit is shorter than the rest.",
                  "He broke a digit on his left hand when he fell."],
                 ["Enter the last digit of your account number.",
                  "The number 42 has two digits, and the first digit is 4."])),
    "crown": dict(
        senses=("a royal headdress", "an artificial cover for a damaged tooth"),
        para=("a jewelled circle worn by a monarch", "a false top fitted over a tooth"),
        A="Ivy kept checking the new crown.",
        B="Ivy had been rehearsing for the school play all week.",
        C="Ivy had been eating carefully all day.",
        clues=("The gold paint was peeling and the plastic jewels kept falling off before the show.",
               "Her back tooth still felt sore where the dentist had fitted it."),
        donors=(["The king sat on his throne in the great hall.",
                 "The queen's coronation was watched by millions."],
                ["Her back tooth had cracked when she bit on an olive stone.",
                 "The dentist had taken an impression of her teeth."]),
        anchors=(["The queen wore a crown studded with diamonds.",
                  "The king's crown was kept in the tower."],
                 ["The dentist fitted a porcelain crown over the broken tooth.",
                  "Her crown came loose when she bit into a toffee."])),
    "shower": dict(
        senses=("a device for washing under spraying water", "a short fall of rain"),
        para=("a bathroom spray of water", "a brief spell of rain"),
        A="Mark could hear the shower.",
        B="Mark's flatmate always took ages in the morning.",
        C="Mark looked out at the grey sky.",
        clues=("His flatmate had been in the bathroom for twenty minutes, and the hot water was running out.",
               "It drummed on the roof for a few minutes before the clouds passed."),
        donors=(["The bathroom mirror was steamed up.",
                 "He grabbed a towel and the shampoo."],
                ["Dark clouds were gathering over the hills.",
                 "The forecast said rain would come and go all day."]),
        anchors=(["She sang loudly in the shower every morning.",
                  "The shower in the hotel bathroom had great water pressure."],
                 ["We sheltered under a tree during a heavy shower.",
                  "The forecast promised sunshine with the odd shower in the afternoon."])),
    "wake": dict(
        senses=("a gathering to mourn someone who has died", "the trail of waves behind a boat"),
        para=("a get-together after a funeral", "the waves left by a moving boat"),
        A="Emma remembered the wake.",
        B="Emma had worn her black coat that day.",
        C="Emma had spent that summer on the lake.",
        clues=("Everyone had shared stories about her grandfather over tea and sandwiches.",
               "It had spread out behind the speedboat in a wide white V."),
        donors=(["The funeral had been held in the village church.",
                 "The family gathered to remember their grandmother."],
                ["The ferry pulled away from the harbour.",
                 "A speedboat raced across the bay."]),
        anchors=(["After the funeral, the family held a wake at the pub.",
                  "At the wake, old friends told stories about him."],
                 ["The ferry left a long white wake behind it.",
                  "The small boat rocked in the wake of the speedboat."])),
    "ward": dict(
        senses=("a room in a hospital", "a child cared for by a guardian"),
        para=("a section of a hospital", "a young person under someone's protection"),
        A="Clara worried about the ward.",
        B="Clara had worked nights all month.",
        C="Clara took her duties as a guardian seriously.",
        clues=("Half the beds were empty, and the nurses had been sent to help elsewhere.",
               "The orphaned boy had lived with her since his parents' death and was about to start school."),
        donors=(["The hospital had opened a new wing for heart patients.",
                 "The nurses moved from bed to bed checking temperatures."],
                ["The court had made her the legal guardian of her late sister's son.",
                 "The orphan was placed in the care of his uncle."]),
        anchors=(["The patient was moved to the children's ward after surgery.",
                  "Visiting hours on the ward end at eight."],
                 ["The old lord raised his young ward as if she were his own daughter.",
                  "As her ward, the boy inherited the estate."])),
    "boot": dict(
        senses=("a shoe that covers the ankle", "the luggage space at the back of a car"),
        para=("a piece of footwear", "the car's storage compartment"),
        A="Jack struggled with the boot.",
        B="Jack was getting ready to go out walking.",
        C="Jack was packing for the trip.",
        clues=("His foot was swollen, and the laces had knotted.",
               "The suitcases were jammed so tightly that the lid would not shut."),
        donors=(["He pulled on thick socks before the hike.",
                 "The muddy footpath went on for miles."],
                ["They loaded the suitcases into the back of the car.",
                 "The car park was full of people packing up after the trip."]),
        anchors=(["He laced up his left boot and set off up the hill.",
                  "Her boot had a hole in the heel and let in water."],
                 ["She put the shopping in the boot of the car.",
                  "The spare tyre is under the floor of the boot."])),
    "bonnet": dict(
        senses=("a hat tied under the chin", "the hinged cover over a car's engine"),
        para=("a kind of hat", "the front lid of a car"),
        A="Grace stared at the bonnet.",
        B="Grace had been sorting through her grandmother's things.",
        C="Grace had heard a strange rattle on the drive home.",
        clues=("Its silk ribbons had faded, but the lace around its brim was still perfect.",
               "Steam was pouring out from under it, and the engine had stopped."),
        donors=(["The Victorian lady tied her hat ribbons under her chin.",
                 "The baby was dressed in a lace hat for the christening."],
                ["The car had broken down on the motorway.",
                 "The mechanic checked the oil and the engine."]),
        anchors=(["The baby wore a white knitted bonnet.",
                  "In the old painting, she wears a straw bonnet tied with ribbon."],
                 ["He lifted the bonnet to check the engine.",
                  "A bird left a mess on the car's bonnet."])),
    "dummy": dict(
        senses=("a rubber teat for a baby to suck", "a model of a human figure"),
        para=("a baby's soother", "a life-size model of a person"),
        A="Holly searched everywhere for the dummy.",
        B="Holly had had a very long night.",
        C="Holly was running late for work at the shop.",
        clues=("Her son would not settle without something to suck.",
               "It was needed for the shop window display of the new winter coats."),
        donors=(["The baby was teething and would not stop crying.",
                 "She warmed a bottle of milk for the newborn."],
                ["The clothes shop was changing its window display.",
                 "The tailor pinned the jacket on the figure in the window."]),
        anchors=(["The baby fell asleep with a dummy in his mouth.",
                  "She dropped the dummy and her mother rinsed it."],
                 ["The shop dressed the dummy in a red evening gown.",
                  "The crash test used a dummy strapped into the driver's seat."])),
    "skate": dict(
        senses=("a boot with a blade or wheels", "a flat sea fish"),
        para=("footwear for skating", "a fish related to the ray"),
        A="Tom bought a skate.",
        B="Tom was in town on Saturday morning with his friends.",
        C="Tom was planning a special dinner.",
        clues=("Its blade needed sharpening before he could go on the ice.",
               "The fishmonger cut off its wings and wrapped them in paper for his dinner."),
        donors=(["The frozen pond was full of people gliding around.",
                 "The rink opened at ten for the public session."],
                ["The fishmonger had fresh cod and plaice on ice.",
                 "The trawler had come back with a big catch."]),
        anchors=(["He laced up his skate and stepped onto the ice.",
                  "The wheel came off her roller skate."],
                 ["Skate wing with butter is a classic dish.",
                  "The skate is a flat fish related to the ray."])),
    "gag": dict(
        senses=("a joke", "a cloth tied over the mouth"),
        para=("a funny line", "something used to stop someone speaking"),
        A="Ben could not forget the gag.",
        B="Ben had been at a party last night.",
        C="Ben had been reading a crime novel.",
        clues=("The comedian's line about the vicar had made the whole room laugh.",
               "The kidnappers had tied it so tightly that his mouth still hurt."),
        donors=(["The comedian's show was full of funny one-liners.",
                 "Everyone laughed at the punchline."],
                ["The kidnappers tied the hostage to a chair.",
                 "The robbers taped the guard's mouth shut."]),
        anchors=(["The comedian's best gag was about his mother-in-law.",
                  "It was a running gag in the sitcom."],
                 ["The kidnappers put a gag in his mouth so he could not shout.",
                  "She pulled the gag from the hostage's mouth."])),
    "lime": dict(
        senses=("a green citrus fruit", "a white powder made from limestone"),
        para=("a sour green fruit", "a chalky mineral used in building"),
        A="Lee went to buy the lime.",
        B="Lee was out doing the food shopping.",
        C="Lee was working on the old garden wall.",
        clues=("He squeezed its juice over the fish tacos.",
               "He mixed it with sand and water to make mortar for the old brick wall."),
        donors=(["The cocktail recipe needed something sour.",
                 "She squeezed citrus juice over the fish."],
                ["The builders were repairing the old stone wall.",
                 "The farmer spread chalky powder on his fields."]),
        anchors=(["She squeezed a lime over the tacos.",
                  "A slice of lime floated in his drink."],
                 ["The farmer spread lime on the field to reduce the acid in the soil.",
                  "Old houses were built with lime mortar."])),
    "perch": dict(
        senses=("a bar or branch where a bird rests", "a freshwater fish"),
        para=("a place for a bird to sit", "a striped river fish"),
        A="Sara looked at the perch.",
        B="Sara was sitting by the birdcage.",
        C="Sara was sitting by the river.",
        clues=("The parrot had been gnawing at it, and the wood was nearly split in two.",
               "She had caught it with a worm on her hook, and it was still flapping on the bank."),
        donors=(["The budgie hopped about in its cage.",
                 "The canary sat on a little wooden bar and sang."],
                ["She cast her line into the lake.",
                 "The anglers sat in a row along the canal."]),
        anchors=(["The parrot sat on its perch and whistled.",
                  "The canary hopped from its perch to the floor of the cage."],
                 ["He caught a perch in the river.",
                  "The perch has dark stripes and spiny fins."])),
    "stake": dict(
        senses=("a pointed wooden post", "a share or amount bet"),
        para=("a stick driven into the ground", "money risked or invested"),
        A="Nick thought about the stake.",
        B="Nick had been working in the garden.",
        C="Nick had been talking to his accountant.",
        clues=("It had to be hammered deep into the ground to hold up the young tree.",
               "He had put half his savings into the new company, and now it was worth very little."),
        donors=(["The tomato plants needed something to lean against.",
                 "The fence posts had been hammered into the ground."],
                ["He had bought shares in the new company.",
                 "The gamblers placed their bets at the counter."]),
        anchors=(["The gardener tied the sapling to a wooden stake.",
                  "They drove a stake into the ground to hold the tent rope."],
                 ["She owns a large stake in the football club.",
                  "He doubled his stake at the races."])),
    "tack": dict(
        senses=("a small sharp pin with a flat head", "riding gear for a horse"),
        para=("a short pin for fixing paper", "a horse's saddle and bridle"),
        A="Fiona checked the tack.",
        B="Fiona was busy in the hallway.",
        C="Fiona was getting ready for the show.",
        clues=("One had fallen out, and the notice was hanging from the board by a single corner.",
               "The saddle and bridle had to be cleaned before her pony's first competition."),
        donors=(["The noticeboard was covered in posters.",
                 "He was fixing the carpet edge to the floor."],
                ["The horses were being groomed in the stables.",
                 "Her pony was ready for its first show."]),
        anchors=(["She pressed a tack into the corkboard to hold the photo.",
                  "He trod on a tack and it stuck in his foot."],
                 ["The groom cleaned the tack after every ride.",
                  "The tack room smelt of leather and saddle soap."])),
    "vice": dict(
        senses=("a bad habit or moral fault", "a tool that grips objects firmly"),
        para=("a wicked habit", "a bench clamp"),
        A="Rob spoke about the vice.",
        B="Rob had been to church that morning.",
        C="Rob had spent the morning in his workshop.",
        clues=("Gambling had cost him his marriage and most of his savings.",
               "It held the piece of wood steady while he sawed it."),
        donors=(["The preacher warned against greed and gluttony.",
                 "He had never managed to give up smoking."],
                ["The workshop bench was covered in tools.",
                 "He clamped the metal rod before cutting it."]),
        anchors=(["Smoking was his only vice.",
                  "Greed is a vice, not a virtue."],
                 ["He held the plank in a vice while he planed it.",
                  "The vice on the workbench gripped the metal rod."])),
    "kiwi": dict(
        senses=("a fuzzy brown fruit", "a flightless bird"),
        para=("a green-fleshed fruit", "a bird from New Zealand"),
        A="Zara looked at the kiwi.",
        B="Zara was in the kitchen.",
        C="Zara was walking in the forest at night.",
        clues=("She cut it in half and scooped out the green flesh with a spoon.",
               "It was poking its long beak into the leaves, looking for worms."),
        donors=(["The fruit bowl was full of bananas and oranges.",
                 "She chopped some fruit for breakfast."],
                ["The nature reserve protected rare birds that cannot fly.",
                 "The ranger led a night walk to see the native birds."]),
        anchors=(["She sliced a kiwi into her fruit salad.",
                  "The kiwi had fuzzy brown skin and bright green flesh."],
                 ["The kiwi is a flightless bird from New Zealand.",
                  "A kiwi uses its long beak to find worms."])),
    "cracker": dict(
        senses=("a thin dry biscuit", "a paper tube that bangs when pulled"),
        para=("a crisp savoury biscuit", "a party novelty that snaps"),
        A="Josh picked up a cracker.",
        B="Josh was hungry.",
        C="Josh had just sat down to Christmas dinner.",
        clues=("He spread some cheese on it and ate it in one bite.",
               "He and his sister pulled it, it went off with a bang, and a paper hat fell out."),
        donors=(["The cheese board was set out on the table.",
                 "He was looking for something to eat with his soup."],
                ["The Christmas table was set with paper hats and party poppers.",
                 "Everyone was ready to pull the festive novelties."]),
        anchors=(["She ate a cracker with a slice of cheese.",
                  "He crumbled a cracker into his soup."],
                 ["They pulled a cracker and a paper hat fell out.",
                  "The Christmas cracker went off with a loud snap."])),
    "bun": dict(
        senses=("a small bread roll or cake", "hair twisted into a knot"),
        para=("a small round bread or cake", "a hairstyle"),
        A="Molly was not happy with the bun.",
        B="Molly had stopped at the bakery on the way.",
        C="Molly was getting ready for her ballet lesson.",
        clues=("It was stale, and the icing on top had gone hard.",
               "Pins kept falling out, and loose hair hung down her neck."),
        donors=(["The bakery window was full of fresh cakes.",
                 "She had a cup of tea and something sweet from the café."],
                ["She brushed her long hair and pinned it up.",
                 "The ballet teacher wanted everyone's hair off their necks."]),
        anchors=(["She ate a currant bun with her tea.",
                  "The bakery sold an iced bun for a few pence."],
                 ["She wore her hair in a neat bun.",
                  "The dancer pinned her bun tightly before the show."])),
    "speaker": dict(
        senses=("a device that plays sound", "a person giving a talk"),
        para=("a loudspeaker", "someone making a speech"),
        A="Alan was annoyed by the speaker.",
        B="Alan had been setting up the sound system.",
        C="Alan had come to the lecture to learn something.",
        clues=("It crackled and buzzed whenever the music was turned up.",
               "She talked for an hour without once looking up from her notes."),
        donors=(["The stereo system was crackling.",
                 "He turned the music up loud."],
                ["The lecture hall was full of students.",
                 "The conference began with a long talk about climate."]),
        anchors=(["Music blared from the speaker in the corner.",
                  "He connected his phone to the speaker."],
                 ["The speaker thanked the audience for coming.",
                  "The guest speaker gave a talk on climate change."])),
    "sling": dict(
        senses=("a cloth support for an injured arm", "a strap for throwing stones"),
        para=("a bandage that holds up an arm", "a weapon that hurls stones"),
        A="Sam showed everyone the sling.",
        B="Sam had had a rough week.",
        C="Sam had been playing at hunters in the woods.",
        clues=("His broken arm rested in it, folded across his body.",
               "He had made it from leather and string, and could hurl a stone across the field with it."),
        donors=(["He had broken his wrist falling off his bike.",
                 "The nurse put a bandage on her injured shoulder."],
                ["David picked up five smooth stones from the stream.",
                 "The shepherd boy practised hitting targets with stones."]),
        anchors=(["Her arm was in a sling after she broke her wrist.",
                  "The nurse fitted a sling to support his shoulder."],
                 ["David killed Goliath with a stone from his sling.",
                  "The shepherd whirled the sling and let the stone fly."])),
    "cutting": dict(
        senses=("a piece cut from a plant to grow", "an article cut from a newspaper"),
        para=("a slip from a plant", "a press clipping"),
        A="Anna kept the cutting.",
        B="Anna had brought a jar of water to the table.",
        C="Anna had brought a pair of scissors and a scrapbook.",
        clues=("In a glass of water on the windowsill, it had already grown tiny roots.",
               "The yellowed newspaper article described her grandfather's war medal."),
        donors=(["The geraniums in the greenhouse needed repotting.",
                 "She planted seeds in small pots on the windowsill."],
                ["The local newspaper had printed a story about her family.",
                 "She kept a scrapbook of articles from old newspapers."]),
        anchors=(["She took a cutting from the rose bush and planted it.",
                  "The cutting rooted in a glass of water."],
                 ["He kept a newspaper cutting about his first race.",
                  "The cutting from the local paper was framed on the wall."])),
    "marrow": dict(
        senses=("a large green vegetable", "the soft tissue inside bones"),
        para=("a big garden vegetable like an overgrown courgette", "the soft centre of a bone"),
        A="Sue talked about the marrow.",
        B="Sue had spent the morning at the allotment.",
        C="Sue had spent the morning at the hospital.",
        clues=("It was the largest she had ever grown, and she planned to stuff it for dinner.",
               "The doctors needed it from a donor whose tissue matched her brother's."),
        donors=(["The allotment was full of courgettes and pumpkins.",
                 "She was weeding her vegetable patch."],
                ["Her brother needed a transplant to treat his leukaemia.",
                 "The doctors took a sample from inside the hip bone."]),
        anchors=(["She stuffed a marrow with mince and baked it.",
                  "His marrow won first prize at the vegetable show."],
                 ["Blood cells are made in the marrow inside our bones.",
                  "She donated marrow to help a child with leukaemia."])),
    "cobbler": dict(
        senses=("a person who mends shoes", "a baked fruit pudding"),
        para=("a shoe repairer", "a fruit dessert with a crust"),
        A="Jenny was thinking about the cobbler.",
        B="Jenny was in town all morning.",
        C="Jenny was planning the Sunday lunch.",
        clues=("He had promised to have her shoes resoled by Friday.",
               "The peaches had soaked into the crust as it baked."),
        donors=(["Her favourite shoes had worn through at the heel.",
                 "The little shop in the high street repaired shoes and handbags."],
                ["The peaches were ripe and sweet.",
                 "The oven smelled of baked fruit and sugar."]),
        anchors=(["The cobbler mended the worn heels of my shoes.",
                  "The village cobbler mended shoes in his little shop."],
                 ["She baked a peach cobbler for dessert.",
                  "We had warm blackberry cobbler with cream."])),
    "conductor": dict(
        senses=("a person who directs an orchestra", "a person who collects fares on a bus or train"),
        para=("the leader of the musicians", "a ticket inspector"),
        A="Kevin waited for the conductor.",
        B="Kevin was sitting near the front of the hall.",
        C="Kevin had his ticket ready.",
        clues=("He raised his baton, and the violins began to play.",
               "She came down the aisle of the train checking everyone's tickets."),
        donors=(["The orchestra tuned their instruments.",
                 "The concert hall went quiet before the symphony."],
                ["The old bus rattled along the high street.",
                 "Passengers showed their tickets on the train."]),
        anchors=(["The conductor raised her baton and the orchestra began.",
                  "The conductor bowed to the audience after the symphony."],
                 ["The bus conductor punched our tickets.",
                  "The conductor walked down the train checking tickets."])),
    "shingle": dict(
        senses=("small pebbles on a beach", "a flat tile on a roof"),
        para=("beach stones", "a roofing tile"),
        A="Megan looked at the shingle.",
        B="Megan had walked down to the sea after the storm.",
        C="Megan had climbed up to look at the gutter after the storm.",
        clues=("The waves rattled it back and forth along the shore.",
               "The wind had torn it loose from the roof of the cottage."),
        donors=(["The beach was covered in smooth pebbles.",
                 "Waves broke along the stony shore."],
                ["The roofer was replacing the old cedar tiles.",
                 "The storm had damaged the roof of the cottage."]),
        anchors=(["The waves dragged the shingle down the beach.",
                  "We walked along the shingle, looking for fossils."],
                 ["A shingle blew off the roof in the storm.",
                  "He nailed a new cedar shingle onto the roof."])),
}


def word_pattern(word):
    return re.compile(rf"\b{re.escape(word)}(s|es)?\b", re.IGNORECASE)


def registry_words():
    spec = importlib.util.spec_from_file_location("build_registry", BUILDER)
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    sealed = {f["family"] for split in ("calibration", "confirmation", "replication_reserve")
              for f in registry["splits"][split]}
    return set(builder.CANDIDATES) | set(builder.EXPOSED_TARGETS), sealed


def prior_material():
    """Earlier authored model-input material and authoring code (the registry builder's rule), now including the
    registry and excluding this Phase 2 directory."""
    files = subprocess.check_output(["git", "ls-files", "pilot"], cwd=ROOT, text=True).split()
    keep = {}
    for f in files:
        if f.startswith("pilot/sprint/phase2/"):
            continue
        p = ROOT / f
        if p.suffix == ".json" or any(s in p.name for s in ("author", "stimuli", "material", "data")) or "registry" in f:
            keep[f] = p.read_text(encoding="utf-8", errors="replace").lower()
    return keep


def questions(word, senses, para):
    return [[f"Which sense of {word} fits the passage best?", senses[0], senses[1]],
            [f"What is the {word} here?", para[0], para[1]]]


def check_family(f, new):
    """new: a pool family, whose prefixes must end on the word; a development family keeps its Phase 1 sentence (kite's
    ends "above the field.", so its edit site is not the word, as in Phase 1)."""
    word = f["word"]
    pat = word_pattern(word)
    a, b, c = (f["prefixes"][k] for k in "ABC")
    for p in (a, b, c):
        assert p.endswith(f"{word}.") if new else pat.search(p), (word, p)
    assert b.endswith(" " + a) and c.endswith(" " + a) and len({a, b, c}) == 3, word
    assert len(f["clues"]) == 2 and all(len(g) == 2 for g in f["donors"]) and all(len(g) == 2 for g in f["anchors"])
    assert len(f["donors"]) == 2 and len(f["anchors"]) == 2 and len(f["questions"]) == 2
    for group in f["donors"]:
        for d in group:
            assert not pat.search(d), (word, d)
    for group in f["anchors"]:
        for s in group:
            assert pat.search(s), (word, s)
    return None


def main():
    used, sealed = registry_words()
    phase1 = json.loads(PHASE1.read_text(encoding="utf-8"))
    material = prior_material()
    exploration, new_sentences = [], []
    for fam in phase1["development_screen"]:
        b, c = DEV_CONTEXTS[fam["word"]]
        f = json.loads(json.dumps({k: fam[k] for k in ("word", "clues", "donors", "anchors", "questions")}))
        edits = []
        for (word, field, i, j), (old, new) in EXPLORATION_EDITS.items():
            if word == fam["word"]:
                assert f[field][i][j] == old, (word, field, i, j)
                f[field][i][j] = new
                edits.append({"field": field, "index": [i, j], "from": old, "to": new})
        f["prefixes"] = {"A": fam["prefix"], "B": b + " " + fam["prefix"], "C": c + " " + fam["prefix"]}
        f["source"] = {"phase1_family_sha256": hashlib.sha256(json.dumps(fam, sort_keys=True).encode()).hexdigest(),
                       "edits": edits}
        check_family(f, new=False)
        new_sentences += [b, c]
        exploration.append(f)
    assert sorted(DEV_CONTEXTS) == sorted(f["word"] for f in exploration)
    pool = []
    for word, spec in POOL.items():
        assert word not in used, word
        hits = sorted(path for path, text in material.items() if word_pattern(word).search(text))
        assert not hits, (word, hits)
        f = {"word": word,
             "prefixes": {"A": spec["A"], "B": spec["B"] + " " + spec["A"], "C": spec["C"] + " " + spec["A"]},
             "clues": list(spec["clues"]),
             "donors": [list(g) for g in spec["donors"]],
             "anchors": [list(g) for g in spec["anchors"]],
             "questions": questions(word, spec["senses"], spec["para"]),
             "senses": list(spec["senses"])}
        check_family(f, new=True)
        new_sentences += [spec["A"], spec["B"], spec["C"], *spec["clues"], *spec["donors"][0], *spec["donors"][1],
                          *spec["anchors"][0], *spec["anchors"][1], *spec["senses"], *spec["para"],
                          *[q[0] for q in f["questions"]]]
        pool.append(f)
    assert len(pool) == 32 and len({f["word"] for f in pool}) == 32
    for s in new_sentences:
        for w in sealed:
            assert not word_pattern(w).search(s), (w, s)
    # the whole material as the model will read it, reused text included (review round 1, finding 7)
    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for k, v in value.items():
                if k != "source":
                    yield from strings(v)
        elif isinstance(value, list):
            for v in value:
                yield from strings(v)
    for s in strings([exploration, pool]):
        for w in sealed:
            assert not word_pattern(w).search(s), (w, s)
    order = sorted((f["word"] for f in pool), key=lambda w: hashlib.sha256((ORDER_SALT + w).encode()).hexdigest())
    out = {
        "schema": "sprint-phase2-material-v1", "revision": 2,
        "status": "exploration: open development families with new prefix variants; validation_pool: fresh words, "
                  "unseen by any model until the frozen eligibility screen",
        "sources_sha256": {"phase1_material": hashlib.sha256(PHASE1.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                           "registry": hashlib.sha256(REGISTRY.read_bytes().replace(b"\r\n", b"\n")).hexdigest()},
        "validation_order_salt": ORDER_SALT,
        "validation_order": order,
        "exploration": exploration,
        "validation_pool": pool,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}: {len(exploration)} exploration, {len(pool)} pool; order {order[:6]} ...")


if __name__ == "__main__":
    main()
