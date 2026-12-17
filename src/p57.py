"""p57: tiếng chuông khi có thay đổi do người khác làm: tin nhắn chat mới, báo cáo mới/được bổ sung, ghi chú của sếp, thông điệp của GĐ.
Dùng chung app cũ và mới. Chuông tạo bằng WebAudio (không cần file âm thanh), có nút 🔔 bật/tắt ở đầu trang, nhớ lựa chọn trên máy.
python3 p54.py vào ra"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a[:90], s.count(a)); s = s.replace(a, b)

BELL = r'''
<script>
/* v54: chuông báo. bellScan() so với lần trước: chỉ kêu với thay đổi MỚI do người khác làm, lần tải đầu tiên (nền) thì im lặng. */
(function(){
  const BS = window.__bs = {m:{}, ready:{}, last:0, n:0}; let ac = null;
  const LSG = k => { try{ return localStorage.getItem(k); }catch(e){ return null; } }, LSS = (k,v) => { try{ localStorage.setItem(k,v); }catch(e){} };
  const on = () => LSG("cskh_bell") !== "0";
  function ctx(){ try{ ac = ac || new (window.AudioContext||window.webkitAudioContext)(); if(ac.state==="suspended") ac.resume(); return ac; }catch(e){ return null; } }
  ["pointerdown","touchend","keydown"].forEach(ev=>window.addEventListener(ev, ctx, {passive:true}));      // Safari/iPhone chỉ cho phát tiếng sau khi người dùng chạm
  function bell(){ const c = ctx(); if(!c) return;
    /* chuông to và vang: 3 nốt đi lên nhanh (si - mi - sol), mỗi nốt có thêm hoà âm quãng tám cho sáng tiếng, chỉ 1 lần, ngắn gọn; nén âm để to mà không rè */
    const t0 = c.currentTime, comp = c.createDynamicsCompressor(), master = c.createGain(); master.gain.value = 1; comp.connect(master); master.connect(c.destination);
    const note = (f, at, dur, vol) => [["sine",1,1],["triangle",2,.45],["sine",3,.18]].forEach(([type,mul,amp])=>{ const o=c.createOscillator(), g=c.createGain(); o.type=type; o.frequency.value=f*mul;
      g.gain.setValueAtTime(.0001,at); g.gain.exponentialRampToValueAtTime(vol*amp,at+.015); g.gain.exponentialRampToValueAtTime(.0001,at+dur);
      o.connect(g); g.connect(comp); o.start(at); o.stop(at+dur+.05); });
    [[987.8,0],[1318.5,.12],[1568,.24]].forEach(([f,d],i)=>note(f, t0+d, i===2?.55:.3, .9)); }
  function chime(){ bell(); }
  function ring(label, n){ if(!on()) return; const t = Date.now(); if(t-BS.last<1500) return; BS.last = t; BS.n++;
    chime(); try{ navigator.vibrate && navigator.vibrate(120); }catch(e){}
    try{ window.__toast && window.__toast("🔔 "+label+(n>1?" ("+n+")":"")); }catch(e){}
    try{ if(document.hidden && window.Notification && Notification.permission==="granted") new Notification("Sổ CSKH",{body:label+(n>1?" ("+n+")":""),icon:"icon-192.png",tag:"bell"}); }catch(e){} }
  window.bellScan = function(key, rows, label){ const m = BS.m[key] || (BS.m[key] = new Map()), first = !BS.ready[key]; BS.ready[key] = 1; let n = 0; const now = Date.now();
    (rows||[]).forEach(r=>{ if(!r || r.id==null) return; const t = Number(r.updatedAt||r.createdAt||r.at||0), old = m.get(r.id); m.set(r.id, t);
      if(first || (old!==undefined && t<=old)) return;
      if(String(r.lastBy||r.by||"") === String(window.__bellMe||"")) return;          // việc do chính mình làm thì không kêu
      if(!t || now-t > 120000) return;                                                 // dữ liệu cũ vừa được tải về: không kêu
      n++; });
    if(n) ring(label, n); };
  window.bellTest = chime;
  document.addEventListener("DOMContentLoaded", ()=>{ const b = document.getElementById("bellBtn"); if(!b) return;
    const paint = () => { b.textContent = on() ? "🔔" : "🔕"; b.classList.toggle("off", !on()); b.setAttribute("aria-pressed", on()); };
    paint(); b.onclick = () => { LSS("cskh_bell", on()?"0":"1"); paint(); if(on()) chime(); try{ window.__toast && window.__toast(on()?"Đã bật chuông báo":"Đã tắt chuông báo"); }catch(e){} }; });
})();
</script>
'''
# nút bật/tắt chuông ở đầu trang
rep('<div class="top-acts">', '<div class="top-acts"><button type="button" class="zalo-grp" id="bellBtn" aria-label="Chuông báo" title="Bật/tắt chuông báo" style="font-size:16px;padding:5px 9px">🔔</button>')
# mã người đang dùng + hàm hiện thông báo cho chuông
rep('S.me=u.uid; $("signOut").hidden=false;', 'S.me=u.uid; window.__bellMe=u.uid; window.__toast=toast; $("signOut").hidden=false;')
# báo cáo mới / được bổ sung bởi người khác
rep('S.data[sid].rawLogs=snap.docs.map(d=>({id:d.id,...d.data()}));', 'S.data[sid].rawLogs=snap.docs.map(d=>({id:d.id,...d.data()})); window.bellScan&&bellScan("log:"+sid,S.data[sid].rawLogs,"Báo cáo mới");')
# ghi chú của sếp
rep('S.data[sid].notes=snap.docs.map(d=>({id:d.id,...d.data()})); renderAll();', 'S.data[sid].notes=snap.docs.map(d=>({id:d.id,...d.data()})); window.bellScan&&bellScan("note:"+sid,S.data[sid].notes,"Ghi chú mới của sếp"); renderAll();')
# thông điệp của GĐ
rep('S.msg = d.exists?{id:d.id,...d.data()}:null; renderMsg(); renderMsgBtn();', 'S.msg = d.exists?{id:d.id,...d.data()}:null; window.bellScan&&bellScan("msg",S.msg&&S.msg.active?[S.msg]:[],"Thông điệp mới của GĐ"); renderMsg(); renderMsgBtn();')
# tin nhắn chat mới (dòng này do p51 tạo ra: chạy p54 SAU p51)
rep('ch.chat[sid]=nl; if(!sheet.hidden){', 'ch.chat[sid]=nl; window.bellScan&&bellScan("chat:"+sid,nl,"Tin nhắn mới"); if(!sheet.hidden){')
i = s.index('</head>'); s = s[:i] + BELL + s[i:]
open(dst, 'w').write(s); print('p54 ok')
