"""
Builds static/js/exam-data.js (the assessment prep track) from the compact
content below. Edit the content here, then run:

    python scripts/build_exam_data.py

Question line formats (fields separated by |, wrong options by ~):
  C|prompt|answer|wrong1~wrong2|why|he (optional)|say (optional)
      multiple choice. "___" in the prompt = the blank.
  F|word|L or S|why
      "is the vowel long or short?" (fixed option order)
  L|word|wrong1~wrong2|why
      Zoe says the word, pick what you heard
  O|answer sentence|distractor1~distractor2|why|he
      build the sentence from word tiles
  S|emoji|table or box|in/on/under/front/next|name|wrong1~wrong2
      picture question about a preposition

In lesson text: {english} = an English run kept left-to-right, **x** = bold.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "js" / "exam-data.js"

PRACTICES = 5
PRACTICE_LEN = 8
MOCKS = 3
MOCK_PER_UNIT = 4

# ---------------------------------------------------------------- questions
QUESTIONS = r"""
@vowels p1
L|cape|cap|ב-cape יש e שקטה בסוף, אז ה-a אומרת את השם שלה: "אֵיי".
L|bit|bite|ב-bit אין e בסוף, אז ה-i קצרה.
L|kite|kit|kite = עפיפון. ה-e השקטה הופכת את ה-i לארוכה: "אַיי".
L|hop|hope|ב-hop אין e בסוף, אז ה-o קצרה.
F|cake|L|cake נגמרת ב-e שקטה, אז ה-a ארוכה.
F|box|S|ב-box אין e שקטה, אז ה-o קצרה.
C|Which word has a LONG vowel?|bike|big~bit|ב-bike יש e שקטה בסוף, ולכן ה-i ארוכה.|איזו מילה עם תנועה ארוכה?|bike
C|kit + e = ?|kite|kitte~kiet|פשוט מוסיפים e בסוף: kit + e = kite.|מוסיפים e שקטה. איזו מילה יוצאת?|kite

@vowels p2
L|cute|cut|cute = חמוד. ה-u ארוכה ואומרת "יוּ".
L|tub|tube|ב-tub אין e בסוף, אז ה-u קצרה.
L|note|not|note = פתק. ה-o ארוכה בגלל ה-e השקטה.
L|tap|tape|ב-tap אין e בסוף, אז ה-a קצרה.
F|home|L|home נגמרת ב-e שקטה, אז ה-o ארוכה.
F|sun|S|ב-sun אין e שקטה, אז ה-u קצרה.
C|Which word has a SHORT vowel?|cut|cute~tube|ב-cut אין e בסוף, אז ה-u קצרה.|איזו מילה עם תנועה קצרה?|cut
C|hop + e = ?|hope|hopp~hoep|hop + e = hope.|מוסיפים e שקטה. איזו מילה יוצאת?|hope

@vowels p3
L|pine|pin|pine = עץ אורן. ה-i ארוכה בגלל ה-e השקטה.
L|mad|made|ב-mad אין e בסוף, אז ה-a קצרה.
L|cube|cub|cube = קובייה. ה-u ארוכה בגלל ה-e השקטה.
L|rob|robe|ב-rob אין e בסוף, אז ה-o קצרה.
F|bike|L|bike נגמרת ב-e שקטה, אז ה-i ארוכה.
F|cat|S|ב-cat אין e שקטה, אז ה-a קצרה.
C|Which word has a LONG "A"?|game|map~hat|ב-game ה-a אומרת את השם שלה, בגלל ה-e השקטה.|באיזו מילה ה-a "אומרת את השם שלה"?|game
C|Which word has a LONG vowel?|rope|rock~pot|ב-rope יש e שקטה, אז ה-o ארוכה.|איזו מילה עם תנועה ארוכה?|rope

@vowels p4
L|plane|plan|plane = מטוס. ה-a ארוכה בגלל ה-e השקטה.
L|fin|fine|ב-fin אין e בסוף, אז ה-i קצרה.
L|rode|rod|ב-rode ה-o ארוכה בגלל ה-e השקטה.
L|hug|huge|hug = חיבוק. אין e בסוף, אז ה-u קצרה.
F|nose|L|nose נגמרת ב-e שקטה, אז ה-o ארוכה.
F|fish|S|ב-fish אין e שקטה, אז ה-i קצרה.
C|Which word has a SHORT vowel?|pig|pipe~time|ב-pig אין e בסוף, אז ה-i קצרה.|איזו מילה עם תנועה קצרה?|pig
C|cub + e = ?|cube|cubb~cueb|cub + e = cube.|מוסיפים e שקטה. איזו מילה יוצאת?|cube

@vowels p5
L|hate|hat|ב-hate ה-a ארוכה בגלל ה-e השקטה.
L|slide|slid|slide = מגלשה. ה-i ארוכה בגלל ה-e השקטה.
L|code|cod|ב-code ה-o ארוכה בגלל ה-e השקטה.
L|us|use|ב-us אין e בסוף, אז ה-u קצרה.
F|lake|L|lake נגמרת ב-e שקטה, אז ה-a ארוכה.
F|dog|S|ב-dog אין e שקטה, אז ה-o קצרה.
C|Which word has a LONG vowel?|flute|cup~bus|ב-flute יש e שקטה, אז ה-u ארוכה.|איזו מילה עם תנועה ארוכה?|flute
C|What is it? 🪁|kite|kit~cute|kite = עפיפון. ה-i ארוכה בגלל ה-e השקטה.|מה זה?|kite

@vowels m1
L|bite|bit|ב-bite ה-i ארוכה בגלל ה-e השקטה.
L|cap|cape|ב-cap אין e בסוף, אז ה-a קצרה.
F|five|L|five נגמרת ב-e שקטה, אז ה-i ארוכה.
C|Which word has a SHORT vowel?|map|made~cake|ב-map אין e בסוף, אז ה-a קצרה.|איזו מילה עם תנועה קצרה?|map

@vowels m2
L|tube|tub|ב-tube ה-u ארוכה בגלל ה-e השקטה.
L|not|note|ב-not אין e בסוף, אז ה-o קצרה.
F|bed|S|ב-bed אין e שקטה, אז ה-e קצרה.
C|What is it? 🎂|cake|cap~cat|cake = עוגה. ה-a ארוכה בגלל ה-e השקטה.|מה זה?|cake

@vowels m3
L|hide|hid|ב-hide ה-i ארוכה בגלל ה-e השקטה.
L|hope|hop|ב-hope ה-o ארוכה בגלל ה-e השקטה.
F|cup|S|ב-cup אין e שקטה, אז ה-u קצרה.
C|What is it? 🚲|bike|bit~big|bike = אופניים. ה-i ארוכה בגלל ה-e השקטה.|מה זה?|bike

@tobe p1
C|I ___ ten years old.|am|is~are|עם I תמיד משתמשים ב-am.
C|She ___ my best friend.|is|am~are|She ← is.
C|They ___ at school.|are|is~am|They ← are.
C|The dog ___ in the garden.|is|are~am|the dog = it ← is.
C|My parents ___ at work.|are|is~am|my parents = they ← are.
C|You ___ a good friend.|are|is~am|You ← are.
C|It ___ cold today.|is|are~am|It ← is.
C|We ___ in the classroom.|are|is~am|We ← are.

@tobe p2
C|We ___ at the park. We are at the library.|aren't|isn't~am not|We ← are, ובשלילה aren't.
C|He ___ sad. He is happy!|isn't|aren't~am not|He ← is, ובשלילה isn't.
C|I ___ tired. I want to play!|am not|isn't~aren't|I ← am, ובשלילה am not.
C|The cats ___ hungry. They just ate.|aren't|isn't~am not|the cats = they ← aren't.
C|My bag ___ heavy. It is light.|isn't|aren't~am not|my bag = it ← isn't.
C|You ___ late. You are early!|aren't|isn't~am not|You ← aren't.
C|Which sentence is correct?|She isn't at home.|She aren't at home.~She not at home.|She ← isn't.|איזה משפט נכון?
O|They aren't in the garden.|isn't|They ← aren't.|סדרי את המילים למשפט שלילה:

@tobe p3
C|___ they happy today?|Are|Is~Am|בשאלה הפועל עובר להתחלה. They ← Are.
C|___ he your brother?|Is|Are~Am|He ← Is בתחילת השאלה.
C|___ I late?|Am|Is~Are|I ← Am בתחילת השאלה.
C|Is it a cat? Yes, it ___.|is|are~am|בתשובה קצרה חוזרים על הפועל: Yes, it is.
C|Are you ten? Yes, I ___.|am|are~is|שאלו אותך (you), ואת עונה על עצמך (I) ← am.
C|Is she a teacher? No, she ___.|isn't|aren't~not|She ← is, ובשלילה: No, she isn't.
C|Are they your friends? Yes, they ___.|are|is~am|They ← are.
O|Are they at the library?|Is|בשאלה הפועל בא ראשון: Are they...?|סדרי את המילים לשאלה:

@tobe p4
C|Where ___ my green jacket?|is|are~am|מעיל אחד ← is.
C|Where ___ my shoes?|are|is~am|shoes = נעליים, הרבה ← are.
C|What ___ your name?|is|are~am|name = דבר אחד ← is.
C|How old ___ you?|are|is~am|you ← are.
C|Who ___ that girl?|is|are~am|girl = ילדה אחת ← is.
C|Where ___ the children?|are|is~am|children = ילדים, הרבה ← are.
C|Where is the ball?|It's under the bed.|Yes, it is.~It are under the bed.|על Where עונים במקום: It's under the bed.|בחרי את התשובה המתאימה:
O|Where is my green jacket?|are|Where + is + דבר אחד.|סדרי את המילים לשאלה:

@tobe p5
C|My sister and I ___ twins.|are|is~am|My sister and I = we ← are.
C|Tom ___ eleven years old.|is|are~am|Tom = he ← is.
C|The books ___ on the table.|are|is~am|books = הרבה ← are.
C|I ___ from Israel.|am|is~are|I ← am.
C|___ your mom at home?|Is|Are~Am|your mom = she ← Is.
C|___ we late for school?|Are|Is~Am|We ← Are.
O|He is a smart student.|are|He ← is.|סדרי את המילים למשפט:
O|I am not hungry.|isn't|I ← am not.|סדרי את המילים למשפט שלילה:

@tobe m1
C|Dana ___ my cousin.|is|are~am|Dana = she ← is.
C|___ you ready?|Are|Is~Am|you ← Are.
C|The windows ___ open. They are closed.|aren't|isn't~am not|the windows = they ← aren't.
C|Is he tall? Yes, he ___.|is|are~am|He ← is: Yes, he is.

@tobe m2
C|We ___ happy today.|are|is~am|We ← are.
C|I ___ hungry. I just ate.|am not|isn't~aren't|I ← am not.
C|___ the cat in the box?|Is|Are~Am|the cat = it ← Is.
C|Where ___ my pencils?|are|is~am|pencils = הרבה ← are.

@tobe m3
C|My dad ___ a doctor.|is|are~am|my dad = he ← is.
C|They ___ at home. They are at school.|aren't|isn't~am not|They ← aren't.
C|Are you sad? No, I ___.|am not|isn't~aren't|I ← am not: No, I am not.
O|Is she your sister?|are|She ← Is בתחילת השאלה.|סדרי את המילים לשאלה:

@present_pos p1
C|My sister ___ milk.|drinks|drink~drinking|my sister = she ← מוסיפים s: drinks.
C|They ___ books every evening.|read|reads~reading|They ← הפועל בלי s.
C|Daniel ___ to school.|walks|walk~walking|Daniel = he ← walks.
C|I ___ pizza.|like|likes~liking|I ← הפועל בלי s.
C|We ___ in Tel Aviv.|live|lives~living|We ← הפועל בלי s.
C|The cat ___ all day.|sleeps|sleep~sleeping|the cat = it ← sleeps.
C|Which sentence is correct?|He likes apples.|He like apples.~He liking apples.|He ← likes עם s.|איזה משפט נכון?
O|She plays the piano.|play|She ← plays עם s.|סדרי את המילים למשפט:

@present_pos p2
C|He ___ his teeth every morning.|brushes|brushs~brush|brush נגמר ב-sh, אז מוסיפים es: brushes.
C|She ___ TV after school.|watches|watchs~watch|watch נגמר ב-ch, אז מוסיפים es: watches.
C|My dad ___ to work by bus.|goes|gos~go|go נגמר ב-o, אז מוסיפים es: goes.
C|My mom ___ the dishes.|washes|washs~wash|wash נגמר ב-sh, אז מוסיפים es: washes.
C|My brother ___ his homework after lunch.|does|dos~do|do נגמר ב-o, אז מוסיפים es: does.
C|Mom ___ me good night.|kisses|kisss~kiss|kiss נגמר ב-s, אז מוסיפים es: kisses.
C|Tom ___ the bus to school.|catches|catchs~catch|catch נגמר ב-ch, אז מוסיפים es: catches.
C|fix → he ___|fixes|fixs~fix|fix נגמר ב-x, אז מוסיפים es: fixes.|איזו צורה נכונה עם he / she / it?

@present_pos p3
C|You ___ English very well.|speak|speaks~speaking|You ← הפועל בלי s.
C|Tom and Anna ___ football on Fridays.|play|plays~playing|Tom and Anna = שניים (they) ← play בלי s.
C|My dog ___ in the garden.|runs|run~running|my dog = it ← runs.
C|I ___ my grandma on Saturday.|visit|visits~visiting|I ← הפועל בלי s.
C|Maya ___ her bike to the park.|rides|ride~riding|Maya = she ← rides.
C|The children ___ in the park.|play|plays~playing|the children = they ← play בלי s.
O|They read books every evening.|reads|They ← read בלי s.|סדרי את המילים למשפט:
O|My sister drinks milk.|drink|my sister = she ← drinks.|סדרי את המילים למשפט:

@present_pos p4
C|He ___ a fast car.|drives|drive~driving|He ← drives.
C|We ___ tennis on Mondays.|play|plays~playing|We ← play בלי s.
C|The sun ___ in the sky.|shines|shine~shining|the sun = it ← shines.
C|My friends ___ to music.|listen|listens~listening|my friends = they ← listen בלי s.
C|She ___ her room every Friday.|cleans|clean~cleaning|She ← cleans.
C|Which sentence is correct?|They study on Sundays.|They studies on Sundays.~They studys on Sundays.|They ← study בלי s.|איזה משפט נכון?
C|Which sentence is correct?|Daniel walks to school.|Daniel walk to school.~Daniel walkes to school.|Daniel = he ← walks.|איזה משפט נכון?
O|He watches TV after school.|watch|watch נגמר ב-ch ← watches.|סדרי את המילים למשפט:

@present_pos p5
C|My grandpa ___ the newspaper.|reads|read~reading|my grandpa = he ← reads.
C|I ___ my teeth at night.|brush|brushes~brushing|I ← הפועל בלי s ובלי es.
C|The bird ___ in the tree.|sings|sing~singing|the bird = it ← sings.
C|Noa and I ___ to school together.|go|goes~going|Noa and I = we ← go.
C|My uncle ___ in a hospital.|works|work~working|my uncle = he ← works.
C|It ___ a lot in winter.|rains|rain~raining|It ← rains.
O|Dad goes to work by bus.|go|Dad = he, ו-go נגמר ב-o ← goes.|סדרי את המילים למשפט:
O|We live in a big house.|lives|We ← live בלי s.|סדרי את המילים למשפט:

@present_pos m1
C|My cat ___ fish.|eats|eat~eating|my cat = it ← eats.
C|They ___ in a small village.|live|lives~living|They ← live בלי s.
C|She ___ the door.|closes|close~closing|She ← closes.
C|He ___ his face every morning.|washes|washs~wash|wash נגמר ב-sh ← washes.

@present_pos m2
C|Ben ___ basketball.|plays|play~playing|Ben = he ← plays.
C|I ___ apples.|like|likes~liking|I ← like בלי s.
C|My mom ___ coffee every morning.|drinks|drink~drinking|my mom = she ← drinks.
C|The girl ___ the ball.|catches|catchs~catch|catch נגמר ב-ch ← catches.

@present_pos m3
C|We ___ English at school.|learn|learns~learning|We ← learn בלי s.
C|Grandma ___ cakes on Fridays.|bakes|bake~baking|Grandma = she ← bakes.
C|My brother ___ to bed at nine.|goes|gos~go|go נגמר ב-o ← goes.
O|She watches cartoons.|watch|watch נגמר ב-ch ← watches.|סדרי את המילים למשפט:

@present_neg p1
C|We ___ play tennis.|don't|doesn't|We ← don't.
C|She ___ like apples.|doesn't|don't|She ← doesn't.
C|They ___ study on Sundays.|don't|doesn't|They ← don't.
C|I ___ eat fish.|don't|doesn't|I ← don't.
C|My brother ___ watch TV in the morning.|doesn't|don't|my brother = he ← doesn't.
C|The dog ___ like cats.|doesn't|don't|the dog = it ← doesn't.
C|You ___ need a coat today.|don't|doesn't|You ← don't.
O|We don't play tennis.|doesn't|We ← don't.|הפכי לשלילה: We play tennis.

@present_neg p2
C|He doesn't ___ a fast car.|drive|drives~driving|אחרי doesn't הפועל בלי s: drive.
C|She doesn't ___ to school by bus.|go|goes~going|אחרי doesn't הפועל חוזר לצורה הרגילה: go.
C|My cat doesn't ___ milk.|drink|drinks~drinking|אחרי doesn't הפועל בלי s: drink.
C|Dad doesn't ___ TV at night.|watch|watches~watching|אחרי doesn't הפועל בלי es: watch.
C|It doesn't ___ in summer.|rain|rains~raining|אחרי doesn't הפועל בלי s: rain.
C|Noa doesn't ___ chocolate.|like|likes~liking|אחרי doesn't הפועל בלי s: like.
C|They don't ___ in Haifa.|live|lives~living|אחרי don't הפועל רגיל: live.
O|Dana doesn't walk to school.|walks~don't|Dana = she ← doesn't, והפועל walk בלי s.|הפכי לשלילה: Dana walks to school.

@present_neg p3
C|He drives a fast car.|He doesn't drive a fast car.|He doesn't drives a fast car.~He don't drive a fast car.|He ← doesn't, ואחריו drive בלי s.|מה השלילה של המשפט?
C|They study on Sundays.|They don't study on Sundays.|They doesn't study on Sundays.~They don't studies on Sundays.|They ← don't + study.|מה השלילה של המשפט?
C|My cat drinks milk.|My cat doesn't drink milk.|My cat don't drink milk.~My cat doesn't drinks milk.|my cat = it ← doesn't + drink.|מה השלילה של המשפט?
C|I like carrots.|I don't like carrots.|I doesn't like carrots.~I not like carrots.|I ← don't.|מה השלילה של המשפט?
C|She watches TV.|She doesn't watch TV.|She doesn't watches TV.~She don't watch TV.|She ← doesn't, ואחריו watch בלי es.|מה השלילה של המשפט?
C|We walk to the park.|We don't walk to the park.|We doesn't walk to the park.~We don't walks to the park.|We ← don't.|מה השלילה של המשפט?
C|Tom plays the guitar.|Tom doesn't play the guitar.|Tom don't play the guitar.~Tom doesn't plays the guitar.|Tom = he ← doesn't + play.|מה השלילה של המשפט?
O|I don't like carrots.|doesn't|I ← don't.|הפכי לשלילה: I like carrots.

@present_neg p4
C|Which sentence is correct?|She doesn't like fish.|She don't like fish.~She doesn't likes fish.|She ← doesn't + like.|איזה משפט נכון?
C|Which sentence is correct?|We don't have a dog.|We doesn't have a dog.~We not have a dog.|We ← don't.|איזה משפט נכון?
C|Which sentence is correct?|My dad doesn't drink coffee.|My dad don't drink coffee.~My dad doesn't drinks coffee.|my dad = he ← doesn't + drink.|איזה משפט נכון?
C|My friends ___ eat meat.|don't|doesn't|my friends = they ← don't.
C|The baby ___ sleep at night.|doesn't|don't|the baby = תינוק אחד ← doesn't.
C|Anna and Ben ___ go to my school.|don't|doesn't|Anna and Ben = they ← don't.
O|He doesn't go to school on Saturday.|goes~don't|He ← doesn't, ואחריו go.|הפכי לשלילה: He goes to school on Saturday.
O|They don't play football.|doesn't~plays|They ← don't.|הפכי לשלילה: They play football.

@present_neg p5
C|I ___ like spiders.|don't|doesn't~am not|יש במשפט פועל (like) ← don't, לא am not.
C|She ___ speak French.|doesn't|isn't~don't|יש במשפט פועל (speak) ← doesn't, לא isn't.
C|He ___ happy today.|isn't|doesn't~don't|happy הוא לא פועל ← isn't.
C|They ___ at home.|aren't|don't~doesn't|אין פועל אחר, רק מקום (at home) ← aren't.
C|My mom ___ work on Fridays.|doesn't|don't~isn't|יש במשפט פועל (work) ← doesn't.
C|We ___ need help.|don't|aren't~doesn't|יש במשפט פועל (need) ← don't.
O|My sister doesn't eat eggs.|eats~don't|my sister = she ← doesn't + eat.|הפכי לשלילה: My sister eats eggs.
O|You don't need a pencil.|doesn't|You ← don't.|הפכי לשלילה: You need a pencil.

@present_neg m1
C|Ron ___ like math.|doesn't|don't|Ron = he ← doesn't.
C|She doesn't ___ the piano.|play|plays~playing|אחרי doesn't הפועל בלי s.
C|We eat meat.|We don't eat meat.|We doesn't eat meat.~We don't eats meat.|We ← don't + eat.|מה השלילה של המשפט?
C|I ___ sad. I am happy!|am not|don't~doesn't|אין פועל אחר (sad) ← am not.

@present_neg m2
C|My parents ___ watch TV.|don't|doesn't|my parents = they ← don't.
C|It doesn't ___ here.|snow|snows~snowing|אחרי doesn't הפועל בלי s.
C|Which sentence is correct?|He doesn't read books.|He don't read books.~He doesn't reads books.|He ← doesn't + read.|איזה משפט נכון?
O|We don't go to school on Saturday.|doesn't|We ← don't.|הפכי לשלילה: We go to school on Saturday.

@present_neg m3
C|The cat ___ like water.|doesn't|don't|the cat = it ← doesn't.
C|They ___ live in Eilat.|don't|doesn't|They ← don't.
C|She drinks tea.|She doesn't drink tea.|She don't drink tea.~She doesn't drinks tea.|She ← doesn't + drink.|מה השלילה של המשפט?
C|He ___ at school. He is at home.|isn't|doesn't~don't|אין פועל אחר, רק מקום ← isn't.

@questions p1
C|___ they watch movies on Friday?|Do|Does|they ← Do.
C|___ she play the piano?|Does|Do|she ← Does.
C|___ you like ice cream?|Do|Does|you ← Do.
C|___ your dog sleep in your room?|Does|Do|your dog = it ← Does.
C|___ Tom and Dana live here?|Do|Does|Tom and Dana = they ← Do.
C|___ your teacher speak Hebrew?|Does|Do|your teacher = he / she ← Does.
C|___ we have homework today?|Do|Does|we ← Do.
O|Does she play the piano?|plays|Does בהתחלה, והפועל play בלי s.|סדרי את המילים לשאלה:

@questions p2
C|Does he ___ football?|play|plays~playing|אחרי Does הפועל בלי s.
C|Does your mom ___ coffee?|drink|drinks~drinking|אחרי Does הפועל בלי s.
C|Do they ___ in the park?|run|runs~running|אחרי Do הפועל רגיל.
C|Does she like cats?|Yes, she does.|Yes, she is.~Yes, she do.|על Does עונים ב-does: Yes, she does.|בחרי את התשובה המתאימה:
C|Do they play tennis?|No, they don't.|No, they doesn't.~No, they aren't.|על Do עונים ב-do / don't.|בחרי את התשובה המתאימה:
C|Do you like pizza?|Yes, I do.|Yes, I does.~Yes, I am.|שאלו אותך (you), ואת עונה: Yes, I do.|בחרי את התשובה המתאימה:
C|Does your dad cook?|No, he doesn't.|No, he don't.~No, he isn't.|על Does עונים ב-does / doesn't.|בחרי את התשובה המתאימה:
O|Do they watch movies on Friday?|Does|they ← Do.|סדרי את המילים לשאלה:

@questions p3
C|___ do you keep your toys? In the box.|Where|What~Why|התשובה היא מקום (in the box) ← Where.
C|___ does he want for dinner? Pasta.|What|Where~Why|התשובה היא דבר (pasta) ← What.
C|___ do they wear coats? Because it's cold.|Why|What~Where|התשובה מתחילה ב-Because ← Why.
C|___ does Maya live? In Haifa.|Where|What~Why|In Haifa = מקום ← Where.
C|___ do you eat for breakfast? Eggs and bread.|What|Where~Why|Eggs and bread = דברים ← What.
C|___ does she drink water? Because she is thirsty.|Why|Where~What|Because ← Why.
C|___ do you do after school? I play outside.|What|Where~Why|התשובה היא פעולה (I play) ← What.
O|Where do you live?|does|סדר השאלה: Where + do + you + live?|סדרי את המילים לשאלה:

@questions p4
C|Why do you go to bed early?|Because I'm tired.|In my room.~Pizza.|על Why עונים ב-Because.|בחרי את התשובה המתאימה:
C|Where do you do your homework?|At my desk.|Because it's fun.~Yes, I do.|Where שואלת על מקום ← At my desk.|בחרי את התשובה המתאימה:
C|What do you want for your birthday?|A new bike.|At home.~Because I'm happy.|What שואלת על דבר ← A new bike.|בחרי את התשובה המתאימה:
C|Why does he wear a hat?|Because it's sunny.|On his head.~A hat.|על Why עונים ב-Because.|בחרי את התשובה המתאימה:
C|Where does your grandma live?|In Jerusalem.|Because she likes it.~Bread.|Where שואלת על מקום ← In Jerusalem.|בחרי את התשובה המתאימה:
C|What does your cat eat?|Fish.|In the kitchen.~Because it's hungry.|What שואלת על דבר ← Fish.|בחרי את התשובה המתאימה:
C|Why do they run?|Because they are late.|In the park.~Shoes.|על Why עונים ב-Because.|בחרי את התשובה המתאימה:
O|What does he want for dinner?|wants|אחרי does הפועל בלי s: want.|סדרי את המילים לשאלה:

@questions p5
C|___ do you play football? In the park.|Where|What~Why|In the park = מקום ← Where.
C|___ do you play football? Because it's fun.|Why|Where~What|Because ← Why.
C|___ does your brother like? Video games.|What|Where~Why|Video games = דבר ← What.
C|___ your sister go to school?|Does|Do|your sister = she ← Does.
C|___ the children play outside?|Do|Does|the children = they ← Do.
C|Which question is correct?|Does he like apples?|Does he likes apples?~Do he like apples?|he ← Does, והפועל like בלי s.|איזו שאלה נכונה?
O|Why do they wear coats?|does|Why + do + they + wear.|סדרי את המילים לשאלה:
O|Where does she keep her books?|keeps~do|Where + does + she + keep (בלי s).|סדרי את המילים לשאלה:

@questions m1
C|___ you have a pet?|Do|Does|you ← Do.
C|___ does Dan go after school? To the park.|Where|What~Why|To the park = מקום ← Where.
C|Does he ___ English?|speak|speaks~speaking|אחרי Does הפועל בלי s.
C|Why do you smile?|Because I'm happy.|At school.~A smile.|על Why עונים ב-Because.|בחרי את התשובה המתאימה:

@questions m2
C|___ your brother play the drums?|Does|Do|your brother = he ← Does.
C|___ do you drink in the morning? Milk.|What|Where~Why|Milk = דבר ← What.
C|Do you like dogs?|Yes, I do.|Yes, I am.~Yes, I does.|על Do עונים ב-do: Yes, I do.|בחרי את התשובה המתאימה:
O|What do you eat for lunch?|does|What + do + you + eat.|סדרי את המילים לשאלה:

@questions m3
C|___ do they cry? Because they are sad.|Why|Where~What|Because ← Why.
C|___ we need our books today?|Do|Does|we ← Do.
C|Where does she sleep?|In her bed.|Because she's tired.~Yes, she does.|Where שואלת על מקום ← In her bed.|בחרי את התשובה המתאימה:
C|Which question is correct?|Do they play chess?|Does they play chess?~Do they plays chess?|they ← Do, והפועל play בלי s.|איזו שאלה נכונה?

@prepositions p1
S|🐱|table|on|cat|under~next to
S|🐶|table|under|dog|on~in
S|⚽|table|next|ball|under~on
S|🐱|box|in|cat|on~in front of
C|The big painting is ___ the wall. (על)|on|in~under|על = on.
C|The keys are ___ the small drawer. (בתוך)|in|on~next to|בתוך = in.
C|drawer|מגירה|ארון~קיר|drawer = מגירה.|מה פירוש המילה?|drawer
C|What is it? 🛏️|bed|sofa~desk|bed = מיטה.|מה זה?|bed

@prepositions p2
S|🧸|box|front|teddy bear|in~under
S|📚|box|on|books|in~next to
S|🎒|box|next|backpack|in front of~in
S|🐰|table|under|rabbit|on~next to
C|A tiny puppy is sleeping ___ the chair. (מתחת)|under|on~next to|מתחת = under.
C|The pencil holder is ___ the laptop. (ליד)|next to|in~under|ליד = next to.
C|closet|ארון בגדים|ספה~מנורה|closet = ארון בגדים.|מה פירוש המילה?|closet
C|What is it? 🛋️|sofa|bed~chair|sofa = ספה.|מה זה?|sofa

@prepositions p3
S|🐸|box|in|frog|on~next to
S|🍎|table|on|apple|under~in
S|🐢|box|front|turtle|on~in
S|👟|table|under|shoe|on~in front of
C|The backpack is ___ the closet door. (מול)|in front of|in~on|מול / לפני = in front of.
C|My shoes are ___ the bed. (מתחת)|under|in~on|מתחת = under.
C|wall|קיר|מיטה~כיסא|wall = קיר.|מה פירוש המילה?|wall
C|What is it? 🪑|chair|lamp~desk|chair = כיסא.|מה זה?|chair

@prepositions p4
S|🐱|table|next|cat|on~under
S|🦆|box|on|duck|in~under
S|🐶|box|next|dog|in~on
S|🎈|table|on|balloon|under~next to
C|The lamp is ___ the bed. (ליד)|next to|under~in|ליד = next to.
C|The books are ___ the shelf. (על)|on|under~in|על = on.
C|The clothes are ___ the closet. (בתוך)|in|on~next to|בתוך = in.
C|What is it? 💡|lamp|wall~bed|lamp = מנורה.|מה זה?|lamp

@prepositions p5
S|🐭|box|in|mouse|next to~on
S|🐼|table|under|panda|on~next to
S|🚗|box|front|car|on~in
S|🍌|box|on|banana|in~next to
C|The teacher stands ___ the class. (מול)|in front of|under~in|מול = in front of.
C|The cat is sleeping ___ the sofa. (על)|on|in~in front of|על = on.
C|desk|שולחן כתיבה|מגירה~ארון|desk = שולחן כתיבה.|מה פירוש המילה?|desk
C|The rug is ___ the table. (מתחת)|under|on~next to|מתחת = under.

@prepositions m1
S|🐱|table|under|cat|on~in
S|⚽|box|in|ball|on~next to
C|The picture is ___ the wall. (על)|on|in~under|על = on.
C|sofa|ספה|מיטה~כיסא|sofa = ספה.|מה פירוש המילה?|sofa

@prepositions m2
S|🐶|box|front|dog|in~on
S|🍎|table|next|apple|on~under
C|My pencils are ___ my pencil case. (בתוך)|in|on~under|בתוך = in.
C|chair|כיסא|שולחן~ארון|chair = כיסא.|מה פירוש המילה?|chair

@prepositions m3
S|🐰|box|on|rabbit|in~in front of
S|🎒|table|under|backpack|on~next to
C|The chair is ___ the desk. (ליד)|next to|in~on|ליד = next to.
C|lamp|מנורה|קיר~מגירה|lamp = מנורה.|מה פירוש המילה?|lamp
"""

# ---------------------------------------------------------------- lessons
UNITS = [
    {
        "id": "vowels", "icon": "🔤", "title_en": "Long & Short Vowels", "title_he": "תנועות ארוכות וקצרות",
        "blocks": [
            {"h": "מה זה תנועה?",
             "html": "באנגלית יש 5 אותיות שהן <b>תנועות</b>: {a, e, i, o, u}.<br>"
                     "לכל תנועה יש <b>שני צלילים</b>: צליל <b>קצר</b> וצליל <b>ארוך</b>. "
                     "במבדק תצטרכי לשמוע מילה ולזהות איזה צליל יש בה."},
            {"h": "תנועה קצרה 🐇",
             "html": "צליל <b>מהיר וקצר</b>. בדרך כלל במילים קצרות כמו {c**a**t, b**i**g, d**o**g, s**u**n}, בלי e בסוף.",
             "examples": [{"en": "cat", "he": "חתול. a קצרה"}, {"en": "big", "he": "גדול. i קצרה"},
                          {"en": "dog", "he": "כלב. o קצרה"}, {"en": "sun", "he": "שמש. u קצרה"}]},
            {"h": "תנועה ארוכה 🐢 = אומרת את השם שלה",
             "html": "כשהתנועה ארוכה, שומעים בדיוק את <b>השם של האות</b>, כמו כשאומרים את האלף-בית:",
             "table": {"head": ["Letter", "Says", "Example"],
                       "rows": [["A", "אֵיי", "cake, game"], ["I", "אַיי", "bike, kite"],
                                ["O", "אוֹ", "home, nose"], ["U", "יוּ", "cute, cube"]]}},
            {"h": "⭐ החוק של ה-e השקטה (Magic e)",
             "html": "כשמילה נגמרת ב-<b>e</b>, את ה-e <b>לא קוראים</b>. "
                     "אבל יש לה כוח קסם: היא <b>הופכת את התנועה שלפניה לארוכה</b>!<br>"
                     "{kit → kit**e**}<br>{hop → hop**e**}<br>{cut → cut**e**}<br>{cap → cap**e**}",
             "tip": "גם הצירוף <b>oa</b> עושה O ארוכה: {box → b**oa**t}"},
            {"h": "שמעי את ההבדל 👂", "pairs": [
                ["cap", "cape"], ["bit", "bite"], ["kit", "kite"], ["hop", "hope"], ["not", "note"],
                ["cut", "cute"], ["tub", "tube"], ["tap", "tape"], ["pin", "pine"], ["mad", "made"],
                ["cub", "cube"], ["rob", "robe"]]},
            {"h": "איך פותרים שאלת שמיעה?",
             "steps": ["הקשיבי לצליל <b>באמצע</b> המילה.",
                       "שמעת את <b>השם של האות</b> (אֵיי, אַיי, אוֹ, יוּ)? ← התנועה ארוכה, ובכתיבה יש <b>e בסוף</b>.",
                       "שמעת צליל <b>קצר ומהיר</b>? ← התנועה קצרה, ו<b>אין e</b> בסוף.",
                       "אפשר ללחוץ שוב על 🔊 ולהקשיב עוד פעם. לא ממהרים!"]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["bik", "bike", "שומעים i ארוכה? צריך e בסוף."],
                ["kit = עפיפון", "kite = עפיפון", "kit (בלי e) זו מילה אחרת עם i קצרה."],
                ["hop = תקווה", "hope = תקווה", "בלי e זו מילה אחרת: hop = לקפוץ."]]},
        ],
    },
    {
        "id": "tobe", "icon": "🙋‍♀️", "title_en": "Verb \"To Be\"", "title_he": "הפועל להיות: am / is / are",
        "blocks": [
            {"h": "מה זה to be?",
             "html": "{to be} = <b>להיות</b>. בעברית אומרים \"אני תלמידה\" בלי שום פועל, "
                     "אבל באנגלית <b>חייבים</b> לשים את הפועל להיות:<br>"
                     "{I **am** a student.} = אני תלמידה.<br>"
                     "בלי am / is / are המשפט באנגלית לא נכון!"},
            {"h": "איזו צורה לבחור?",
             "table": {"head": ["Who", "To be", "Example"],
                       "rows": [["I", "am", "I am happy."],
                                ["He / She / It", "is", "She is my friend."],
                                ["We / You / They", "are", "They are at school."]]}},
            {"h": "איך יודעים מה לבחור? 🤔",
             "steps": ["<b>אדם אחד או דבר אחד</b> (כמו he / she / it) ← <b>is</b>: {Dana is, the dog is, my bag is}",
                       "<b>יותר מאחד</b> (כמו they) ← <b>are</b>: {Dana and Tom are, the dogs are, my parents are}",
                       "<b>טריק:</b> {My sister and I} = אנחנו = we ← <b>are</b>",
                       "<b>you</b> תמיד עם <b>are</b>, גם כשמדברים לאדם אחד: {You are my friend.}"]},
            {"h": "קיצורים",
             "html": "באנגלית מדוברת מקצרים: {I am = I'm} · {he is = he's} · {she is = she's} · {it is = it's} · {we are = we're} · {they are = they're}"},
            {"h": "שלילה (-)",
             "html": "מוסיפים <b>not</b> אחרי הפועל:",
             "table": {"head": ["Full", "Short"],
                       "rows": [["I am not", "I'm not"], ["He is not", "He isn't"], ["They are not", "They aren't"]]},
             "examples": [{"en": "I am not tired.", "he": "אני לא עייפה."},
                          {"en": "He isn't sad. He is happy!", "he": "הוא לא עצוב. הוא שמח!"},
                          {"en": "We aren't at the park; we are at the library.", "he": "אנחנו לא בפארק, אנחנו בספרייה."}]},
            {"h": "שאלה (?)",
             "html": "בשאלה הפועל <b>קופץ להתחלה</b>:<br>"
                     "{He is happy. → **Is** he happy?}<br>{They are at home. → **Are** they at home?}<br><br>"
                     "<b>תשובות קצרות</b> חוזרות על אותו פועל:",
             "examples": [{"en": "Is he happy? Yes, he is.", "he": "האם הוא שמח? כן."},
                          {"en": "Are they happy today? Yes, they are.", "he": "האם הם שמחים היום? כן."},
                          {"en": "Are you ten? No, I am not.", "he": "את בת עשר? לא."}]},
            {"h": "שאלות עם מילת שאלה",
             "examples": [{"en": "Where is my green jacket?", "he": "איפה המעיל הירוק שלי?"},
                          {"en": "What is your name?", "he": "מה השם שלך?"},
                          {"en": "How old are you?", "he": "בת כמה את?"},
                          {"en": "Where are my shoes?", "he": "איפה הנעליים שלי? (הרבה ← are)"}]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["I is happy.", "I am happy.", "עם I תמיד am."],
                ["She happy.", "She is happy.", "אסור לשכוח את הפועל!"],
                ["They is at school.", "They are at school.", "they ← are."],
                ["Is they happy?", "Are they happy?", "they ← Are, גם בשאלה."]]},
        ],
    },
    {
        "id": "present_pos", "icon": "➕", "title_en": "Present Simple (+)", "title_he": "הווה פשוט: משפט חיובי",
        "blocks": [
            {"h": "מתי משתמשים בהווה פשוט?",
             "html": "בהווה פשוט מדברים על דברים שקורים <b>בדרך כלל, תמיד, כל יום</b>: הרגלים ועובדות.<br>"
                     "מילים שרומזות שזה הווה פשוט: {every day} · {every morning} · {on Sundays} · {always} · {usually} · {often}",
             "examples": [{"en": "I go to school every day.", "he": "אני הולכת לבית הספר כל יום."},
                          {"en": "They read books every evening.", "he": "הם קוראים ספרים כל ערב."}]},
            {"h": "⭐ החוק המרכזי",
             "table": {"head": ["Who", "Verb", "Example"],
                       "rows": [["I / You / We / They", "play", "They play."],
                                ["He / She / It", "play**s**", "She plays."]]},
             "html": "עם <b>he / she / it</b> מוסיפים <b>s</b> לפועל. עם כל השאר הפועל נשאר כמו שהוא."},
            {"h": "איך יודעים שזה he / she / it?",
             "steps": ["<b>אדם אחד</b>: {Daniel, my sister, Mom, the teacher} ← מוסיפים s: {Daniel walks.}",
                       "<b>דבר או חיה אחת</b>: {the cat, my dog, the sun} ← מוסיפים s: {The cat sleeps.}",
                       "<b>שניים או יותר</b>: {Tom and Anna, my friends, the kids} = they ← בלי s: {My friends play.}"]},
            {"h": "מתי מוסיפים es במקום s?",
             "html": "כשהפועל נגמר באחת מהאותיות האלה, מוסיפים <b>es</b>:",
             "table": {"head": ["Ending", "Verb", "He / She / It"],
                       "rows": [["sh", "wash, brush", "washes, brushes"], ["ch", "watch, catch", "watches, catches"],
                                ["s", "kiss", "kisses"], ["x", "fix", "fixes"], ["o", "go, do", "goes, does"]]},
             "tip": "נסי להגיד \"watchs\". קשה, נכון? בגלל זה מוסיפים es!"},
            {"h": "דוגמאות", "examples": [
                {"en": "My sister drinks milk.", "he": "אחותי שותה חלב."},
                {"en": "Daniel walks to school.", "he": "דניאל הולך לבית הספר."},
                {"en": "She watches TV after school.", "he": "היא צופה בטלוויזיה אחרי בית הספר."},
                {"en": "My dad goes to work by bus.", "he": "אבא שלי נוסע לעבודה באוטובוס."},
                {"en": "We live in Tel Aviv.", "he": "אנחנו גרים בתל אביב."}]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["He play football.", "He plays football.", "he ← צריך s."],
                ["They plays football.", "They play football.", "they ← בלי s."],
                ["She watchs TV.", "She watches TV.", "watch נגמר ב-ch ← es."],
                ["My friends likes pizza.", "My friends like pizza.", "my friends = they ← בלי s."]]},
        ],
    },
    {
        "id": "present_neg", "icon": "➖", "title_en": "Present Simple (-)", "title_he": "הווה פשוט: משפט שלילי",
        "blocks": [
            {"h": "איך אומרים \"לא\"?",
             "html": "בהווה פשוט <b>אי אפשר</b> לשים not ישר ליד הפועל. למשל {I not play} זו טעות!<br>"
                     "צריך מילת עזר: <b>don't</b> או <b>doesn't</b>.<br>"
                     "{don't = do not} · {doesn't = does not}",
             "table": {"head": ["Who", "Negative", "Example"],
                       "rows": [["I / You / We / They", "don't + verb", "We don't play."],
                                ["He / She / It", "doesn't + verb", "She doesn't play."]]}},
            {"h": "⭐ החוק הכי חשוב: ה-s עוברת ל-doesn't",
             "html": "אחרי <b>doesn't</b> הפועל תמיד <b>בלי s</b>.<br>"
                     "{She like**s** apples. → She doe**s**n't like apples.}<br>"
                     "ה-s לא נעלמה. היא <b>עברה</b> ל-does!"},
            {"h": "3 צעדים להפוך משפט לשלילה",
             "steps": ["מי עושה את הפעולה? he / she / it, או I / you / we / they?",
                       "בוחרים: he / she / it ← <b>doesn't</b>. כל השאר ← <b>don't</b>.",
                       "מורידים את ה-s (או es) מהפועל."],
             "examples": [{"en": "Daniel walks to school. Daniel doesn't walk to school.", "he": "Daniel = he ← doesn't ← walk"},
                          {"en": "He drives a fast car. He doesn't drive a fast car.", "he": "הוא לא נוהג במכונית מהירה."},
                          {"en": "They study on Sundays. They don't study on Sundays.", "he": "הם לא לומדים בימי ראשון."},
                          {"en": "We play tennis. We don't play tennis.", "he": "אנחנו לא משחקים טניס."}]},
            {"h": "don't או isn't? 🤔",
             "steps": ["יש במשפט <b>פועל רגיל</b> (play, like, eat, go)? ← <b>don't / doesn't</b>: {She doesn't like fish.}",
                       "אין פועל אחר, רק תיאור או מקום (happy, hungry, at home)? ← <b>am not / isn't / aren't</b>: {She isn't hungry.}"]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["He don't like fish.", "He doesn't like fish.", "he ← doesn't."],
                ["She doesn't likes apples.", "She doesn't like apples.", "אחרי doesn't בלי s."],
                ["I not play.", "I don't play.", "צריך don't."],
                ["He isn't like fish.", "He doesn't like fish.", "like הוא פועל ← doesn't."]]},
        ],
    },
    {
        "id": "questions", "icon": "❓", "title_en": "Present Questions", "title_he": "שאלות: Do / Does / Where / What / Why",
        "blocks": [
            {"h": "שאלות כן / לא",
             "html": "בהווה פשוט פותחים שאלת כן/לא ב-<b>Do</b> או <b>Does</b>:",
             "table": {"head": ["Who", "Start with", "Example"],
                       "rows": [["I / you / we / they", "Do", "Do they watch movies?"],
                                ["he / she / it", "Does", "Does she play the piano?"]]}},
            {"h": "⭐ אחרי Does הפועל בלי s",
             "html": "{She play**s** the piano. → **Does** she play the piano?}<br>"
                     "בדיוק כמו בשלילה: ה-s עוברת ל-does."},
            {"h": "תשובות קצרות",
             "html": "עונים עם אותה מילה שפתחה את השאלה:",
             "examples": [{"en": "Do you like pizza? Yes, I do.", "he": "כן."},
                          {"en": "Do they play tennis? No, they don't.", "he": "לא."},
                          {"en": "Does she like cats? Yes, she does.", "he": "כן."},
                          {"en": "Does your dad cook? No, he doesn't.", "he": "לא."}]},
            {"h": "מילות שאלה",
             "table": {"head": ["Word", "Meaning", "Answer about", "Example answer"],
                       "rows": [["Where", "איפה", "מקום", "In the box."], ["What", "מה", "דבר / פעולה", "Pasta."],
                                ["Why", "למה", "סיבה", "Because it's cold."]]}},
            {"h": "סדר המילים בשאלה",
             "html": "{Where / What / Why} + {do / does} + מי + פועל + ...?",
             "examples": [{"en": "Where do you store your toys? In the box.", "he": "איפה את שומרת את הצעצועים? בקופסה."},
                          {"en": "What does he want for dinner? Pasta.", "he": "מה הוא רוצה לארוחת ערב? פסטה."},
                          {"en": "Why do they wear coats? Because it's cold.", "he": "למה הם לובשים מעילים? כי קר."}]},
            {"h": "איך יודעים איזו מילת שאלה? מסתכלים על התשובה! 👀",
             "steps": ["בתשובה יש <b>מקום</b> ({in the park, at school}) ← <b>Where</b>",
                       "בתשובה יש <b>דבר או פעולה</b> ({pizza, I play}) ← <b>What</b>",
                       "התשובה מתחילה ב-<b>Because</b> ← <b>Why</b>"]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["Does she plays?", "Does she play?", "אחרי Does בלי s."],
                ["Do he like cats?", "Does he like cats?", "he ← Does."],
                ["Where you live?", "Where do you live?", "לא לשכוח do!"],
                ["Does she like cats? Yes, she is.", "Yes, she does.", "על Does עונים ב-does."]]},
        ],
    },
    {
        "id": "prepositions", "icon": "🛋️", "title_en": "Prepositions & Room", "title_he": "מילות יחס ומילים של החדר",
        "blocks": [
            {"h": "מילות יחס אומרות איפה משהו נמצא",
             "html": "לחצי על כל תמונה כדי לשמוע משפט.",
             "preps": [{"en": "in", "he": "בתוך", "pos": "in"}, {"en": "on", "he": "על", "pos": "on"},
                       {"en": "under", "he": "מתחת ל-", "pos": "under"},
                       {"en": "in front of", "he": "מול / לפני", "pos": "front"},
                       {"en": "next to", "he": "ליד", "pos": "next"}]},
            {"h": "⭐ שימי לב",
             "steps": ["{in front of} ו-{next to} הן <b>כמה מילים יחד</b>. אסור לשכוח אף אחת!",
                       "{in front of} = <b>מול / לפני</b>: משהו נמצא קדימה, בין העיניים שלך לבין הדבר.",
                       "{next to} = <b>ליד</b>: משהו נמצא בצד.",
                       "{in} = <b>בתוך</b>: משהו נמצא בפנים (במגירה, בקופסה, בארון)."]},
            {"h": "איך בונים משפט?",
             "html": "{The cat} + {is} + {under} + {the table.}<br>"
                     "דבר אחד ← <b>is</b>: {The cat is on the bed.}<br>"
                     "כמה דברים ← <b>are</b>: {The books are on the shelf.}",
             "examples": [{"en": "Where is the cat? It's under the bed.", "he": "איפה החתול? מתחת למיטה."},
                          {"en": "Where are my shoes? They're next to the door.", "he": "איפה הנעליים שלי? ליד הדלת."}]},
            {"h": "מילים של החדר", "vocab": [
                {"en": "wall", "he": "קיר", "emoji": "🧱"}, {"en": "sofa", "he": "ספה", "emoji": "🛋️"},
                {"en": "chair", "he": "כיסא", "emoji": "🪑"}, {"en": "desk", "he": "שולחן כתיבה", "emoji": "✏️"},
                {"en": "closet", "he": "ארון בגדים", "emoji": "👗"}, {"en": "drawer", "he": "מגירה", "emoji": "🗄️"},
                {"en": "bed", "he": "מיטה", "emoji": "🛏️"}, {"en": "lamp", "he": "מנורה", "emoji": "💡"},
                {"en": "door", "he": "דלת", "emoji": "🚪"}, {"en": "window", "he": "חלון", "emoji": "🪟"},
                {"en": "shelf", "he": "מדף", "emoji": "📚"}, {"en": "rug", "he": "שטיח", "emoji": "🟫"},
                {"en": "laptop", "he": "מחשב נייד", "emoji": "💻"}, {"en": "painting", "he": "תמונה (ציור)", "emoji": "🖼️"}]},
            {"h": "משפטים מהחומר של המורה", "examples": [
                {"en": "The big painting is hung on the wall above the sofa.", "he": "התמונה הגדולה תלויה על הקיר מעל הספה."},
                {"en": "A tiny puppy is sleeping under the wooden chair.", "he": "גור קטנטן ישן מתחת לכיסא העץ."},
                {"en": "The pencil holder sits next to the laptop on the desk.", "he": "כלי העפרונות נמצא ליד המחשב, על השולחן."},
                {"en": "The backpack is placed in front of the closet door.", "he": "התיק מונח מול דלת הארון."},
                {"en": "A set of keys is kept in the small drawer.", "he": "צרור מפתחות שמור בתוך המגירה הקטנה."}]},
            {"h": "טעויות נפוצות", "mistakes": [
                ["The bag is in front the door.", "The bag is in front of the door.", "לא לשכוח of!"],
                ["The lamp is next the bed.", "The lamp is next to the bed.", "לא לשכוח to!"],
                ["The books is on the shelf.", "The books are on the shelf.", "books = הרבה ← are."]]},
        ],
    },
]

POS_EN = {"in": "in", "on": "on", "under": "under", "front": "in front of", "next": "next to"}
POS_HE = {"in": "בתוך", "on": "על", "under": "מתחת", "front": "מול / לפני", "next": "ליד"}
PLURAL_NAMES = {"books"}


def markup(text: str) -> str:
    """{english} -> left-to-right span, **x** -> bold."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\{([^{}]+)\}", r'<span dir="ltr">\1</span>', text)


def parse_item(line: str, item_id: str) -> dict:
    f = [x.strip() for x in line.split("|")]
    kind = f[0]
    wrongs = lambda s: [w.strip() for w in s.split("~") if w.strip()]
    if kind == "C":
        prompt, answer, wr, why = f[1], f[2], wrongs(f[3]), f[4]
        item = {"id": item_id, "type": "choice", "prompt": prompt, "answer": answer,
                "options": [answer] + wr, "why": why}
        if len(f) > 5 and f[5]:
            item["he"] = f[5]
        if len(f) > 6 and f[6]:
            item["say"] = f[6]
        return item
    if kind == "F":
        word, ls, why = f[1], f[2], f[3]
        opts = ["Long - ארוכה", "Short - קצרה"]
        return {"id": item_id, "type": "choice", "prompt": word, "fixed": True, "options": opts,
                "answer": opts[0] if ls == "L" else opts[1], "say": word, "why": why,
                "he": f"האם התנועה במילה ארוכה או קצרה?"}
    if kind == "L":
        word, wr, why = f[1], wrongs(f[2]), f[3]
        return {"id": item_id, "type": "listen", "say": word, "answer": word, "options": [word] + wr, "why": why}
    if kind == "O":
        answer, dis, why, he = f[1], wrongs(f[2]), f[3], f[4]
        return {"id": item_id, "type": "order", "answer": answer, "distractors": dis, "why": why, "he": he}
    if kind == "S":
        emoji, ref, pos, name, wr = f[1], f[2], f[3], f[4], wrongs(f[5])
        be = "are" if name in PLURAL_NAMES else "is"
        ans = POS_EN[pos]
        return {"id": item_id, "type": "scene", "obj": emoji, "ref": ref, "pos": pos,
                "prompt": f"Where {be} the {name}?", "answer": ans, "options": [ans] + wr,
                "say": f"The {name} {be} {ans} the {ref}.",
                "why": f"{POS_HE[pos]} ← {ans}."}
    raise ValueError(f"unknown line type: {line}")


def main():
    sets = {}  # (unit, "p1") -> [items]
    current = None
    for raw in QUESTIONS.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("@"):
            unit, key = line[1:].split()
            current = (unit, key)
            sets[current] = []
            continue
        unit, key = current
        sets[current].append(parse_item(line, f"{unit}-{key}-{len(sets[current]) + 1}"))

    problems = []
    out_units = []
    for num, u in enumerate(UNITS, start=1):
        practices = [sets.get((u["id"], f"p{k}"), []) for k in range(1, PRACTICES + 1)]
        mocks = [sets.get((u["id"], f"m{k}"), []) for k in range(1, MOCKS + 1)]
        for k, p in enumerate(practices, 1):
            if len(p) != PRACTICE_LEN:
                problems.append(f"{u['id']} p{k}: {len(p)} items")
        for k, m in enumerate(mocks, 1):
            if len(m) != MOCK_PER_UNIT:
                problems.append(f"{u['id']} m{k}: {len(m)} items")
        for it in [i for s in practices + mocks for i in s]:
            if it["type"] != "order":
                if len(set(it["options"])) != len(it["options"]):
                    problems.append(f"{it['id']}: duplicate options")
                if len(it["options"]) < 2:
                    problems.append(f"{it['id']}: <2 options")
            if not it.get("why"):
                problems.append(f"{it['id']}: missing why")
            if it["type"] == "choice" and "___" not in it["prompt"] and not it.get("he"):
                problems.append(f"{it['id']}: needs a Hebrew instruction")
        blocks = []
        for b in u["blocks"]:
            nb = dict(b)
            for key in ("h", "html", "tip"):
                if key in nb:
                    nb[key] = markup(nb[key])
            if "steps" in nb:
                nb["steps"] = [markup(s) for s in nb["steps"]]
            if "table" in nb:
                nb["table"] = {"head": nb["table"]["head"],
                               "rows": [[markup(c) for c in r] for r in nb["table"]["rows"]]}
            blocks.append(nb)
        out_units.append({"id": u["id"], "num": num, "icon": u["icon"], "title_en": u["title_en"],
                          "title_he": u["title_he"], "lesson": blocks, "practices": practices, "mocks": mocks})

    all_ids = [i["id"] for u in out_units for s in u["practices"] + u["mocks"] for i in s]
    if len(all_ids) != len(set(all_ids)):
        problems.append("duplicate ids")
    unused = [k for k in sets if k[0] not in {u["id"] for u in UNITS}]
    if unused:
        problems.append(f"sets for unknown units: {unused}")
    if problems:
        raise SystemExit("PROBLEMS:\n" + "\n".join(problems))

    data = {"title": "הכנה למבדק באנגלית", "units": out_units}
    OUT.write_text(
        "// GENERATED by scripts/build_exam_data.py - edit the content there, not here.\n"
        "const EXAM_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out_units)} units, {len(all_ids)} questions")


if __name__ == "__main__":
    main()
