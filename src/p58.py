"""p58: thu hồi báo cáo đã gửi trong khung chat; báo cáo đó cũng biến mất khỏi tab Báo cáo. Dùng chung app cũ và mới.
- Chỉ người có nội dung trong báo cáo, chỉ trong ngày (giống quy định "chỉ sửa được báo cáo trong ngày").
- Báo cáo chỉ có mình ghi: ẩn hẳn (đánh dấu mergedInto="thu_hoi", vẫn còn trong kho để khôi phục khi cần).
- Người khác cũng ghi trong báo cáo đó: chỉ rút phần nói chuyện của mình, giữ phần của người khác.
python3 p58.py vào ra"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a[:90], s.count(a)); s = s.replace(a, b)

# báo cáo của mình (trong ngày): chạm giữ 1,5 giây mới hiện nút Thu hồi (ch.thu = bong bóng đang mở nút)
rep('<span class="ch-meta">${esc(logTime(l))}${mine?" · ✓ Đã lưu vào Báo cáo":""}</span></div></div>`;',
    '<span class="ch-meta">${esc(logTime(l))}${mine?" · ✓ Đã lưu vào Báo cáo":""}</span>${l.date===today()&&(mine||(l.talks||[]).some(x=>x.by===S.me))?`<span class="ch-lp" data-lp="${esc(l._sid)}|${esc(l.id)}" hidden></span>${ch.thu===l._sid+"|"+l.id?`<button type="button" class="ch-thu" data-thu="${esc(l._sid)}|${esc(l.id)}">↩ Thu hồi</button>`:""}`:""}</div></div>`;')

fn = r'''
/* ----- Thu hồi báo cáo đã gửi ----- */
function recallLog(sid,lid){
  const D=S.data[sid]||{}, l=(D.logs||[]).find(x=>x.id===lid); if(!l){ toast("Báo cáo này không còn nữa"); return; }
  if(l.date!==today()){ toast("Chỉ thu hồi được báo cáo trong ngày"); return; }
  const pid=l.parentId, d=l.date, now=Date.now(), others=(l.talks||[]).some(t=>t.by!==S.me&&t.t)||(l.by&&l.by!==S.me);
  const fail=e=>{ console.warn("thu hoi",e); toast("⚠ Chưa thu hồi được, kiểm tra mạng rồi thử lại"); };
  const ack=p=>Promise.resolve(p&&p.ack?p.ack:p).catch(fail);
  if(others){
    const talks=(l.talks||[]).filter(t=>t.by!==S.me);
    saveDay(sid,pid,d,{tn:l.tn||{},pyph:!!l.pyph,pyphNote:l.pyphNote||"",sucKhoe:l.sucKhoe||[],hieuQua:l.hieuQua||"",doNhe:l.doNhe||null,khMai:l.khMai||"",keHoach:l.keHoach||[],talks})
      .then(r=>ack(r&&r.ack));
    toast("Đã rút phần nói chuyện của bạn. Người khác cũng ghi trong báo cáo này nên báo cáo vẫn còn.");
  } else {
    const ids=(l._ids&&l._ids.length)?l._ids:[l.id];
    addTomorrowPlans(sid,pid,d,"",l.khMai||"");                       // gỡ việc tự thêm vào Kế hoạch ngày mai (việc chưa làm)
    ids.forEach(x=>{ ack(S.db.doc(`staff/${sid}/logs/${x}`).update({mergedInto:"thu_hoi",recalledBy:S.me,recalledAt:now})); });
    D.logs=D.logs.filter(x=>x.id!==lid);
    const pp=parentOf(sid,pid), upd={};
    if(pp){
      if((pp.hq||[]).some(x=>x.id===lid)) upd.hq=pp.hq.filter(x=>x.id!==lid);
      const sk=pp.skTT||{}, only=Object.keys(sk).filter(k=>sk[k]&&sk[k].first&&sk[k].last&&sk[k].first.d===d&&sk[k].last.d===d);
      if(only.length){ const o=Object.assign({},sk); only.forEach(k=>delete o[k]); upd.skTT=o; }
      if(pp.pyphLast===d && l.pyph) upd.pyphLast=(D.logs.filter(x=>x.parentId===pid&&x.pyph).map(x=>x.date).sort().pop())||"";
      if(Object.keys(upd).length){ Object.assign(pp,upd); ack(S.db.doc(`staff/${sid}/parents/${pid}`).update(upd)); }
    }
    toast("Đã thu hồi báo cáo, đã xoá khỏi tab Báo cáo");
  }
  renderThread(false); ch.sig=sigOf(); renderAll();
}
'''
rep('/* ----- Sự kiện ----- */\nconst vv=window.visualViewport;', fn + '/* ----- Sự kiện ----- */\nconst vv=window.visualViewport;')
# chạm giữ 1,5 giây để hiện nút; bấm nút để thu hồi; chạm chỗ khác thì ẩn nút
rep('$("chThread").onclick=e=>{ const at=e.target.closest(".ch-at[data-o]");',
    '$("chThread").onclick=e=>{ if(ch.held){ ch.held=false; return; }                 // nhả tay sau khi giữ: không tính là bấm\n  const th=e.target.closest("[data-thu]"); if(th){ const [sid,lid]=th.dataset.thu.split("|"); ch.thu=""; recallLog(sid,lid); return; }\n  if(ch.thu){ ch.thu=""; renderThread(false); return; }\n  const at=e.target.closest(".ch-at[data-o]");')
rep('/* ----- Sự kiện ----- */\nconst vv=window.visualViewport;', '''/* ----- Chạm giữ 1,5 giây ----- */
(()=>{ const el=$("chThread"); let t=0, x=0, y=0; const stop=()=>{ clearTimeout(t); t=0; };
  el.addEventListener("pointerdown",e=>{ stop(); ch.held=false; const b=e.target.closest(".ch-b"), m=b&&b.querySelector("[data-lp]"); if(!m||e.target.closest("[data-thu]")||e.button>0) return;
    const key=m.dataset.lp; x=e.clientX; y=e.clientY;
    t=setTimeout(()=>{ t=0; ch.held=true; ch.thu=key; try{ navigator.vibrate&&navigator.vibrate(40); }catch(_){} renderThread(false); },1500); });
  el.addEventListener("pointermove",e=>{ if(t&&Math.hypot(e.clientX-x,e.clientY-y)>10) stop(); });         // đang vuốt để cuộn thì thôi
  ["pointerup","pointercancel","pointerleave","scroll"].forEach(n=>el.addEventListener(n,stop,{passive:true}));
  el.addEventListener("contextmenu",e=>{ const b=e.target.closest(".ch-b"); if(b&&b.querySelector("[data-lp]")) e.preventDefault(); });   // không bật menu sao chép của điện thoại
})();
/* ----- Sự kiện ----- */
const vv=window.visualViewport;''')
rep('.ch-b .ch-meta{display:block;margin-top:4px;font-size:11.5px;color:var(--muted)}',
    '.ch-b .ch-meta{display:block;margin-top:4px;font-size:11.5px;color:var(--muted)}\n.ch-thu{display:block;margin:6px 0 0 auto;border:1px solid var(--line);background:transparent;color:var(--muted);border-radius:99px;padding:4px 12px;font-family:inherit;font-size:12px;font-weight:700;cursor:pointer}.ch-b:has(.ch-lp){-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}')
open(dst, 'w').write(s); print('p58 ok')
