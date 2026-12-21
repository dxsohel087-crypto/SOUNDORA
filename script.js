const $=s=>document.querySelector(s);const $$=s=>[...document.querySelectorAll(s)];
const pages={home:$('#homePage'),store:$('#storePage'),settings:$('#settingsPage')};
function showPage(name){Object.entries(pages).forEach(([key,node])=>node.classList.toggle('active',key===name));$$('.nav-btn').forEach(b=>{const active=b.dataset.page===name;b.classList.toggle('active',active);if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});closeMenu();window.scrollTo({top:0,behavior:'smooth'});}
function openMenu(){$('#drawer').classList.add('open');$('#scrim').classList.add('show');$('#drawer').setAttribute('aria-hidden','false');$('#menuButton').setAttribute('aria-expanded','true')}
function closeMenu(){$('#drawer').classList.remove('open');$('#scrim').classList.remove('show');$('#drawer').setAttribute('aria-hidden','true');$('#menuButton').setAttribute('aria-expanded','false')}
$('#menuButton').addEventListener('click',openMenu);$('#closeDrawer').addEventListener('click',closeMenu);$('#scrim').addEventListener('click',closeMenu);$('#brandHome').addEventListener('click',e=>{e.preventDefault();showPage('home')});
$$('.nav-btn').forEach(b=>b.addEventListener('click',()=>showPage(b.dataset.page)));
$$('.drawer-link').forEach(b=>b.addEventListener('click',()=>{showPage(b.dataset.page);}));
const promptInput=$('#promptInput');promptInput.addEventListener('input',()=>$('#charCount').textContent=promptInput.value.length+' / 2000');
function readHistory(){try{return JSON.parse(localStorage.getItem('soundoraHistory')||'[]')}catch(e){return []}}
function saveHistory(items){try{localStorage.setItem('soundoraHistory',JSON.stringify(items.slice(0,100)))}catch(e){toast('এই ডিভাইসে ইতিহাস সংরক্ষণ করা যায়নি।')}}
function toast(message){const old=$('.toast');if(old)old.remove();const el=document.createElement('div');el.className='toast';el.textContent=message;document.body.appendChild(el);setTimeout(()=>el.remove(),3200)}
$('#generateButton').addEventListener('click',()=>{const prompt=promptInput.value.trim();if(!prompt){$('#generateNotice').textContent='প্রথমে আপনার ছবির বর্ণনা লিখুন।';promptInput.focus();return}const items=readHistory();items.unshift({prompt,createdAt:new Date().toISOString()});saveHistory(items);renderHistory();$('#generateNotice').textContent='আপনার Prompt Store-এর History-তে সংরক্ষণ করা হয়েছে। SOUNDORA-এর নিজস্ব AI মডেল তৈরি ও যুক্ত হলে এখান থেকেই ছবি তৈরি হবে।';toast('Prompt History-তে সংরক্ষণ হয়েছে।')});
function renderHistory(){const items=readHistory();const list=$('#historyList');if(!items.length){list.innerHTML='<div class="empty-state"><div class="empty-icon">◷</div><strong>No history yet</strong><p>Your prompts will appear here after you use Generate.</p></div>';return}list.innerHTML='';items.forEach(item=>{const card=document.createElement('article');card.className='history-item';const p=document.createElement('p');p.textContent=item.prompt;const small=document.createElement('small');small.textContent=new Date(item.createdAt).toLocaleString();card.append(p,small);list.appendChild(card)})}
$$('.store-tab').forEach(btn=>btn.addEventListener('click',()=>{$$('.store-tab').forEach(x=>x.classList.toggle('active',x===btn));$('#galleryList').classList.toggle('hidden',btn.dataset.storetab!=='images');$('#historyList').classList.toggle('hidden',btn.dataset.storetab!=='history')}));
renderHistory();

// Download is shown only when a real generated image is present in Preview.
const downloadButton = $('#downloadButton');
downloadButton.addEventListener('click',()=>{
  const image = $('#previewCanvas img');
  if(!image || !image.src){
    toast('ডাউনলোড করার মতো কোনো ছবি এখনো নেই।');
    return;
  }
  const link = document.createElement('a');
  link.href = image.src;
  link.download = 'SOUNDORA-image.png';
  document.body.appendChild(link);
  link.click();
  link.remove();
});
const previewObserver = new MutationObserver(()=>{
  const image = $('#previewCanvas img');
  downloadButton.hidden = !(image && image.src);
});
previewObserver.observe($('#previewCanvas'),{childList:true,subtree:true,attributes:true,attributeFilter:['src']});
