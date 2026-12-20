const voiceSets = {
 human: [
  {id:"male",name:"Male Voice",bn:"পুরুষ কণ্ঠ",emoji:"👨",gender:"male",pitch:0.88},
  {id:"female",name:"Female Voice",bn:"নারী কণ্ঠ",emoji:"👩",gender:"female",pitch:1.12},
  {id:"funny",name:"Funny Voice",bn:"মজার কণ্ঠ",emoji:"😄",gender:"any",pitch:1.35},
  {id:"villain",name:"Villain Voice",bn:"ভিলেন কণ্ঠ",emoji:"😈",gender:"male",pitch:0.72},
  {id:"sad",name:"Sad Voice",bn:"আবেগী কণ্ঠ",emoji:"🥺",gender:"any",pitch:0.9},
  {id:"angry",name:"Angry Voice",bn:"রাগী কণ্ঠ",emoji:"😠",gender:"any",pitch:1.05},
  {id:"romantic",name:"Romantic Voice",bn:"রোমান্টিক কণ্ঠ",emoji:"💜",gender:"female",pitch:1.08},
  {id:"story",name:"Story Voice",bn:"গল্পের কণ্ঠ",emoji:"📖",gender:"any",pitch:1}
 ],
 cartoon: [
  {id:"cboy",name:"Cartoon Boy",bn:"কার্টুন ছেলে",emoji:"🧒",gender:"male",pitch:1.35},
  {id:"cgirl",name:"Cartoon Girl",bn:"কার্টুন মেয়ে",emoji:"👧",gender:"female",pitch:1.4},
  {id:"cfunny",name:"Funny Cartoon",bn:"মজার কার্টুন",emoji:"🤪",gender:"any",pitch:1.5},
  {id:"cvillain",name:"Villain Cartoon",bn:"কার্টুন ভিলেন",emoji:"👹",gender:"male",pitch:0.68},
  {id:"baby",name:"Baby Voice",bn:"শিশুর কণ্ঠ",emoji:"🍼",gender:"any",pitch:1.5},
  {id:"robot",name:"Robot Voice",bn:"রোবট কণ্ঠ",emoji:"🤖",gender:"any",pitch:0.82}
 ]
};
let category="human", selected=voiceSets.human[0], availableVoices=[];
const grid=document.getElementById("voiceGrid"), script=document.getElementById("scriptText"), msg=document.getElementById("message");
function renderVoices(){grid.innerHTML="";voiceSets[category].forEach(v=>{const b=document.createElement("button");b.className="voice-option"+(selected.id===v.id?" selected":"");b.type="button";b.innerHTML='<span class="voice-emoji">'+v.emoji+'</span><b>'+v.name+'</b>';b.title=v.bn;b.setAttribute("aria-pressed",selected.id===v.id?"true":"false");b.addEventListener("click",()=>{selected=v;renderVoices();document.getElementById("pitch").value=v.pitch;updateValues();msg.textContent=v.bn+" নির্বাচন করা হয়েছে।"});grid.appendChild(b)});document.getElementById("voiceCount").textContent=voiceSets[category].length+"টি স্টাইল"}
document.querySelectorAll(".category-tab").forEach(btn=>btn.addEventListener("click",()=>{category=btn.dataset.category;selected=voiceSets[category][0];document.querySelectorAll(".category-tab").forEach(x=>{const active=x===btn;x.classList.toggle("active",active);x.setAttribute("aria-selected",String(active))});document.getElementById("pitch").value=selected.pitch;updateValues();renderVoices();msg.textContent=category==="human"?"Human Voice বেছে নেওয়া হয়েছে।":"Cartoon Voice বেছে নেওয়া হয়েছে।"}));
function updateValues(){document.getElementById("rateValue").textContent=Number(document.getElementById("rate").value).toFixed(1)+"x";document.getElementById("pitchValue").textContent=Number(document.getElementById("pitch").value).toFixed(1)}
document.getElementById("rate").addEventListener("input",updateValues);document.getElementById("pitch").addEventListener("input",updateValues);
script.addEventListener("input",()=>{document.getElementById("charCount").textContent=script.value.length.toLocaleString("bn-BD")+" / ১,০০০"});
document.getElementById("clearText").addEventListener("click",()=>{script.value="";document.getElementById("charCount").textContent="০ / ১,০০০";msg.textContent="লেখা মুছে ফেলা হয়েছে।";script.focus()});
function loadVoices(){if("speechSynthesis"in window)availableVoices=window.speechSynthesis.getVoices()}
if("speechSynthesis"in window){loadVoices();window.speechSynthesis.onvoiceschanged=loadVoices}
const speakButton=document.getElementById("speakButton"),stopButton=document.getElementById("stopButton");
speakButton.addEventListener("click",()=>{const text=script.value.trim();if(!text){msg.textContent="প্রথমে কিছু লিখুন, তারপর শুনুন।";script.focus();return}if(!("speechSynthesis"in window)){msg.textContent="দুঃখিত, এই ব্রাউজারে Text-to-Speech সাপোর্ট নেই।";return}window.speechSynthesis.cancel();const utterance=new SpeechSynthesisUtterance(text);utterance.lang=/[\u0980-\u09FF]/.test(text)?"bn-BD":"en-US";utterance.rate=Number(document.getElementById("rate").value);utterance.pitch=Number(document.getElementById("pitch").value);const matching=availableVoices.filter(v=>selected.gender==="any"||v.name.toLowerCase().includes(selected.gender));const langMatch=matching.find(v=>v.lang.toLowerCase().startsWith("bn"))||matching.find(v=>v.lang.toLowerCase().startsWith("en"));if(langMatch)utterance.voice=langMatch;utterance.onstart=()=>{msg.textContent="আপনার লেখা শোনানো হচ্ছে…";speakButton.disabled=true;stopButton.disabled=false};utterance.onend=()=>{msg.textContent="শোনা শেষ হয়েছে।";speakButton.disabled=false;stopButton.disabled=true};utterance.onerror=()=>{msg.textContent="ভয়েস চালাতে সমস্যা হয়েছে। অন্য একটি ভয়েস চেষ্টা করুন।";speakButton.disabled=false;stopButton.disabled=true};window.speechSynthesis.speak(utterance)});
stopButton.addEventListener("click",()=>{window.speechSynthesis.cancel();speakButton.disabled=false;stopButton.disabled=true;msg.textContent="ভয়েস থামানো হয়েছে।"});
document.getElementById("themeHint").addEventListener("click",()=>{msg.textContent="SOUNDORA Voice Studio — প্রথম সংস্করণ। আপনার ডিভাইসের ব্রাউজার ভয়েস ব্যবহার করা হচ্ছে।"});
renderVoices();updateValues();