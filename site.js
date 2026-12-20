  (function(){
    var m=document.getElementById('tmodal'),art=document.getElementById('heroart');
    var TIMES=[[1.25,4.4],[14.58,17.3],[17.97,19.55]];
    var SUBS={
      'en':['English','We were sent here on a lie.','We shouldn’t be messing with this.','We’re going to get everybody out.'],
      'ja':['日本語','任務は嘘だったんだ。','これ以上関わるべきじゃない。','全員をここから連れ出す。'],
      'zh-Hant':['繁體中文','我們是被謊言騙到這裡來的。','我們不該招惹這個東西。','我們會把所有人都帶出去。'],
      'zh-Hans':['简体中文','我们是被谎言骗到这里来的。','我们不该招惹这个东西。','我们会把所有人都带出去。'],
      'ko':['한국어','우린 거짓말에 속아서 여기까지 온 거야.','우린 이걸 건드려선 안 됐어.','다 같이 여기서 빠져나간다.'],
      'es':['Español','Nos mandaron aquí con una mentira.','No deberíamos meternos con esto.','Vamos a sacar a todos de aquí.'],
      'pt':['Português','Mandaram a gente até aqui com mentiras.','A gente não devia estar mexendo com isso.','Vamos tirar todo mundo daqui.'],
      'fr':['Français','On nous a envoyés ici avec un mensonge.','On ne devrait pas toucher à ça.','On va sortir tout le monde d’ici.'],
      'de':['Deutsch','Man hat uns mit einer Lüge hierhergeschickt.','Wir sollten die Finger davon lassen.','Wir holen alle hier raus.'],
      'it':['Italiano','Ci hanno mandati qui con una bugia.','Non dovremmo immischiarci in questa storia.','Porteremo tutti fuori di qui.'],
      'id':['Bahasa Indonesia','Kita dikirim ke sini dengan kebohongan.','Seharusnya kita tidak mengusik ini.','Kita akan membawa semuanya keluar dari sini.'],
      'fil':['Filipino','Nilinlang tayo para dalhin dito.','Hindi tayo dapat nakikialam dito.','Ilalabas natin ang lahat dito.'],
      'th':['ไทย','เราถูกหลอกให้มาที่นี่','เราไม่ควรยุ่งกับเรื่องนี้','เราจะพาทุกคนออกไปจากที่นี่'],
      'vi':['Tiếng Việt','Họ đã lừa chúng ta đến đây.','Lẽ ra chúng ta không nên dây vào chuyện này.','Chúng ta sẽ đưa tất cả mọi người ra khỏi đây.'],
      'ru':['Русский','Нас отправили сюда обманом.','Не надо нам в это лезть.','Мы всех отсюда вытащим.'],
      'hi':['हिन्दी','हमें झूठ बोलकर यहाँ भेजा गया था।','हमें इससे छेड़छाड़ नहीं करनी चाहिए।','हम सबको यहाँ से निकालेंगे।'],
      'ar':['العربية','أُرسلنا إلى هنا بناءً على كذبة.','لا ينبغي أن نعبث بهذا.','سنُخرج الجميع من هنا.'],
      'tr':['Türkçe','Buraya yalan söylenerek gönderildik.','Buna bulaşmamalıyız.','Herkesi buradan çıkaracağız.'],
      'nl':['Nederlands','Ze hebben ons onder valse voorwendselen hierheen gestuurd.','We moeten hier niet mee rommelen.','We krijgen iedereen hier weg.'],
      'pl':['Polski','Wysłano nas tu pod fałszywym pretekstem.','Nie powinniśmy się w to mieszać.','Wyciągniemy stąd wszystkich.']
    };
    var state=-1,hideT=0,big=false,lang='en',on=true,cur=0,player=null,v=document.getElementById('tvid'),subs=document.getElementById('tsubs'),btn=document.getElementById('tsubon'),sel=document.getElementById('tsublang'),full=document.getElementById('tfull'),zoom=document.getElementById('tzoom');
    Object.keys(SUBS).forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=SUBS[k][0];sel.appendChild(o);});
    function paint(){var text='';if(on)TIMES.forEach(function(q,i){if(cur>=q[0]&&cur<q[1])text=SUBS[lang][i+1];});if(subs.textContent!==text)subs.textContent=text;}
    function labels(){var ja=document.documentElement.lang==='ja';btn.textContent=(ja?'字幕：':'Subtitles: ')+(on?(ja?'オン':'On'):(ja?'オフ':'Off'));btn.setAttribute('aria-pressed',on);sel.setAttribute('aria-label',ja?'字幕の言語':'Subtitle language');sel.value=lang;subs.lang=lang;subs.dir=lang==='ar'?'rtl':'ltr';full.textContent=document.fullscreenElement?(ja?'全画面を終了':'Exit full screen'):(ja?'全画面':'Full screen');full.hidden=!m.requestFullscreen;zoom.textContent=m.classList.contains('zoom')?(ja?'ワイド表示':'Widescreen'):(ja?'拡大':'Enlarge');}
    function store(k,x){try{localStorage.setItem(k,x);}catch(e){}}
    btn.addEventListener('click',function(){on=!on;store('nsp-sub-on',on?'1':'0');labels();paint();});
    sel.addEventListener('change',function(){lang=sel.value;on=true;store('nsp-sub-lang',lang);store('nsp-sub-on','1');labels();paint();});
    // R2 delivers the approved teaser only via the North Star Pictures origin.
    var nativeVideo=document.createElement('video');
    nativeVideo.id=v.id; nativeVideo.style.cssText=v.style.cssText+';object-fit:contain';
    nativeVideo.controls=true; nativeVideo.playsInline=true; nativeVideo.preload='none';
    nativeVideo.crossOrigin='anonymous';
    nativeVideo.setAttribute('controlsList','nodownload noremoteplayback nofullscreen');
    nativeVideo.disablePictureInPicture=true; nativeVideo.disableRemotePlayback=true;
    nativeVideo.setAttribute('aria-label',document.documentElement.lang==='ja'?'KAIJU 特報':'KAIJU teaser');
    nativeVideo.addEventListener('contextmenu',function(e){e.preventDefault();});
    v.replaceWith(nativeVideo);v=nativeVideo;
    function setState(value){state=value;clearTimeout(hideT);if(big&&value===1)hideSoon(2500);else m.classList.remove('playing');}
    v.addEventListener('play',function(){if(m.classList.contains('open'))setState(1);});
    v.addEventListener('pause',function(){if(m.classList.contains('open'))setState(2);});
    v.addEventListener('ended',function(){if(m.classList.contains('open'))setState(0);});
    v.addEventListener('loadedmetadata',function(){paint();});
    v.addEventListener('timeupdate',function(){cur=v.currentTime;paint();});
    var mediaRoot='https://northstar-trailer.james-christy.workers.dev';
    var source='', hls=null, library=null, libraryTag=null, generation=0, wanted=false;
    var prewarming=false, warmAttempted=false, mediaAttached=false, suspended=false;
    var manifest=mediaRoot+'/hls/master.m3u8';
    function playVideo(){if(document.hidden)return;var p=v.play();if(p&&p.catch)p.catch(function(){});}
    function destroyHls(){if(hls){var old=hls;hls=null;old.destroy();}}
    function current(id){return id===generation&&m.classList.contains('open');}
    function mp4(position,playing,id){
      if(!current(id)||source==='mp4')return;
      source='mp4';
      destroyHls();
      v.src=mediaRoot+'/kaiju-teaser.mp4';
      if(position>0){
        v.addEventListener('loadedmetadata',function(){
          if(!current(id)||source!=='mp4')return;
          if(Number.isFinite(v.duration))v.currentTime=Math.min(position,v.duration);
        },{once:true});
      }
      if(playing)playVideo();
    }
    function fallback(id){
      if(!current(id)||source==='mp4')return;
      mp4(v.currentTime||cur,wanted,id);
    }
    v.addEventListener('error',function(){
      if(!v.error)return;
      if(prewarming){cancelWarmup();return;}
      if(!m.classList.contains('open'))return;
      if(source==='native'||source==='hls'){fallback(generation);return;}
      if(source!=='mp4')return;
      resume=false;setState(2);
      subs.textContent=document.documentElement.lang==='ja'?'動画を読み込めませんでした。閉じてもう一度お試しください。':'Unable to load the teaser. Close and try again.';
    });
    function loadHls(priority){
      if(libraryTag&&priority==='high')libraryTag.fetchPriority='high';
      if(!library)library=new Promise(function(resolve,reject){
        var script=document.createElement('script');
        script.src='/vendor/hls.light-1.6.15.min.js';
        script.fetchPriority=priority;
        libraryTag=script;
        var deadline=setTimeout(fail,6000);
        function fail(){clearTimeout(deadline);script.remove();reject(new Error('HLS library unavailable'));}
        script.onload=function(){clearTimeout(deadline);if(window.Hls)resolve(window.Hls);else fail();};
        script.onerror=fail;
        document.head.appendChild(script);
      }).catch(function(e){library=null;libraryTag=null;throw e;});
      return library;
    }
    var warmedConnection=false;
    function nativeHls(){return !!v.canPlayType('application/vnd.apple.mpegurl');}
    function canWarmLibrary(){
      var n=navigator.connection;
      var androidMse=/\bAndroid\b/.test(navigator.userAgent)&&!!window.MediaSource;
      return (!nativeHls()||androidMse)&&(window.MediaSource||window.ManagedMediaSource)&&!(n&&(n.saveData||/2g/.test(n.effectiveType)));
    }
    function warmConnection(){
      if(warmedConnection||document.getElementById('teaser-media-preconnect'))return;
      warmedConnection=true;
      var link=document.createElement('link');
      link.rel='preconnect';link.href=mediaRoot;link.crossOrigin='anonymous';
      document.head.appendChild(link);
    }
    function warmLibrary(){if(canWarmLibrary())loadHls('low').catch(function(){});}
    if(document.querySelector('a[data-teaser]')){
      // Only the two homepages have the actual trailer link; warm one fragment after idle.
      function afterPaint(){
        if('requestIdleCallback' in window)window.requestIdleCallback(warmFirstFragment,{timeout:350});
        else setTimeout(warmFirstFragment,100);
      }
      // Let the homepage render before opportunistic buffering, without waiting
      // for unrelated images/fonts to finish loading.
      requestAnimationFrame(function(){requestAnimationFrame(afterPaint);});
      function trailerIntent(e){
        if(e.target.closest&&e.target.closest('a[data-teaser]')){warmConnection();warmLibrary();}
      }
      document.addEventListener('pointerover',trailerIntent,{passive:true});
      document.addEventListener('pointerdown',trailerIntent,{passive:true});
      document.addEventListener('focusin',trailerIntent);
    }
    function cancelWarmup(){
      if(!prewarming)return;
      prewarming=false;mediaAttached=false;generation++;source='';
      destroyHls();v.removeAttribute('src');v.load();
    }
    function startHls(Hls,id,warming){
      source='hls';mediaAttached=false;
      var instance=new Hls({capLevelToPlayerSize:true,enableWorker:false,startLevel:warming?0:-1});
      hls=instance;
      instance.on(Hls.Events.ERROR,function(_,data){
        if(!data.fatal||hls!==instance)return;
        if(prewarming)cancelWarmup();else fallback(id);
      });
      if(warming)instance.on(Hls.Events.FRAG_LOADING,function(_,data){
        // FRAG_LOADING fires after the request starts. Pause scheduling now, before
        // the built-in buffering callback can request the second numbered segment.
        if(prewarming&&data.frag.type==='main'&&Number.isFinite(data.frag.sn))instance.pauseBuffering();
      });
      instance.on(Hls.Events.MEDIA_ATTACHED,function(){
        if(hls!==instance)return;
        mediaAttached=true;
        if(current(id)&&wanted)playVideo();
      });
      instance.loadSource(manifest);
      instance.attachMedia(v);
    }
    function warmFirstFragment(){
      if(warmAttempted||document.hidden||source||m.classList.contains('open')||!canWarmLibrary())return;
      warmAttempted=true;
      var id=generation;
      loadHls('low').then(function(Hls){
        if(id!==generation||document.hidden||source||m.classList.contains('open')||!Hls.isSupported())return;
        prewarming=true;startHls(Hls,++generation,true);
      }).catch(function(){cancelWarmup();});
    }
    function connectPlayer(autoplay){
      wanted=autoplay!==false;suspended=false;
      player={pause:function(){v.pause();return Promise.resolve();},play:function(){return document.hidden?Promise.resolve():v.play();}};
      if(prewarming&&hls){
        prewarming=false;
        hls.resumeBuffering();
        if(mediaAttached&&wanted)playVideo();
        return;
      }
      var id=++generation;
      if(nativeHls()){
        source='native';v.src=manifest;if(wanted)playVideo();return;
      }
      if(!window.MediaSource&&!window.ManagedMediaSource){mp4(0,wanted,id);return;}
      loadHls('high').then(function(Hls){
        if(!current(id)||document.hidden)return;
        if(!Hls.isSupported()){fallback(id);return;}
        startHls(Hls,id,false);
      }).catch(function(){fallback(id);});
    }
    function hidePlayback(){
      if(prewarming){cancelWarmup();return;}
      if(!m.classList.contains('open'))return;
      wanted=false;v.pause();
      if(hls){suspended=true;hls.stopLoad();}
    }
    document.addEventListener('visibilitychange',function(){if(document.hidden)hidePlayback();else if(m.classList.contains('open')&&!source)connectPlayer(false);});
    window.addEventListener('pagehide',hidePlayback);
    v.addEventListener('play',function(){
      if(!m.classList.contains('open')){v.pause();return;}
      if(document.hidden){hidePlayback();return;}
      if(suspended&&hls){suspended=false;hls.startLoad(v.currentTime||-1,true);}
    });
    v.addEventListener('playing',function(){wanted=true;});
    v.addEventListener('pause',function(){if(source&&v.readyState>=2&&!v.error)wanted=false;});
    function hideSoon(ms){clearTimeout(hideT);hideT=setTimeout(function(){if(state!==1)return;if(document.activeElement===sel)hideSoon(ms);else m.classList.add('playing');},ms);}
    function reveal(){m.classList.remove('playing');hideSoon(4000);}
    document.getElementById('tshield').addEventListener('click',reveal);
    btn.addEventListener('click',reveal);
    sel.addEventListener('change',function(){sel.blur();reveal();});
    zoom.addEventListener('click',function(){m.classList.toggle('zoom');labels();});
    var resume=false;
    function holdVideo(){if(state===1&&!resume){resume=true;if(player)player.pause().catch(function(){});}}
    function resumeVideo(){if(resume){resume=false;if(player)player.play().catch(function(){});}}
    sel.addEventListener('pointerdown',holdVideo);sel.addEventListener('focus',holdVideo);
    sel.addEventListener('change',resumeVideo);sel.addEventListener('blur',resumeVideo);
    document.addEventListener('pointerdown',function(e){if(resume&&e.target!==sel){sel.blur();resumeVideo();}});
    var noticeT=0;
    function liftSubs(){if(!big||!document.fullscreenElement)return;clearTimeout(noticeT);m.classList.add('notice');noticeT=setTimeout(function(){m.classList.remove('notice');},8000);}
    document.addEventListener('fullscreenchange',liftSubs);
    function goFull(){if(!m.requestFullscreen)return;var p=m.requestFullscreen({navigationUI:'hide'});if(p&&p.catch)p.catch(function(){});}
    full.addEventListener('click',function(){if(document.fullscreenElement){var p=document.exitFullscreen();if(p&&p.catch)p.catch(function(){});}else goFull();});
    document.addEventListener('fullscreenchange',function(){if(m.classList.contains('open'))labels();});
    function open(){var site=document.documentElement.lang==='ja'?'ja':'en';lang=site;on=true;
      try{var p=localStorage.getItem('nsp-sub-lang');if(p&&Object.prototype.hasOwnProperty.call(SUBS,p))lang=p;on=localStorage.getItem('nsp-sub-on')!=='0';}catch(e){}
      big=window.matchMedia('(max-width:700px) and (orientation:portrait), (max-height:600px) and (pointer:coarse)').matches;cur=0;labels();paint();m.classList.toggle('bigsubs',big);
      if(m.classList.contains('open'))return;
      m.classList.add('open');m.querySelector('.x').focus();connectPlayer();if(big)goFull();}
    function close(){clearTimeout(hideT);clearTimeout(noticeT);m.classList.remove('notice');state=-1;resume=false;m.classList.remove('playing');m.classList.remove('zoom');if(document.fullscreenElement){var p=document.exitFullscreen();if(p&&p.catch)p.catch(function(){});}m.classList.remove('open');big=false;subs.textContent='';player=null;generation++;source='';wanted=false;prewarming=false;warmAttempted=true;suspended=false;mediaAttached=false;destroyHls();v.pause();v.removeAttribute('src');v.load();}
        document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-teaser]');if(a){e.preventDefault();open();}});
    m.addEventListener('click',function(e){if(e.target===m||e.target.classList.contains('x'))close();});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
  })();

(function(){
  var d=document.getElementById('drawer'),b=document.getElementById('menubtn');
  function set(o){d.classList.toggle('open',o);d.setAttribute('aria-hidden',o?'false':'true');d.inert=!o;b.setAttribute('aria-expanded',o?'true':'false');document.documentElement.classList.toggle('menu-open',o);}
  var p=d.querySelector('.drawer-panel');
  d.addEventListener('touchmove',function(e){if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight)e.preventDefault();},{passive:false});
  d.inert=true;
  b.addEventListener('click',function(){set(true);});
  d.addEventListener('click',function(e){if(e.target.closest('[data-close]'))set(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')set(false);});
  ['en','ja'].forEach(function(l){var a=document.getElementById('b-'+l);a.addEventListener('click',function(){try{localStorage.setItem('nsp-lang',l)}catch(e){}});});
  function filmView(){var film=document.body.getAttribute('data-film');if(film&&window.gtag)gtag('event','film_page_view',{film:film,page_language:document.documentElement.lang});}
  filmView();

  // change pages in place: only the content under the header is swapped, each page keeps its own address
  if(!window.fetch||!window.history.pushState||!window.DOMParser)return;
  var cache={},here=location.pathname,turn=0;
  // Load the full document for menu destinations so styles match the active page.
  function fullPageRoute(path){return /^\/(?:ja\/)?(?:$|(?:films?|gallery|news|kickstarter|contact|company|services)(?:\/|$))/.test(path);}
  function get(path){
    if(!cache[path]){
      cache[path]=fetch(path,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw 0;return r.text();});
      cache[path].catch(function(){delete cache[path];});
    }
    return cache[path];
  }
  function swap(html){
    var n=new DOMParser().parseFromString(html,'text/html'),m=n.querySelector('main');
    if(!m||n.documentElement.lang!==document.documentElement.lang)throw 0;
    document.querySelector('main').replaceWith(document.adoptNode(m));
    document.title=n.title;
    document.body.className=n.body.className;
    if(n.body.hasAttribute('data-film'))document.body.setAttribute('data-film',n.body.getAttribute('data-film'));else document.body.removeAttribute('data-film');
    ['link[rel="canonical"]','meta[name="description"]'].forEach(function(q){var a=document.head.querySelector(q),c=n.head.querySelector(q);if(a&&c)a.replaceWith(document.adoptNode(c));});
    ['b-en','b-ja'].forEach(function(id){document.getElementById(id).setAttribute('href',n.getElementById(id).getAttribute('href'));});
    var now=n.querySelectorAll('header nav a.l');
    [].forEach.call(document.querySelectorAll('header nav a.l'),function(a,i){if(now[i]&&now[i].hasAttribute('aria-current'))a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  }
  function show(url,push,y){
    var mine=++turn;
    get(url.pathname).then(function(html){
      if(mine!==turn)return;
      if(push){history.replaceState({y:window.scrollY},'');history.pushState({y:0},'',url.pathname+url.hash);}
      swap(html);here=url.pathname;
      var t=url.hash&&document.getElementById(url.hash.slice(1));
      set(false);
      if(t)t.scrollIntoView({behavior:'instant'});else window.scrollTo({top:y||0,behavior:'instant'});
      filmView();
    }).catch(function(){if(mine===turn){if(push)location.assign(url.href);else location.reload();}});
  }
  document.addEventListener('click',function(e){
    if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    var a=e.target.closest&&e.target.closest('a[href]');
    if(!a||a.target||a.hasAttribute('download')||a.closest('.lang'))return;
    var url=new URL(a.href,location.href);
    if(url.origin!==location.origin||url.pathname.slice(-1)!=='/')return;
    if(url.pathname===here){
      if(a.closest('#drawer')){e.preventDefault();set(false);window.scrollTo({top:0,behavior:'instant'});}
      return;
    }
    if(fullPageRoute(here)||fullPageRoute(url.pathname))return;
    e.preventDefault();show(url,true);
  });
  window.addEventListener('popstate',function(e){
    set(false);
    if(location.pathname!==here&&(fullPageRoute(here)||fullPageRoute(location.pathname))){turn++;location.reload();return;}
    if(location.pathname!==here)show(new URL(location.href),false,e.state&&e.state.y);else turn++;
  });
  // Back/Forward can restore a whole old document without asking the host.
  window.addEventListener('pageshow',function(e){
    set(false);
    if(e.persisted && /^\/(?:ja\/)?films(?:\/|$)/.test(location.pathname)){
      location.reload();
    }
  });
  // Only prefetch drawer routes that support in-place navigation.
  function warm(){var c=navigator.connection;if(c&&c.saveData)return;[].forEach.call(d.querySelectorAll('a.dl'),function(a){var u=a.getAttribute('href');if(u!==here&&!fullPageRoute(u))get(u).catch(function(){});});}
  if(document.readyState==='complete')setTimeout(warm,200);else window.addEventListener('load',function(){setTimeout(warm,200);});
})();
