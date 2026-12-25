import {NARRATION} from './narration.js';
// Everything the characters say out loud. source/voices.py records each line to audio/voice/<id>.mp3
// [who, text]                          one line. 'Hero' is the player's character, 'Dax!' is Dax shouting through a door, '' is narration (never voiced)
// [who, text, [[label, lines], ...]]   a line the player answers: pick a label, then its lines play
// [who, text, [...], again]            a line with several questions: after each one `again` is asked, until the last label ends it
// when he touches the crystal
export const SCREAM=[['Hero','MAX!!!!!!!!'],['Sable','MAX!!!!!!!!']],SCREAM2=[['Hero','BRO!!!!!!!!'],['Sable','WHAT ARE YOU DOING!!!!!!!!']],screams=()=>names.Dax===USUAL.Dax?SCREAM:SCREAM2;      // the second pair is for a Max who was given another name
// short shouts in the middle of a fight
export const BARK={
 hero:{zap:["Catch this!","Here, take the spark!"],both:["Together!","Ready when you are."],fear:["Nope. Nope, nope, nope.","You take this one!"],special:["Here goes!","This one's gonna hurt.","Hold still!"],magic:["Try this!","Okay, big spark!","Stand back!"],heal:["Hang in there.","I've got you.","Deep breath."],item:["Good thing I packed this.","This should help."],super:["This ends now!","One! Two! Three!"],parry:["Nope!","Saw that coming.","Too slow!"],low:["I'm fine. I'm mostly fine.","That one really hurt."],win:["Is everybody okay?","That was way too close.","We did it!"]},
 dax:{both:["Light me up!","Oh, that tingles!"],fear:["You go first!","Nope! I am not here!"],special:["Watch this!","Boot to the face!","My turn!"],magic:["Hot, hot, hot!","I can't believe I can do this!"],heal:["Walk it off!"],item:["Snack break!","Ooh, what's in this one?"],super:["Everybody dance!","I've been waiting all day for this!"],parry:["Ha! Missed me!","Nice try!","Is that all you've got?"],low:["Okay. Ow. Okay.","I'm seeing two of everything."],win:["Did you see that? Tell me you saw that!","Who's next?","I'm so hungry now."]},
 sable:{both:["On your mark.","Right behind you."],fear:["It can't see me if I can't see it.","I don't like ghosts. I don't like ghosts!"],special:["I'll take that.","You won't need this."],magic:["Mind the water.","Here comes the tide.","Get out of the way!"],heal:["Hold still. This tickles.","Don't make me do this twice."],item:["Drink up.","Please don't spill it."],super:["You should have stayed home.","Winter is early this year."],parry:["Really?","Not today.","Too obvious."],low:["I hate this. I hate this so much.","A little help, please?"],win:["Well. That was loud.","Nobody touch anything.","And that's why I read books."]}};
export const LINES={
 shout1:[['Dax!','Hey! You up?']],
 shout2:[['Dax!','Come on, man, wake UP!']],
 shouts:[['Dax!',"I know you're in there!"],['Dax!','Any day now!'],['Dax!',"I'm not leaving, you know!"],['Dax!','Ow. My hand hurts!']],
 bed:{neat:"Your bed looks very neat. You decide not to ruin it.",made:"You make your bed. It actually looks pretty good.",mom:[['Mom',"You made your bed? Are you feeling okay?"],['Hero',"I'm trying something new."]]},
 mom:{
  bye:[['Mom',"Don't forget to save the game!"]],
  food:[['Mom',"There's a big pot of stew on the stove. You're not going anywhere on an empty stomach. Do you want some to take with you?",[
    ["Yes, please!",[['Hero',"Yes, please! It smells amazing."],['Mom',"Three jars. One for you, one for Dax, and one for when you get lost."],['Hero',"We're not going to get lost."],['Mom',"One for when you get lost."]]],
    ["Maybe later.",[['Hero',"Maybe later."],['Mom',"It'll be right here. It's always right here."]]]]]],
  refill:[['Mom',"Did you two finish all of it already?",[
    ["Can we have more?",[['Hero',"It was really good. Can we have some more?"],['Mom',"That's my favorite question. Here, three more jars."]]],
    ["Not right now.",[['Hero',"Yeah, but we're good for now."],['Mom',"Then come back when you're not good."]]]]]],
  first:[['Mom',"Morning, sleepyhead. Well, almost noon."],['Mom',"Can you please get the door? Somebody's been banging on it for ten minutes.",[
    ["I'm going.",[['Hero',"I'm going, I'm going."],['Mom',"Thank you. And do something about your hair."]]],
    ["Why didn't you open it?",[['Hero',"You're standing right there. Why didn't you open it?"],['Mom',"Because he's your friend, and I'm cooking."],['Hero',"Fair enough."]]],
    ['Five more minutes...',[['Hero',"What if we just stay really quiet?"],['Mom',"He can see you through the window, honey."]]]]]],
  met:[['Mom',"He's still out there, you know. I can hear him humming."]],
  asked:[['Mom',"I heard. Wolves, huh?"],['Hero',"Yeah. They took the supply cart."],['Mom',"And you two are going up there. By yourselves.",[
    ["We'll be fine.",[['Hero',"We'll be fine, Mom. We've trained for this."],['Mom',"I know. I still get to worry. That's the deal."]]],
    ["Somebody has to.",[['Hero',"If we don't do it, who will?"],['Mom',"You sound just like your father."],['Mom',"He was usually right, too. It was very annoying."]]],
    ["Honestly? I'm nervous.",[['Hero',"Honestly? I'm kind of nervous."],['Mom',"Good. Nervous people look where they're going."]]]]],
   ['Mom',"Okay. Your coat's in the wardrobe in your room. You are not climbing a mountain in a t-shirt."]],
  coat:[['Mom',"That coat still fits you!",[
    ["Where's my sword?",[['Hero',"Mom, where's my sword?"],['Mom',"On the wall in your room, right next to the wardrobe. It's as tall as I am, honey."],['Hero',"Right. I knew that."]]],
    ["Thanks, Mom.",[['Hero',"Thanks, Mom."],['Mom',"Now get your sword down off the wall. Carefully."]]]]]],
  geared:[['Mom',"Oh, look at you."],['Hero',"Mom. Don't cry."],['Mom',"I'm not crying, it's the onions. Now go, before I change my mind."]],
  geared2:[['Mom',"Take whatever you want from the cabinet. And bring Dax back in one piece."]],
  // the scene when you come home from the mountain
  done:[['Mom',"Is that you?"],['Hero',"It's me, Mom."],['Mom',"Oh, thank goodness. Let me look at you. Arms, legs, okay. Everything's still attached."],['Mom',"So? What happened up there?",[
    ["We got them all.",[['Hero',"They're gone. The whole pack, and the big one too."],['Mom',"I knew it. I told everyone at the market you'd do it."]]],
    ["Nothing much.",[['Hero',"Nothing much. We went for a walk."],['Mom',"Uh huh. And what's that on your sleeve? Is that a bite mark?"],['Hero',"No."],['Mom',"It has teeth in it."]]],
    ["It was close.",[['Hero',"It got pretty close at the end. That alpha was huge."],['Mom',"Come here."],['Mom',"I'm really glad you're home."]]]]],
   ['Mom',"Come to the table. You're not telling me another word until you've had some soup."],['Mom',"And leave the sword by the door. No swords at my table."]],
  done2:[['Mom',"Better?"],['Hero',"So much better."],['Mom',"You keep looking at the door. What is it?",[
    ["Somebody wants to meet me.",[['Hero',"There was this person in a black robe. They want to meet me behind the inn."],['Mom',"In an alley. In a robe. In the middle of summer."],['Hero',"When you say it like that, it sounds bad."],['Mom',"It is bad."]]],
    ["I just need some air.",[['Hero',"I just need some air. I won't be long."],['Mom',"You're a terrible liar. You get that from me."]]]]],
   ['Mom',"Take your sword. And if anybody offers you candy, you run."]],
  after:[['Mom',"There's more soup if you want it. There's always more soup."]]},
 dax:{
  // the first line breaks off right before the name, and the naming screen opens
  hello:['Hero',"Morning..."],named:['Hero',"Morning, Dax!",'Dax!'],
  meet:[['Dax',"You're alive lol, I was about to climb through the window."],['Dax',"Did you seriously sleep through all that?",[
    ["I was having a good dream.",[['Hero',"I was having a really good dream."],['Dax',"Was I in it?"],['Hero',"You were the knocking."]]],
    ["What do you want, Dax?",[['Hero',"What do you want, Dax?"],['Dax',"Wow. Good morning to you too."]]],
    ["Is something wrong?",[['Hero',"You never get up this early. What's wrong?"],['Dax',"Yeah. It's bad this time."]]]]],
   ['Dax',"Okay, so. The wolves came back last night. They got the supply cart, up on the mountain road."],['Hero',"Is everyone okay?"],['Dax',"The driver ran. He's fine. But all our food for the month was on that thing."],['Dax',"And he said there's a big one with them now. Like, really big. Red eyes and everything.",[
    ["How big?",[['Hero',"How big is really big?"],['Dax',"He did this with his arms."],['Dax',"And then he said, no, bigger."]]],
    ["Then let's go get it.",[['Hero',"Then let's go get it."],['Dax',"See, this is why I came here first."]]],
    ["Can't somebody else go?",[['Hero',"Isn't there, like, a guard for this?"],['Dax',"Pip is guarding the bridge. Pip is nine."],['Hero',"Okay. Yeah. We'll go."]]]]],
   ['Dax',"Grab your coat and your sword. I'll be right here."]],
  wait:[['Dax',"Coat, sword, then wolves. In that order."],['Dax',"I'll wait. I'm great at waiting."]],
  ready:[['Dax',"There he is! Okay, the coat's pretty cool."],['Dax',"You ready for this?",[
    ["Let's do it.",[['Hero',"Yeah. Let's do it."],['Dax',"That's what I'm talking about!"]]],
    ["Not even a little.",[['Hero',"Not even a little bit."],['Dax',"Me neither. Don't tell anyone."]]]]],
   ['Dax',"The gate's at the north end, past the bridge. If you've got any money, stop by the smith first."]],
  done:[['Dax',"So I told the baker about the big one, and now it's as tall as a house.",[
    ["It kind of was.",[['Hero',"I mean, it kind of was."],['Dax',"Right? I'm barely even lying."]]],
    ["Tell them the truth.",[['Hero',"Just tell them the truth. It was scary enough."],['Dax',"Okay, okay. A small house."]]]]]],
  done2:[['Dax',"Go see your mom, man. I'll catch up. I can smell the soup from here."]],
  trail:[['Dax',"Go ahead, I'm right behind you."],['Dax',"It's so cold. Why did I wear a vest?"],['Dax',"You hear that? No? Okay. Me neither. Let's keep moving."],['Dax',"When we get back, I'm eating for, like, two days."]],
  after:[['Dax',"Let's go home. I can't feel my toes."]]},
 won:[[['Dax',"Nice! One down. I bet the rest heard that, though."]],[['Dax',"Okay. That was the pack. So that just leaves the big guy."]]],
 ending1:[['Dax',"Is it dead? Poke it.",[
    ["You poke it.",[['Hero',"You poke it."],['Dax',"I kicked it like nine times. I've done my part."]]],
    ["It's over, Dax.",[['Hero',"It's over, Dax. We did it."],['Dax',"We did it. Oh man. I need to sit down."]]]]],
   ['Hero',"Wait. Look at the crystal."]],
 ending2:[['','The crystal lights up and starts to ring. Far below, the big fork in the village answers it.'],['Dax',"Whoa. I can feel that in my teeth."],['Hero',"The wolves must have been keeping it quiet somehow."],['Dax',"Then everybody down there can hear it right now."],['Dax',"Come on, let's walk back down. I want to see their faces."]],
 // he feels over the crystal, with only Max there to see it
 steal:{ring:'The crystal is ringing. You can feel it through your boots.',ask:'You could reach it from up there.',got:'You learned Lifesteal.',after:[['Dax',"Dude! It had you for a second there. Are you okay?"],['Hero',"I think so. My hand's all tingly."],['Dax',"Your sword is red."],['Hero',"It'll go away. Probably."],['Dax',"That's what you said about the wolves."]]},
 // walking back into the village after the alpha
 home1:[['Dax',"Hear that? The whole valley's humming."],['Hero',"I'd forgotten what it sounded like."],['Dax',"So how do we do this? Do we just walk in? Do we wave?",[
    ["Just act normal.",[['Hero',"Just act normal."],['Dax',"I don't know how to do that."]]],
    ["You should definitely wave.",[['Hero',"You should definitely wave."],['Dax',"I'm gonna wave."]]]]]],
 home2:[['Pip',"They're back! They're back! I saw them first!"],['Smith',"Ha! Look at that. Not even a scratch on my sword."],['Old Brannoch',"You hear it, don't you? Three weeks of quiet, and now listen to her sing."],['Pip',"Did you beat the big one? Was it scary? Did you cry?",[
    ["Dax cried.",[['Hero',"Dax cried."],['Dax',"It was windy!"]]],
    ["It was really scary.",[['Hero',"It was really scary. But we stuck together."],['Pip',"I'm gonna be like you when I'm ten."]]],
    ["It was easy.",[['Hero',"Easy. We didn't even break a sweat."],['Dax',"He's lying. I'm sweating right now."]]]]]],
 home3:[['Smith',"All right, all right, let them breathe. Tonight the drinks are on me."],['Dax',"Hey."],['Dax',"I was pretty scared up there, you know. I wouldn't have gone with anybody else.",[
    ["Me neither.",[['Hero',"Me neither."],['Dax',"Okay. Good. Never tell anyone I said that."]]],
    ["You were great, Dax.",[['Hero',"You were great up there, Dax. I mean it."],['Dax',"Stop it. I'm gonna cry, and this time it's not windy."]]],
    ["You owe me a nap.",[['Hero',"You still owe me a nap."],['Dax',"Ha! Deal. I won't knock until noon."]]]]],
   ],
 // at the table with Mom
 supper:[['Mom',"Careful. It's hot."],['Hero',"Ow. Hot. Hot. It's so good, though."],['Mom',"I just told you it was hot."],['Mom',"Slow down. Nobody's going to take it from you."],['Hero',"Max is in town. Somebody might."]],
 // he is still talking when somebody walks up behind them
 home4:[['Dax',"So what do we do first? I'm thinking food. And then a nap. And then more food, and then we go and tell everybody about the..."]],
// a stranger in a black robe cuts in
 robe1:[['???',"You're the ones who killed the alpha."],['Dax',"Whoa! Where did you come from?"],['???',"Meet me in the alley behind the inn. Later. Come alone."],['Hero',"Wait, who are you?"]],
 robe2:[['Dax',"Okay. What was that?",[
    ["No idea.",[['Hero',"I have no idea."],['Dax',"Black robe, creepy voice, dark alley. This is how people disappear, man."]]],
    ["I'm going.",[['Hero',"I think I'm gonna go."],['Dax',"Of course you are. If you're not back by morning, I'm taking your sword."]]],
    ["Nice robe, though.",[['Hero',"It was a pretty nice robe, though."],['Dax',"It was a really nice robe."]]]]],
   ['Dax',"Go see your mom first, though. She's gotta be worried sick. I'll be here, telling everyone how tall that wolf was."]],
 // behind the inn. '???' until the hood comes off, then Sable
 alley1:[['???',"You came."],['Hero',"You said to."],['???',"People don't usually listen to me when I'm wearing this thing. Hang on."]],
 alley2:[['Sable',"There. Much better. I can't see anything in there."],['Hero',"You're... not what I expected."],['Sable',"What did you expect?",[
    ["An old wizard.",[['Hero',"An old wizard. With a beard."],['Sable',"I'm working on the beard."]]],
    ["A kidnapper.",[['Hero',"Honestly? A kidnapper."],['Sable',"In an alley with laundry in it? Come on."]]],
    ["I had no idea.",[['Hero',"I really had no idea."],['Sable',"Good. That's kind of the point of the hood."]]]]],
   ['Sable',"So, what's your name, anyway?"],['Hero',"It's {me}."],['Sable',"{me}. Okay. I like it."]],
 mine:['Sable',"And I'm..."],named:['Sable',"And I'm Sable.",'Sable.'],
 alley2b:[['Sable',"I was up on the ridge today. I saw how you two beat those wolves."],['Sable',"I've been watching them for weeks. Nobody's ever gotten past the alpha. You did it in one afternoon."]],
 alley3:[['Sable',"There's something up on that mountain. Something the wolves were guarding. I've never shown it to anyone."],['Sable',"I want to show you. Will you follow me?",[
    ["Yes. Lead the way.",'follow'],
    ["No. Not right now.",'refuse']]]],
 alleyYes:[['Hero',"Okay. Lead the way."],['Sable',"Really? I mean, good. Stay close, and try to keep up."]],
// say no and there is only one answer left
 alleyNo:[['Hero',"No. Not right now. Sorry."],['Sable',"The world is going to end, bro.",[
    ["ok fine",'fine']]]],
 fine:[['Hero',"Okay, fine."],['Sable',"Great. Stay close, and try to keep up."]],
 // she says it at the shrine; then it is up to you. Dax has been following the whole time
 chosen:[['Sable',"So, here's the part that sounds crazy. You're the only one who can talk to it.",[
    ["You want me to talk to a rock?",[['Hero',"You want me to talk to a rock."],['Sable',"It's a crystal. And don't call it a rock, it can hear you."]]],
    ["Why me?",[['Hero',"Why me?"],['Sable',"I don't know! I've been trying for weeks. I sang to it. I yelled at it. Nothing."]]]]],
   ['Sable',"But when you beat the alpha, it rang. That was for you. I think it was saying hi."],['Sable',"Go on. Say something to it."]],
 waiting:[['Sable',"Just walk up and talk to it. Be polite."]],
 crys1:[['Hero',"Um. Hi."]],
 crys2:[['Sable',"It's working. It's actually working! What's it saying?"],['Hero',"It says... look behind you?"]],
 crys3:[['Dax',"I knew it! I knew you were up to something!"],['Hero',"Dax? Did you follow us?"],['Dax',"You snuck off with a stranger in a robe! Of course I followed you!"]],
 crys4:[['Dax',"Whoa. Why is it glowing?"],['Sable',"Don't touch it."],['Dax',"I'm gonna touch it."]],
 crys5:[['Sable',"No, no, no, do not touch it!"]],
 low:[['Sable',"Stay low and walk softly. If they can't see us, they can't chase us."],['Dax',"Me? Softly?"]],
 petal:[['Sable',"Before we go anywhere, take this. It's a Sunpetal."],['Hero',"You're giving me a flower?"],['Sable',"If one of us gets knocked out, it wakes them back up. I only have the one, so please don't put it in a vase."]],
 wake0:[['Dax',"Five more minutes..."]],
 wake1:[['Hero',"My head. Is everybody okay?"],['Dax',"I've got sand in my shoes. Why do I have sand in my shoes?"],['Dax',"Wait. Is that the ocean? We don't HAVE an ocean!"],['Sable',"You touched it."],['Dax',"It was glowing!"],['Sable',"I said don't touch it! That was the only rule!"],['Hero',"Okay. Nobody's hurt. So where are we?"],['Sable',"I have no idea. And I read a lot of maps."]],
 shoreDax:[['Dax',"I'm sorry about the crystal. A little bit. It was really shiny."]],
 shoreSable:[['Sable',"The sun's on the wrong side. We're a long way from your village."]],
 // the castle
 plan:[['Dax',"Okay, so that's a whole castle."],['Sable',"Where there's a castle, there's a library. And where there's a library, there's a map."],['Dax',"And where there's a kitchen, there's lunch."],['Hero',"We should go check it out. Somebody in there has to know where we are."],['Sable',"The road goes over that bridge. Come on."]],
 wisp1:[['Dax',"Is it just me, or did all the birds stop?"],['Sable',"Nobody move. We're not alone in here."]],
 wisp2:[['Dax',"Okay, that's a ghost! That's an actual ghost!"]],
 hint:[['Dax',"We're going right through it! Hey, maybe try magic?"],['Sable',"I have some magic. Let me try."]],
 wisp3:[['Dax',"Rule one. Never punch a ghost."],['Sable',"Most people know that one already."]],
 bridge1:[['Dax',"Hey. Did it just get really cold?"],['Sable',"Stop walking. There's something on the bridge."]],
 bridge2:[['Dax',"They were empty! I kicked one and there was nobody in there!"],['Sable',"Ghosts. Somebody's guards, by the look of the armor."],['Hero',"They had a crown on their shields. The castle has the same one."],['Dax',"So the haunted armor lives in the castle we want to visit. Great.",[
    ["Then let's find out why.",[['Hero',"Then let's find out why. Something's wrong in there."],['Sable',"I like the way you think. It's terrible, but I like it."]]],
    ["We could still go back.",[['Hero',"We could still go back to the beach."],['Dax',"And eat what, sand? No. Castle."]]]]]],
 court1:[['Dax',"Wow. This place is a wreck."],['Sable',"It wasn't left alone. Something broke it."],['Hero',"One of the doors is on the ground, and the other one's half open."],['Dax',"I'm just saying, in stories, the half open door is always the bad one."]],
 hall1:[['Hero',"More empty armor. Four of them. Walk quietly."],['Dax',"Relax. Nobody's quieter than me."]],
 coin:[['Dax',"That was my lucky coin."]],
 hall2:[['Sable',"Here they come!"]],
 king1:[['Dax',"Is that all of them?"],['Hero',"Wait. Up there, on top of the stairs."],['King',"You beat them. You actually beat them! Please, whoever you are, you have to listen to me."]],
 king2:[['King',"Oh no. Not you. Stay back! Stay away from me!"]],
 king3:[['King',"Help! Somebody help me!"]],
 king4:[['Dax',"Was that the king?"],['Sable',"He had a crown and a robe, so I'm going to say yes. And that thing's going to catch him."],['Hero',"How long does he have?"],['Sable',"At that speed? Six minutes. Maybe."],['Hero',"Then we've got six minutes. Come on!"]],
 left:[['Dax',"They stopped! They're just standing there, looking at us."],['Sable',"I don't think they want to leave the castle."],['Sable',"We should probably save the king, though."]],
 left2:['Sable',"We should probably save the king."],
 nag:['Sable',"We really should go back for the king. He can't hide forever."],
 // they stayed away too long
 gone1:[['Hero',"Hello? We're here to save you!"],['Dax',"Your Majesty? Kingy?"],['Sable',"There's nobody here."]],
 gone2:[['Dax',"Maybe he got away?"],['Sable',"Maybe. We were gone a long time."],['Hero',"Too long. We're too late."],['Dax',"There's a letter on his bed."]],
 letter:[['','"To whoever finds this. There is a crystal under my castle, and a secret way down to it. It starts at the top of the mountain trail."'],['','"The door only opens with a lever. My grandfather hid it in a bush. He never said which one. Please finish what I could not."']],
 gone3:[['Hero',"We'll find it. We owe him that."],['Sable',"Then let's go. Quietly."]],
 goneEnd:[['Dax',"So we have to look in every single bush on the mountain."],['Sable',"It's what his letter said. The trail starts right behind the castle."],['Hero',"This time we don't wait around."]],
 late:[['Sable',"No. We can still get this right. He ran through the door on the right, up the stairs."],['Dax',"Faster this time. Go, go!"]],
 vlocked:[['Hero',"It's locked. And that's a serious lock."],['Dax',"Somebody really didn't want visitors."],['Sable',"There's a moon on it. If there's a key, it'll be in the armory."]],
 spied:[['Hero',"Huh? Was somebody just standing there?"],['Dax',"Where? I don't see anybody."]],
 wiz0:[['Hero',"The moon key fits."]],
 keyA1:[['Sable',"There's probably a secret door somewhere in here that this key goes to."],['Dax',"Right now we need to focus on saving the king. Secret doors later."]],
 keyA2:[['Sable',"There's a moon on it, just like the one on that locked door!"],['Dax',"The door isn't going anywhere. The king might be. Right now we need to focus on saving the king."]],
 keyB1:[['Sable',"There's probably a secret door somewhere in here that this key goes to."],['Dax',"And now we've got all the time in the world to find it!"]],
 keyB2:[['Sable',"There's a moon on it. This is the key to that locked door!"],['Dax',"Then what are we waiting for?"]],
 keyKing:[['Dax',"The key fits, I know, I want to look too. But the king is still up there, and the clock is ticking."],['Hero',"We can come back later. Or we can be really, really quick."]],
 keyC1:['Sable',"We still have that key with the moon on it. We should go find out what door it goes to."],
 keyC2:['Sable',"We still have the moon key. Let's go unlock that door!"],
 maze1:[['Dax',"Who puts a maze behind a locked door?"],['Sable',"Somebody who really doesn't want to be found. And it's warm in here. Those are fire knights."],['Hero',"Stay close. And nobody split up."]],
 maze2:['Sable',"The fire turned purple. Somebody powerful is right behind that door."],
 wiz1:[['Sable',"Wait. Look at those crystals. Somebody's been casting in here for a very long time."],['Dax',"Is that a wizard hat? On a suit of armor?"],['Sable',"That's no guard. That was the king's sorcerer. Don't let it finish a spell!"]],
 wiz2:[['Dax',"It dropped its staff. Dibs!"],['Sable',"Max. Put it down before you turn into something."],['Sable',"It's still warm. I think it likes me."]],
 save1:[['King',"Please! I'll give you anything! Take the castle!"],['King',"Not the beard! Please, anything but the beard!"]],
 thanks:[['King',"Is it gone? Can I open my eyes?"],['Hero',"It's gone. Are you hurt?"],['King',"Only my pride. And I sat on a candle. Thank you. All of you."],['Hero',"What happened here?",[
    ["Who are those knights?",[['King',"My own guards. Good people. Some of them taught me to ride."]]],
    ["Why are you alone?",[['King',"Everybody who could run, ran. I told them to. Then I couldn't find my shoes."],['Dax',"Honestly? Relatable."]]]]],
   ['King',"There's a crystal under this castle. It used to sing. One night it stopped, and in the morning my guards were like that."],['Sable',"A crystal that went quiet. Just like yours."]],
 scroll:[['King',"That's a scroll of fire magic. One of you can learn a fire spell with it. Only one, because the words burn up while you read them."]],
 keep:[['King',"Take your time. It's waited eighty years already."]],
 learn:{hero:[['Hero',"My hands are warm. Is that normal?"],['King',"Perfectly normal. Just don't sneeze."]],dax:[['Dax',"I can punch AND I can do fire? This is the best day of my life."],['Sable',"We're all going to die."]],sable:[['Sable',"Water and fire. My teacher said nobody could hold both."],['Dax',"So are you gonna, like, turn into steam?"]]},
 go:[['King',"The guards are quiet for now. The hallway should be safe."],['Dax',"Why would you say that? Why would you ever say that out loud?"]],
 res:[['Hero',"That's him! Stand back."],['Dax',"There he is! And there's one of them right on top of him!"],['Sable',"It hasn't even noticed us."],['Hero',"Then we get it from behind. Go!"]],
 crate:[['King',"I don't have much left to give. But there's something in my old crate. Come with me."],['King',"Here it is! I hid it in the straw. Nobody ever looks in the straw."]],
 tea:[['King',"You all look dreadful. Would you like a cup of tea? It's very refreshing."],['King',"Another cup of tea?"],['King',"More for me, then."],['Dax',"That's the best thing I ever drank. I can feel my elbows again!"],['King',"It's the mint. I grow it in my boots."]],
 king5:[['King',"I'll stay right here, behind you. Far behind you."]],
 giant0:[['Dax',"Huh. It really is quiet. Okay, King, I take it all back."]],
 giantK:[['King',"I'll be in here! Good luck!"]],
 giant1:[['Dax',"Guys. Tell me that's a statue."],['Sable',"Statues don't walk."]],
 giant2:[['Hero',"It's too big for the doors in here. Run for the front door!"],['Dax',"Big is not the same as slow! Go, go, go!"]],
 run1:['Sable',"The way you ran up that mountain is not going to work here! Faster!"],
 catch1:['Dax',"It jumped! Nothing that big should be able to jump!"],
 catch2:['Sable',"It cut us off! Turn around and fight!"],
 catch3:['Dax',"Again? Fine! One more time!"],
 run2:['Dax',"Jump over it! Don't stop!"],
 run3:['Sable',"Knights! Go around them!"],
 giant3:['Sable',"It doesn't use the doors. It makes its own!"],
 crash:[['Dax',"It forgot to duck."],['Sable',"All that armor, and nobody ever told it about doorways."],['Sable',"We should go check on the king."]],
 crash2:[['King',"Something shook the whole castle! My crown fell off twice! Is it gone?"],['Dax',"The front door got it."],['King',"Oh. I was going to give my sword to whoever beat it. I can't give a sword to a door."]],
 rack1:[['Hero',"Look at all these. Maybe I should take one."],['Dax',"Ooh, this one looks sharp!"],['Hero',"Oh well. Never mind, I guess."],['Dax',"It was like that when I found it."]],
 rack2:[['Hero',"I think we've broken enough of them."]],
 shade:[['Dax',"The armor's gone and it's still here!"],['Sable',"Swords won't touch it now. Use magic!"]],
 end1:[['Dax',"Is it over? I can't feel my arms. Or my legs."],['Sable',"It's over. Did you see it, right at the end? It bowed to us."]],
 end1b:[['Sable',"We should go check on the king."],['Hero',"Yeah. He's probably still hiding in his room."]],
 // somewhere else first: never been in the castle, the king is still running, or he is safe and waiting
 peakSkip:[['Dax',"Hey, why are we going this way? There's a whole castle right down there!"],['Dax',"We should go check out that castle first."]],
 townSkip:[['Dax',"Wait, why are we way out here? My shoes are full of sand."],['Dax',"I say we go check out that castle first. Then we can look at the town."]],
 peakLate:[['Dax',"Uh, why are we climbing a mountain? The king is still in that castle!"],['Sable',"With the thing that's chasing him. We should turn around."]],
 townLate:[['Dax',"Nice town. But isn't there a king who needs saving right now?"],['Sable',"There is. We should go back to the castle."]],
 peakKing:[['Dax',"Why are we going up here? We never even talked to the king."],['Sable',"He's lived here all his life. Let's ask him before we get lost."]],
 townKing:[['Dax',"A town! Do they have food? Wait. Didn't we forget somebody?"],['Sable',"The king. He's still waiting for us in the castle."]],
 bushNone:[['Hero',"Just leaves."]],
 outCrystal:[['Sable',"Maybe if we can find that crystal and touch it, we can teleport back to our town."],['Dax',"I'm really good at touching crystals."],['Hero',"That's how we got here."]],
 outKing:[['Sable',"The king might have directions back to our town. We should probably go talk to him."]],
 end2:[['King',"You did it. You actually did it! I heard the whole thing from under my bed!"],['King',"That was my captain. Forty knights couldn't have done that. There were three of you, and one of you doesn't even have a weapon!"],['Dax',"I have two. They're called hands."]],
 sword0:[['King',"Wait. Before I forget. Follow me. There's something on my wall I want you to have."]],
 sword:[['King',"This is my sword. I'm too weak to use it anymore."],['Hero',"You're giving me your sword?"],['King',"It was made for protecting people. The last time I used it, I cut a cake. Look after your friends with it."]],
 sword1:"You got the King's sword. With it, you sometimes jump in front of a friend. You still have to time the block.",sword2:"You got the King's sword. You can equip it in the menu.",
 secret:[['King',"All right. I've never told this to anybody. Come closer. Closer. That's too close."],['King',"There's a crystal under this castle, and there's a secret way down to it. It starts on the mountain."],['Sable',"A secret door? Where?"],['King',"At the top. But it only opens with a lever, and my grandfather hid the lever in a bush."],['Hero',"Which bush?"],['King',"He never said. He was very proud of that."],['Dax',"So we have to look in every single bush on the mountain."],['King',"Every single one. The trail starts right behind the castle. And be careful. Things live up there."]],
 king7:[['King',"The lever's in a bush, up on the mountain trail behind the castle. Look in all of them!"]],
 king8:[['King',"You found it? Grandfather would be furious. Go on, see what's down there!"]],
 peakSign:"Mountain trail. Under it, in very old letters: please do not touch the bushes.",
 cliff:"A flat piece of cliff with ivy all over it. There's a crown carved into the stone, almost worn away.",
 bush:{again:"You've already looked in this one.",used:"The king's secret lever. It's stuck in place now.",
  frog:[['',"A frog looks up at you. It was here first."],['Dax',"Sorry, sir."]],sock:[['',"There's one very old sock in here."],['Hero',"Do you think it was the grandfather's?"],['Sable',"Put it back. Put it back right now."]],
  Tonic:"Somebody lost a Tonic in here.",Ether:"A bottle of Ether is stuck between the branches.",gold:"There's a purse in here, with 80 gold in it.",
  hopperP:[['Hero',"Is it just me, or is this bush breathing?"]],hornetsP:[['Dax',"Do you hear buzzing?"],['Sable',"Get away from that bush!"]],wolvesP:[['Sable',"Bushes don't growl."]],
  lever:[['Hero',"There's something metal in here. Guys? I think this is it!"],['Dax',"Pull it! Pull it, pull it, pull it!"]],opened:[['Dax',"WHAT was that?!"],['Sable',"It came from the top of the mountain. Something really big just moved."],['Hero',"I think the lever did that. Come on, let's go look."]]},
 blast:[['Dax',"Whoa. That's a giant stone door. And it's very closed."],['Hero',"I bet it's the lever. If we find it and pull it, maybe this door opens."],['Sable',"Or I could just blast it open."],['Dax',"Ooh. Do that one."],['Sable',"..."],['Dax',"There's not even a scratch on it."],['Hero',"Maybe one day, Sable."],['Sable',"Not one word to anybody. Let's go find the stupid lever."]],
 hole:[['Dax',"There was a door here. Now there's just a giant hole shaped like a door."],['Sable',"So that's what the noise was. It goes deep into the mountain."],['Hero',"Then that's where we're going."]],
 crypt:[['Sable',"This place is old. Way older than the castle."],['Dax',"Blue fire, huge statues, no people. Guys, I think this is a dungeon."],['Hero',"Stay close."]],
 locked:[['Hero',"It's locked."],['Dax',"We pulled a secret lever to open a secret door, and there's another door? Who builds like that?"],['Hero',"There's a keyhole. So somebody has to have the key."],['Sable',"Hey, I saw a town in the distance earlier. It was way out in the desert, south-east of the castle."],['Sable',"We should go there and ask around. If anybody knows about this place, it's the people who live near it."],['Dax',"A town! Towns have food."],['Hero',"Okay. Let's go find that key."]],
 lockedAgain:"It's locked. The keyhole is as big as your thumb.",
 unlock:[['Dax',"It worked! Nobody touch anything. Okay, I touched something."],['Sable',"The stairs go down so far. And that light at the bottom, that's the crystal."],['Hero',"Then we're almost there."]],
 deep:"Stairs, going down and down into blue light. The air hums.",forks:"A giant stone fork with a crystal between its arms. It looks just like the one in the fountain at home.",shards:"The crystals have grown right through the wall. They're warm.",
 sunny1:[['Dax',"Oh wow, a town! In the middle of all this sand."],['Sable',"And they have a pool. I like them already."]],sunny2:[['Sable',"This is it. This is the town I saw."],['Dax',"It smells like bread. I love it here."],['Hero',"Let's ask around. Somebody has to know about that key."]],
 pool:"Clear, cold water, coming up out of the ground in the middle of a desert.",breads:"Flat bread, still warm. There's a sign that says to leave the money in the bowl.",
 pit0:"A deep hole in the sand. Something is moving at the bottom. You decide not to go closer.",pit3:"The pit is quiet now. The sand is slowly filling it up.",
 pit:[['Dax',"This has to be the nest. There are claw marks everywhere."],['Sable',"And a tail. A really, really big tail. It's coming up!"],['Hero',"We only need the stinger!"]],
 stinger:[['',"You got the stinger of the giant scorpion."],['Dax',"It's still dripping. Why is it still dripping?"],['Sable',"Don't touch the pointy end."],['Hero',"Let's bring it to Sarro."]],
 oldHouse:"The oldest house in town. The plaster is falling off, the windows are boarded up, and two beams are holding up the wall. There's a light on inside.",
 keyWall:"A key as long as your arm, hanging on the wall. There's a little crown on it, just like the one on the door.",keyGone:"Two empty pegs. The cloth is less faded where the key used to be.",herbs:"Bunches of dried herbs. One of them smells like cough medicine.",hearth:"The fire is almost out, but the kettle is still hot.",
 lodge:{tea:[['','Mint tea, still warm. Somebody was just here.']],palm:[['','A small palm in a big pot. It looks happy.']],down:[['Nila',"Oh no, look at you! Get your friend into a bed, right now."]],woke:[['Nila',"Good morning! Everybody up and in one piece. That's how I like it."]]},
 sun:{
  Gatekeeper:{now:[['Gatekeeper',"Welcome to Sunwell! Watch your feet out there. The sand bites."],['Gatekeeper',"I mean the scorpions. And the cobras. And the worms. Mostly the worms."]],
   ask:[['Gatekeeper',"A key to a door in the mountain? Ask Sarro, our elder. It's the old house behind the pool, the one that's falling apart."]],hunt:[['Gatekeeper',"You need the stinger of a giant scorpion? And you're going out there on purpose?"]],key:[['Gatekeeper',"You came back! I owe the shopkeeper ten gold."]]},
  Shopkeeper:{now:[['Shopkeeper',"Come, come, out of the sun! I have everything you need, and some things you don't."],['Shopkeeper',"Armor, gloves, and one light scroll. Just the one! Ghosts can't stand it."]],
   ask:[['Shopkeeper',"A big old key? I'd have sold it already! But our elder never throws anything away. Look for the oldest house in town. It leans."]],hunt:[['Shopkeeper',"Giant scorpions? Then you'll want Tonics. Lots of Tonics."]],key:[['Shopkeeper',"You beat that scorpion! For you, the same price as yesterday."]]},
  Nila:{now:[['Nila',"Welcome to the Second Kettle! My sister runs the first one, up in Fernwick."],['Nila',"You look like you walked across the whole desert. Do you want a bed?",[
      ["Yes, please.",'rest'],
      ["Your sister is the innkeeper?",[['Nila',"She got the forest and the quiet. I got the sun and the scorpions. I still think I won."]]],
      ["Not right now.",[['Nila',"The beds aren't going anywhere. I checked, they're very heavy."]]]],"Do you want a bed?"]]},
  Tamo:{now:[['Tamo',"Want to know something? Snakes hate the cold. Ice makes them all slow. I know everything about snakes."]],
   ask:[['Tamo',"There's a really big key in the creepy old house, where the elder lives! I wasn't allowed to touch it. I touched it anyway."]],hunt:[['Tamo',"The biggest scorpion lives in the pit, east of town! It hates ice. And don't stand behind it. Or in front of it!"]],key:[['Tamo',"You fought the giant scorpion?! How many legs did it have? Did you count them?"]]},
  Kesi:{now:[['Kesi',"The well never runs dry. My grandmother said the crystals in the mountain keep it full."]],
   ask:[['Kesi',"The door under the mountain? Our elder tells stories about it. Go to the old house across the pool, the one with the cracks in the walls."]],hunt:[['Kesi',"A stinger? That must be for the medicine. Please be careful out there."]],key:[['Kesi',"So the stories were true. Will you tell me what's down there?"]]},
  Brisa:{now:[['Brisa',"Three travelers at once! That's more than we had all year."]],
   ask:[['Brisa',"An old key? If it's old, the elder has it. Look for the house with boards on the windows. Yes, somebody really lives there."]],hunt:[['Brisa',"There's a nest in the big pit, east of town. We don't go there. We really, really don't go there."]],key:[['Brisa',"You're all covered in sand. And something sticky. I'm not going to ask."]]},
  Sarro:{now:[['Sarro',"Come in, come in. Don't mind the wall. It's been falling down since I was a child."]],
   ask:[['Hero',"Are you the elder? We're looking for a key. It opens a big door under the mountain."],['Sarro',"The door with the crown. My family has kept that key for two hundred years. It's right there on the wall."],['Dax',"That was easy! Can we have it?"],['Sarro',"No."],['Sarro',"But my knees are terrible, and the only medicine that helps is made from the stinger of a giant scorpion. Bring me one, and the key is yours."],['Sable',"You want us to fight a giant scorpion for your knees?"],['Sarro',"They're very bad knees. Try the pit, east of town. The big one lives there."]],
   hunt:[['Sarro',"The stinger of a giant scorpion. The little ones only itch. Try the pit, east of town."]],
   give:[['Hero',"We got your stinger."],['Sarro',"Oh, that's a beauty. My knees feel better already."],['Sarro',"A deal is a deal. Take the key. And whatever is behind that door, be careful with it."]],
   key:[['Sarro',"I can feel it working. Or maybe that's the tea. Go on, go open your door."]]}},
 gotkey:[['',"You got the old key."],['Dax',"So does the stinger go on the knees, or in the tea?"],['Sable',"Don't ask."],['Hero',"Back to the mountain. Let's open that door."]],
 dry:['Sable',"I would use magic but I'm out of mana right now. Maybe we should run?"],dryBoss:['Sable',"I would use magic but I'm out of mana right now."],
 slow:['Sable',"You walk really slowly. Did you know that? I've been standing here long enough to count the pebbles."],
 lead:[['Sable',"This way. It's a bit of a climb."],['Sable',"You ask a lot of questions with your face, you know that?"],['Sable',"Almost there. Watch the ice."]],
 top:[['Sable',"Here. Do you feel that? It isn't just the crystal that's ringing."],['Hero',"It's coming from under the ground."],['Sable',"Yeah. Now you see why I needed somebody with a sword."]],
 // asking the way. Everybody in the village can answer, and everybody thinks the second question is a bit odd
 ask:{
  'Fruit seller':{more:"Anything else?",inn:"The inn? Big pink place with the red roof. South side, just past the bell tower. You can't miss it.",home:["Your house?","Is this a joke? It's the little one with the blue roof. South-west corner. You've lived there your whole life."]},
  'Old Brannoch':{more:"Something on your mind?",inn:"The Copper Kettle? South from here, then left. If you smell cider, you're close.",home:["Your own house?","Well, now. And they say I'm the one losing my marbles. Blue roof, blue door, south-west corner. Your mother will be in the kitchen."]},
  Miller:{more:"Do you need something else?",inn:"It's on the lower lane, on the east side. Look for the sign with the bed on it.",home:["Where's your... are you feeling okay?","It's at the other end of the lane. Blue roof. Maybe lie down for a bit when you get there."]},
  Pip:{more:"What?",inn:"The inn's the big one! With the red roof! I'm not allowed in the alley behind it.",home:["You don't know where YOU live?","It's the blue one! By the windmill! Are you sure you beat the wolves?"]},
  Smith:{more:"Need anything else?",inn:"Right down there, behind my shop. The alley runs between us and them.",home:["Your house. The one you live in.","Did that wolf hit you on the head? Down the hill, to the left. Blue roof."]},
  Innkeeper:{more:"Anything else, dear?",inn:"You're standing in it, dear.",home:["Oh, honey.","Out the door, turn left, and go all the way down the lane. It's got a blue roof. Do you want me to walk you?"]},
  Peddler:{more:"Something else?",inn:"I'm not from here, and even I know this is the inn.",home:["You're asking me?","I sell umbrellas. But a lady down the lane, in the blue house, told me her son fights wolves. I'd try that one."]},
  Lina:{more:"What do you need?",inn:"The big one with the red roof, on the south lane. My laundry's right behind it.",home:["Your house? As in, yours?","Blue roof, at the west end of the lane. Are you okay?"]},
  Tess:{more:"Hm?",inn:"South lane, east side. It's got a sign with a bed on it.",home:["Wow. And I thought I was a daydreamer.","It's the blue one, near the windmill."]},
  Marta:{more:"Can I help you with something?",inn:"Just south of the plaza, past the tower. Red roof.",home:["Did you hit your head up there?","South lane, all the way to the left. Blue roof. Go lie down."]},
  Rusk:{more:"What else?",inn:"The inn? I could find that with my eyes closed. Red roof, south lane.",home:["Ha! Good one.","Oh, you're serious. Blue roof, south-west. Your mom's always waving from the window."]},
  Joren:{more:"Something else?",inn:"By the bell tower. You know, the one where it's always ten.",home:["You've lost your house?","How do you lose a house? It's the blue one, at the end of the south lane."]},
  Ansel:{more:"Yes?",inn:"Follow the smell of cider, south of the tower.",home:["Ah. It happens to me all the time.","Blue roof, west end of the lane. It hasn't moved."]},
  Bo:{more:"What?",inn:"It's the big one! I looked for Pip in there already.",home:["That's a weird question.","It's the blue one! I looked for Pip in there, too."]},
  Dax:{more:"What's up?",inn:"The big one with the red roof, across the plaza. Are you really going to meet that creepy robe person?",home:["Your house?","Dude. I was knocking on it this morning. Blue roof, south-west corner. Did you hit your head?"]}},
 unarmed:[['Hero',"I left my sword on the wall at home. I am not punching a wolf."]],
 cold:[['Hero',"It's freezing up there. I should go get my coat first."]],
 folk:{
  Innkeeper:{now:[['Innkeeper',"Welcome to the Copper Kettle! Come in, come in, shut the door."],['Innkeeper',"What can I do for you?",[
      ["I'd like a room.",'rest'],
      ["Is it always this quiet?",[['Innkeeper',"It's the wolves, dear. Nobody's come up the road in three weeks."],['Innkeeper',"I've cleaned every room twice. I've started naming the chairs."]]],
      ["Heard anything about the wolves?",[['Innkeeper',"The cart driver was in here last night, white as a sheet. He said they go quiet right before they jump."],['Innkeeper',"So if one stops growling, that's when you worry."]]],
      ["Just looking around.",[['Innkeeper',"Take your time. Say hi to the chairs."]]]],"Anything else, dear?"]],
   done:[['Innkeeper',"There you are! I've got two guests booked for tomorrow. Two! I'm going to run out of chairs."],['Innkeeper',"Whatever you need, it's on the house.",[
      ["I could use some rest.",'rest'],
      ["Which chair is your favorite?",[['Innkeeper',"Gerald. The one by the window. Don't tell the others."]]],
      ["I'm good, thanks.",[['Innkeeper',"Then sit down and warm up at least. You've earned it."]]]],"Anything else?"]]},
  'Peddler':{now:[['Peddler',"Don't mind me. I'm just stuck here until the road's open."],['Peddler',"You're not going up there, are you?",[
      ["Yeah, we are.",[['Hero',"Yeah. Today, actually."],['Peddler',"Huh. Then here's some free advice. Drink your Tonic before you need it, not after."]]],
      ["What are you selling?",[['Hero',"What do you sell?"],['Peddler',"Umbrellas. In a town where it never rains. It's been a rough year."]]]]]],
   done:[['Peddler',"I heard the road's clear. That was you?"],['Peddler',"Well, I owe you one. You want an umbrella?",[
      ["Sure?",[['Hero',"Um. Sure?"],['Peddler',"Great. I'll bring you one next time I'm in town."]]],
      ["I'm okay.",[['Hero',"I'm okay. Thanks, though."],['Peddler',"Yeah. That's what everyone says."]]]]]]},
  'Fruit seller':{now:[['Fruit seller',"Apples! Fresh apples! Okay, they were fresh on Tuesday."],['Fruit seller',"Want one?",[
      ["Are they any good?",[['Hero',"Are they any good?"],['Fruit seller',"They're apples. They're fine."],['Fruit seller',"The good stuff was on that cart. There were peaches on it. Peaches!"]]],
      ["No, thanks.",[['Hero',"I'm good, thanks."],['Fruit seller',"Yeah. I wouldn't either."]]]]]],
   done:[['Fruit seller',"Hey, wolf guy! The peaches are coming on Friday, and the first one's yours."]]},
  'Old Brannoch':{now:[['Old Brannoch',"Shh. Listen."],['Hero',"I don't hear anything."],['Old Brannoch',"Exactly. That fork used to ring every single evening. You could set your supper by it.",[
      ["Why did it stop?",[['Hero',"So why did it stop?"],['Old Brannoch',"There's a shrine at the top of the mountain, with a crystal just like that one. When one sings, the other sings back."],['Old Brannoch',"And it went quiet the same night the wolves came. You do the math."]]],
      ["Maybe it's just broken.",[['Hero',"Maybe it's just old."],['Old Brannoch',"I'm old. That thing is ancient. There's a difference."]]]]]],
   now2:[['Old Brannoch',"Still quiet. I'll wait. I've got nowhere to be."]],
   done:[['Old Brannoch',"There she goes. Hear that? That's supper."]]},
  Smith:{now:[['Smith',"Hey, watch the sparks! Oh, it's you. Where's your sword?"],['Hero',"At home."],['Smith',"At home. I spent four months on that thing, and it's at home."],['Smith',"Come on, take a look. Maybe you'll like one of these better."]],
   geared:[['Smith',"There she is! Best thing I ever made. Are you oiling it?",[
      ["Every week.",[['Hero',"Every week."],['Smith',"Good lad."]]],
      ["You're supposed to oil it?",[['Hero',"Wait. You're supposed to oil it?"],['Smith',"I'm going to pretend I didn't hear that."]]]]],
    ['Smith',"Listen. When you swing, don't rush it. Wait for the ring to close, and then hit. You swing early, you hit air."]],
   again:[['Smith',"Back again? Let's see what we can do."]]},
  Miller:{now:[['Miller',"Oh, hi. You haven't seen any flour, have you?",[
      ["Did you lose some?",[['Hero',"Did you lose some?"],['Miller',"About four hundred pounds of it. It was on the cart."]]],
      ["We'll get the road open.",[['Hero',"Dax and I are going to get the road open again."],['Miller',"You are? Oh, thank goodness. Please be careful. And if you see my flour, bring it back!"]]]]]],
   now2:[['Miller',"No cart, no flour. No flour, no bread. No bread, and everybody gets really mean."]],
   done:[['Miller',"The carts are running again! I'm going to bake you the biggest loaf you've ever seen."]]},
  Lina:{now:[['Lina',"Hi! Sorry, I can't stop, I've got laundry on the line behind the inn."],['Lina',"If a wolf eats my good sheets, I'm going to be so mad."]],done:[['Lina',"Is it true? They're really gone? I can hang my laundry wherever I want?"]]},
  Tess:{now:[['Tess',"Do you ever just stand by the fountain and think?",[
      ["All the time.",[['Hero',"All the time."],['Tess',"Right? It's the best spot in town."]]],
      ["What about?",[['Hero',"What do you think about?"],['Tess',"Lunch, mostly."]]]]]],done:[['Tess',"The fork's ringing! It's so much harder to think now. I love it."]]},
  Marta:{now:[['Marta',"My brother drives the supply cart. He won't come out from under his bed."],['Marta',"I told him wolves can't open doors. He said, that one could."]],done:[['Marta',"My brother came out from under the bed! Thank you. Really."]]},
  Rusk:{now:[['Rusk',"I'd go up there with you, but, you know. My knee."],['Hero',"What's wrong with your knee?"],['Rusk',"It's scared of wolves."]],done:[['Rusk',"I would've helped! My knee's feeling a lot better now, actually."]]},
  Joren:{now:[['Joren',"You didn't hear it from me, but the clock on that tower has been broken for eleven years."],['Joren',"Everybody just pretends it's always ten."]],done:[['Joren',"Hey, nice work up there. Now, about that clock."]]},
  Ansel:{now:[['Ansel',"Walk with me. No? That's fine. I'm not going anywhere in particular."]],done:[['Ansel',"I heard that bell sound and I nearly danced. Nearly."]]},
  Bo:{now:[['Bo',"Have you seen Pip? We're playing hide and seek."],['Bo',"I've been looking since yesterday."]],done:[['Bo',"Pip says you let him hold the sword. That's not fair!"]]},
  Pip:{now:[['Pip',"Halt! Who goes there?",[
      ["It's just me, Pip.",[['Hero',"It's just me, Pip."],['Pip',"Oh. Hi! I'm guarding the bridge."]]],
      ["A wolf. Grr.",[['Hero',"I'm a wolf. Grr."],['Pip',"No you're not! Wolves don't have shoes."]]],
      ["Who wants to know?",[['Hero',"Who wants to know?"],['Pip',"Me! Pip! You know me!"]]]]],
     ['Pip',"If a real wolf comes, I've got a plan. I'm gonna run super fast."]],
   now2:[['Pip',"No wolves so far! I'm really good at this."]],
   done:[['Pip',"Can I hold the sword? Please? Just for one second?",[
      ["When you're older.",[['Hero',"When you're older."],['Pip',"I'm older now than when I asked!"]]],
      ["Ask your mom.",[['Hero',"What would your mom say?"],['Pip',"She'd say no. Can you not ask her?"]]]]]]}}};
export const voiceId=(who,s)=>{let h=2166136261;for(const c of who+'|'+s){h^=c.charCodeAt(0);h=Math.imul(h,16777619)>>>0}return h.toString(16).padStart(8,'0')};
for(const[n,q]of Object.entries(LINES.ask)){q.inn=[['Hero',"Hey, where's the inn?"],[n,q.inn]];q.home=[['Hero',"This is gonna sound weird, but where's my house?"],...q.home.map(x=>[n,x])];q.more=[[n,q.more]]}
// The player can rename three people. Text keeps the usual names in it: sub() swaps in the chosen ones, spoken() picks what the recording says.
// A line that says a name out loud has a second take without it, for everybody who picked their own ('' stays silent)
export const names={Hero:'Owen',Dax:'Max',Sable:'Zaria'},USUAL={...names},OLD={Hero:'Caldre',Dax:'Dax',Sable:'Sable'};   // the script below still calls them Dax and Sable
export const sub=s=>s.replace(/\{me\}/g,()=>names.Hero).replace(/\bDax\b/g,()=>names.Dax).replace(/\bSable\b/g,()=>names.Sable);
export const ALT={"Dax? Did you follow us?":"Wait, did you follow us?","It's {me}.":'',"{me}. Okay. I like it.":"Okay. I like it.",'Dax!':'','Sable.':'',
 "Take whatever you want from the cabinet. And bring Dax back in one piece.":"Take whatever you want from the cabinet. And bring your friend back in one piece.","Three jars. One for you, one for Dax, and one for when you get lost.":"Three jars. One for you, one for your friend, and one for when you get lost.",
 "What do you want, Dax?":"What do you want, man?","It's over, Dax. We did it.":"It's over, man. We did it.","Dax cried.":"He cried.","You were great up there, Dax. I mean it.":"You were great up there, man. I mean it.",
 "Dax and I are going to get the road open again.":"The two of us are going to get the road open again."};
const usual=s=>s.replace(/\{me\}/g,USUAL.Hero).replace(/\bDax\b/g,USUAL.Dax).replace(/\bSable\b/g,USUAL.Sable);
// who has no speaker is read by the narrator, if there is a recording of exactly that line
const NARR=new Set(NARRATION);export const narrated=s=>[s,s.replace(/ \([^()]*\)$/,'')].find(x=>NARR.has(x))??'';
export const spoken=s=>s.includes('{me}')&&names.Hero!==USUAL.Hero||/\bDax\b/.test(s)&&names.Dax!==USUAL.Dax||/\bSable\b/.test(s)&&names.Sable!==USUAL.Sable?ALT[s]??usual(s):usual(s);
// every voiced [who, text], replies and follow-ups included
export const all=(o=LINES)=>{const out=o===LINES?[...NARRATION.map(s=>['Narrator',s]),...SCREAM,...SCREAM2,...Object.entries(BARK).flatMap(([k,b])=>Object.values(b).flat().map(s=>[{hero:'Hero',dax:'Dax',sable:'Sable'}[k],s]))]:[],seen=new Set(),add=(w,s)=>{for(const v of[usual(s),ALT[s]]){const k=w+'|'+v;if(w&&v&&!seen.has(k)){seen.add(k);out.push([w,v])}}},conv=c=>{for(const[w,s,p,again]of c){add(w,s);if(again)add(w,again);for(const[,b]of p??[])if(Array.isArray(b))conv(b)}},go=x=>{if(Array.isArray(x)&&typeof x[0]==='string')add(x[0],x[2]??x[1]);else if(Array.isArray(x)&&Array.isArray(x[0])&&typeof x[0][0]==='string')conv(x);else if(x&&typeof x==='object')Object.values(x).forEach(go)};go(o);return out};
