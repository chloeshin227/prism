"""
화면 곳곳에서 같이 쓰는 UI 도우미 함수 모음.
"""

from pathlib import Path
import streamlit as st
import json
import streamlit.components.v1 as components


def render(html: str) -> None:
    """HTML 조각을 화면에 그립니다.
    마크다운이 들여쓰기·빈 줄을 '코드 블록'으로 오해하지 않도록
    각 줄의 앞뒤 공백과 빈 줄을 정리한 뒤 출력합니다."""
    lines = [line.strip() for line in html.strip().splitlines() if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def toggle_mono() -> None:
    st.session_state.mono = not st.session_state.mono


def navbar(pages, current) -> None:
    """상단 고정 유리 내비게이션 바 + 우측 monochrome 버튼"""
    # 현재 페이지 강조 스타일은 바 '밖'에서 한 번만 넣어요. (바 안에 넣으면 그 칸만 위로 밀려 올라감)
    active = next((i for i, p in enumerate(pages) if p.title == current.title), 0)
    render(
        f"<style>.st-key-nav_{active} a{{background:var(--glass-strong)!important;"
        f"box-shadow:inset 0 1px 0 var(--glass-highlight);}}"
        f".st-key-nav_{active} a p{{color:var(--text)!important;}}</style>"
    )
    with st.container(key="navbar"):
        cols = st.columns([2.4, 0.9, 1.05, 0.9, 0.95, 1.05, 1.8], vertical_alignment="center")
        with cols[0]:
            render(
                '<div class="brand mm"><span class="brand-mark"></span>PRISM'
                '<span class="brand-sub">Investment Simulator</span></div>'
            )
        for i, (col, page) in enumerate(zip(cols[1:6], pages)):
            with col:
                with st.container(key=f"nav_{i}"):
                    st.page_link(page, label=page.title)
        with cols[6]:
            st.button("monochrome", key="mono_btn", on_click=toggle_mono)


def section_head(kicker: str, title: str, sub: str = "", center: bool = False) -> None:
    c = " center" if center else ""
    sub_html = f'<div class="section-sub{c}">{sub}</div>' if sub else ""
    render(
        f"""
        <div class="mm reveal{c}" style="margin-bottom:28px">
          <div class="kicker">{kicker}</div>
          <div class="section-title">{title}</div>
          {sub_html}
        </div>
        """
    )


def spacer(vh: float = 10) -> None:
    render(f'<div style="height:{vh}vh"></div>')


def won(v: float) -> str:
    """10000000 → ₩10,000,000"""
    return f"₩{v:,.0f}"


def pct(r: float, digits: int = 1) -> str:
    """0.123 → +12.3%"""
    return f"{r * 100:+.{digits}f}%"


def tone(r: float) -> str:
    """상승/하락/보합에 맞는 CSS 클래스 (한국식: 상승=붉은 계열, 하락=푸른 계열)"""
    if r > 0.0005:
        return "up"
    if r < -0.0005:
        return "down"
    return "flat"


def footer() -> None:
    render(
        """
        <div class="foot mm">
          <div><span class="foot-title">PRISM — Investment Simulator</span><br>Every decision leaves a lesson.</div>
          <div>모든 기업·시장·뉴스는 교육용으로 만든 가상의 시나리오입니다.<br>
          실제 투자 권유나 조언이 아닙니다.</div>
        </div>
        """
    )

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def background_video(mono: bool) -> None:
    """모드에 맞는 배경 영상을 화면 전체 뒤에 깔아요. (assets/bg_light.mp4, assets/bg_dark.mp4)
    영상 파일이 없으면 아무 일도 하지 않고, 기존 CSS 배경이 그대로 보여요."""
    name = "bg_dark.mp4" if mono else "bg_light.mp4"
    path = ASSETS / name
    if not path.exists():
        return                              # 예외 처리 ⑤: 영상이 없어도 앱은 정상 동작
    try:
        with st.container(key="bgvideo_dark" if mono else "bgvideo_light"):
            st.video(str(path), loop=True, autoplay=True, muted=True)
    except Exception:                       # 예외 처리 ⑥: 영상을 못 읽어도 CSS 배경으로 대체
        return
    # 휴대폰(특히 아이폰)에서도 전체화면으로 넘어가지 않고 배경에서 재생되도록 속성을 보강
    components.html(
        "<script>var n=0,t=setInterval(function(){var d=window.parent.document;"
        "d.querySelectorAll('[class*=\"st-key-bgvideo\"] video').forEach(function(v){"
        "v.setAttribute('playsinline','');v.setAttribute('muted','');v.muted=true;"
        "if(v.paused){v.play().catch(function(){});}});"
        "if(++n>20){clearInterval(t);}},300);</script>",
        height=0,
    )



# ── 리포트 모션: 숫자 카운트업 + S등급 컨페티 ─────────────────────────
_MOTION_JS = """
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 숫자가 0에서 목표값까지 올라가는 효과 (₩10,304,160 / +3.0% 같은 문자열을 그대로 유지)
  function count(el) {
    if (el.dataset.done) return;
    el.dataset.done = '1';
    if (reduce) return;
    var text = el.textContent, m = text.match(/-?\\d[\\d,]*\\.?\\d*/);
    if (!m) return;
    var raw = m[0], num = parseFloat(raw.replace(/,/g, ''));
    if (!num) return;
    var dec = (raw.split('.')[1] || '').length, comma = raw.indexOf(',') > -1;
    var pre = text.slice(0, m.index), post = text.slice(m.index + raw.length), t0 = performance.now();
    function fmt(v) {
      var s = v.toFixed(dec);
      if (comma) { var p = s.split('.'); p[0] = p[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, ','); s = p.join('.'); }
      return s;
    }
    (function step(t) {
      var k = Math.min((t - t0) / 1000, 1), e = 1 - Math.pow(1 - k, 3);
      el.textContent = k < 1 ? pre + fmt(num * e) + post : text;
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  // 짧은 컨페티 (화면 전체 캔버스, 2.8초 뒤 자동 제거)
  window.__prismConfetti = function () {
    if (reduce) return;
    var c = document.createElement('canvas');
    c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:99999';
    c.width = window.innerWidth; c.height = window.innerHeight;
    document.body.appendChild(c);
    var x = c.getContext('2d'), cols = ['#FF5A6E', '#FFC857', '#4FD1C5', '#6C8CFF', '#B28DFF'], P = [], i;
    for (i = 0; i < 150; i++) {
      P.push({ x: c.width / 2 + (Math.random() - .5) * 240, y: c.height * .38,
               vx: (Math.random() - .5) * 15, vy: -Math.random() * 14 - 4, s: 6 + Math.random() * 6,
               r: Math.random() * 6.28, vr: (Math.random() - .5) * .4, c: cols[i % 5] });
    }
    var t0 = performance.now();
    (function f(t) {
      var e = t - t0;
      x.clearRect(0, 0, c.width, c.height);
      P.forEach(function (p) {
        p.vy += .35; p.vx *= .99; p.x += p.vx; p.y += p.vy; p.r += p.vr;
        x.save(); x.translate(p.x, p.y); x.rotate(p.r);
        x.globalAlpha = Math.max(0, 1 - e / 2800); x.fillStyle = p.c;
        x.fillRect(-p.s / 2, -p.s / 3, p.s, p.s * .6); x.restore();
      });
      if (e < 2800) requestAnimationFrame(f); else c.remove();
    })(t0);
  };

  // 화면이 바뀔 때마다 새로 나온 숫자·등급 박스를 찾아 효과를 건다
  function scan() {
    document.querySelectorAll('.stat b.num').forEach(count);
    var g = document.querySelector('.score-box b');
    if (g && !g.dataset.done) {
      g.dataset.done = '1';
      if (g.textContent.trim() === 'S') setTimeout(window.__prismConfetti, 600);
    }
  }
  scan();
  new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
})();
"""


def report_motion() -> None:
    """Report 화면용 모션을 부모 페이지에 한 번만 심어요. (iframe이 사라져도 계속 동작하도록)
    사용자가 '동작 줄이기' 설정을 켰다면 JS 안에서 효과를 건너뜁니다."""
    boot = (
        "<script>(function(){var d=window.parent.document;if(d.getElementById('prism-motion')){return;}"
        "var s=d.createElement('script');s.id='prism-motion';s.textContent=" + json.dumps(_MOTION_JS) + ";"
        "d.head.appendChild(s);})();</script>"
    )
    components.html(boot, height=0)
