"""Generate vector SVG figures for report/final_report.pdf directly from repository raw data.

Uses only the Python standard library so simulator runtime dependencies remain untouched.
Inputs (read-only):
  - results/week14/windows/e1/summary.csv, results/week14/macos/e1/summary.csv
  - results/week14/windows/e2/summary.csv, results/week14/macos/e2/summary.csv
  - results/week14/windows/e3/raw.json, results/week14/macos/e3/raw.json
  - results/week14/windows/e4/raw.json, results/week14/macos/e4/raw.json
Outputs:
  - report/figures/fig1_architecture.svg
  - report/figures/fig2_e1_e2.svg
  - report/figures/fig3_e3_latency.svg
  - report/figures/fig4_e4_recycle.svg
"""

import csv
import html
import json
import statistics
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = Path(__file__).resolve().parent / "figures"

FONT_SANS = "Malgun Gothic, sans-serif"
FONT_MONO = "Consolas, monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def calc_stats(vals):
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    lo = s[:mid]
    hi = s[mid + 1:] if n % 2 == 1 else s[mid:]
    q1 = statistics.median(lo)
    q3 = statistics.median(hi)
    return {
        "n": n,
        "min": s[0],
        "q1": q1,
        "med": statistics.median(s),
        "q3": q3,
        "max": s[-1],
        "iqr": q3 - q1,
        "sd": statistics.stdev(s) if n > 1 else 0.0,
    }


def make_fig1_architecture():
    """System process architecture and honeypatched session-fork sequence."""
    w, h = 760, 318
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs>',
        '  <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>',
        '  </marker>',
        '  <marker id="arrBlue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>',
        '  </marker>',
        '  <marker id="arrTeal" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>',
        '  </marker>',
        '</defs>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>',
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        # Header
        f'<text x="18" y="24" font-family="{FONT_SANS}" font-size="12.5" font-weight="bold" fill="#0f172a">프로세스 구성과 honeypatched 세션 포크 경로 (127.0.0.1 자동 포트)</text>',
        f'<text x="18" y="40" font-family="{FONT_SANS}" font-size="9.5" fill="#475569">모든 프로세스는 proc.spawn(subprocess.Popen)으로 기동하며, 제어 통신은 HTTP(127.0.0.1)만 사용한다.</text>',
    ]

    # Boxes: Client/Runner, Proxy, Target, Decoy Pool
    boxes = [
        # (x, y, bw, bh, fill, stroke, title, lines)
        (16, 60, 134, 174, "#f8fafc", "#64748b", "Client / runner.py", [
            "단일 TCP 연결 유지",
            "(conn_id: c1, c2...)",
            "POST /heartbeat",
            "GET /session",
            "응답 헤더 4개만 수신",
            "(Server/Date/CT/CL)",
        ]),
        (198, 60, 194, 174, "#eff6ff", "#2563eb", "proxy.py (리버스 프록시)", [
            "공개 포트: 클라이언트 연결",
            "제어 포트: /fork/acquire,",
            "  /fork/restore, /events, /pool",
            "X-HP-Conn 부착 후 전달",
            "204 X-HP-Forked:1 감지 시",
            "업스트림 전환 + 요청 재전송",
        ]),
        (438, 60, 146, 174, "#fef2f2", "#dc2626", "target (server.py)", [
            "초기 힙 H0~H4 + S:c*",
            "hp_init / hp_fork / hp_skip",
            "1) /fork/acquire 호출",
            "2) checkpoint + redact",
            "3) /fork/restore 호출",
            "4) terminate → 204 반환",
        ]),
        (602, 60, 142, 174, "#f0fdfa", "#0d9488", "decoy-1..N (pool.py)", [
            "초기 빈 Heap 대기",
            "/_hp/restore 로 상태 복원",
            "(자기 토큰 유지, 타인 치환)",
            "재전송 요청 200 응답",
            "종료 시 recycling→재기동",
            "available 복귀 (이름 유지)",
        ]),
    ]

    for x, y, bw, bh, fill, stroke, title, lines in boxes:
        parts.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{bw}" height="24" rx="6" fill="{stroke}"/>')
        parts.append(f'<rect x="{x}" y="{y+16}" width="{bw}" height="8" fill="{stroke}"/>')
        parts.append(f'<text x="{x+bw/2}" y="{y+16}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" font-weight="bold" fill="#ffffff">{esc(title)}</text>')
        for i, ln in enumerate(lines):
            parts.append(f'<text x="{x+8}" y="{y+41+i*22}" font-family="{FONT_SANS}" font-size="8.7" fill="#1e293b">{esc(ln)}</text>')

    # Arrows between boxes
    # 1. Client -> Proxy
    parts.append('<line x1="150" y1="104" x2="196" y2="104" stroke="#334155" stroke-width="1.4" marker-end="url(#arr)"/>')
    parts.append(f'<text x="174" y="97" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="bold" fill="#334155">① 공격</text>')
    # 6. Proxy -> Client
    parts.append('<line x1="198" y1="196" x2="152" y2="196" stroke="#0f766e" stroke-width="1.4" marker-end="url(#arrTeal)"/>')
    parts.append(f'<text x="174" y="210" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" font-weight="bold" fill="#0f766e">⑥ 200</text>')
    parts.append(f'<text x="174" y="221" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="#0f766e">(가짜 응답)</text>')

    # 2. Proxy -> Target
    parts.append('<line x1="392" y1="102" x2="436" y2="102" stroke="#334155" stroke-width="1.4" marker-end="url(#arr)"/>')
    parts.append(f'<text x="414" y="95" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="bold" fill="#334155">② 전달</text>')
    # 3. Target <-> Proxy control
    parts.append('<line x1="438" y1="144" x2="394" y2="144" stroke="#1d4ed8" stroke-width="1.3" stroke-dasharray="3,2" marker-end="url(#arrBlue)"/>')
    parts.append(f'<text x="415" y="137" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" fill="#1d4ed8">③ 제어×2</text>')
    # 4. Target -> Proxy 204
    parts.append('<line x1="438" y1="184" x2="394" y2="184" stroke="#334155" stroke-width="1.4" marker-end="url(#arr)"/>')
    parts.append(f'<text x="415" y="177" text-anchor="middle" font-family="{FONT_SANS}" font-size="8" font-weight="bold" fill="#334155">④ 204</text>')

    # 5. Proxy -> Decoy (routed over bottom track)
    parts.append('<path d="M 326 234 L 326 263 L 673 263 L 673 236" fill="none" stroke="#0f766e" stroke-width="1.5" marker-end="url(#arrTeal)"/>')
    parts.append(f'<text x="500" y="256" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.4" font-weight="bold" fill="#0f766e">⑤ /_hp/restore 스냅샷 전달 후 같은 요청을 미끼에 재전송(replay) → 이후 동일 연결 유지</text>')

    # Memory layout bar at bottom
    parts.append('<rect x="18" y="276" width="724" height="30" rx="4" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.9"/>')
    parts.append(f'<text x="28" y="295" font-family="{FONT_SANS}" font-size="8.6" font-weight="bold" fill="#0f172a">메모리 뷰 view(buf, heap):</text>')
    segs = [
        (178, 72, "#e2e8f0", "#475569", "buf 0..15"),
        (252, 54, "#f1f5f9", "#64748b", "H0 16..23"),
        (308, 74, "#fee2e2", "#991b1b", "H1 24..43*"),
        (384, 74, "#fee2e2", "#991b1b", "H2 44..63*"),
        (460, 84, "#fef3c7", "#92400e", "H3 64..83* (freed)"),
        (546, 78, "#fee2e2", "#991b1b", "H4 84..107*"),
        (626, 108, "#dcfce7", "#166534", "S:c1, S:c2 108.."),
    ]
    for sx, sw, sfill, sfg, slbl in segs:
        parts.append(f'<rect x="{sx}" y="281" width="{sw}" height="20" rx="3" fill="{sfill}" stroke="{sfg}" stroke-width="0.7"/>')
        parts.append(f'<text x="{sx+sw/2}" y="294" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" fill="{sfg}">{esc(slbl)}</text>')

    parts.append('</svg>')
    (FIG_DIR / "fig1_architecture.svg").write_text("\n".join(parts), encoding="utf-8", newline="\n")


def make_fig2_e1_e2():
    """Deterministic E1 (leaked/redacted by policy) & E2 (decoy vs 400 by pool size) from CSV."""
    w_e1 = list(csv.DictReader((REPO_ROOT / "results/week14/windows/e1/summary.csv").open(encoding="utf-8", newline="")))
    m_e1 = list(csv.DictReader((REPO_ROOT / "results/week14/macos/e1/summary.csv").open(encoding="utf-8", newline="")))
    w_e2 = list(csv.DictReader((REPO_ROOT / "results/week14/windows/e2/summary.csv").open(encoding="utf-8", newline="")))
    m_e2 = list(csv.DictReader((REPO_ROOT / "results/week14/macos/e2/summary.csv").open(encoding="utf-8", newline="")))
    assert w_e1 == m_e1, "Windows and macOS E1 summary.csv must match"
    assert w_e2 == m_e2, "Windows and macOS E2 summary.csv must match"

    e1_map = {r["condition"]: (int(r["leaked"]), int(r["redacted"])) for r in w_e1}
    e2_map = {r["condition"]: (int(r["decoy_count"]), int(r["reject_count"]), int(r["leaked"])) for r in w_e2}

    w, h = 760, 265
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>',
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    # Left panel: E1 leaked vs redacted (attack req2, freed_session req2, leak_freed req1)
    parts.append(f'<text x="18" y="23" font-family="{FONT_SANS}" font-size="11.5" font-weight="bold" fill="#0f172a">(a) E1: 정책별 공격 요청 1회 leaked / redacted (양 OS 동일, 각 3회)</text>')
    parts.append(f'<text x="18" y="37" font-family="{FONT_SANS}" font-size="8.6" fill="#475569">조건: honeypatched, pool=2 | 빨강: leaked(실제 비밀), 파랑: redacted(스냅샷 치환 레코드 수)</text>')

    # Legend for (a)
    parts.append('<rect x="330" y="46" width="10" height="10" fill="#dc2626"/>')
    parts.append(f'<text x="344" y="55" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">leaked (실제 비밀)</text>')
    parts.append('<rect x="424" y="46" width="10" height="10" fill="#2563eb"/>')
    parts.append(f'<text x="438" y="55" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">redacted (치환)</text>')

    # Axes for (a)
    ax_x0, ax_x1 = 44, 488
    ax_y0, ax_y1 = 212, 72
    max_v = 6
    for tick in range(0, max_v + 1):
        ty = ax_y0 - (tick / max_v) * (ax_y0 - ax_y1)
        parts.append(f'<line x1="{ax_x0}" y1="{ty:.1f}" x2="{ax_x1}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="0.8"/>')
        parts.append(f'<text x="{ax_x0-6}" y="{ty+3:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" fill="#475569">{tick}</text>')
    parts.append(f'<line x1="{ax_x0}" y1="{ax_y0}" x2="{ax_x1}" y2="{ax_y0}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'<line x1="{ax_x0}" y1="{ax_y1}" x2="{ax_x0}" y2="{ax_y0}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'<text x="16" y="144" transform="rotate(-90 16 144)" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">건수 (개)</text>')

    groups = [
        ("attack ②", "attack", "request_2"),
        ("freed_session ②", "freed_session", "request_2"),
        ("leak_freed ①", "leak_freed", "request_1"),
    ]
    policies = ["on", "nofreed", "off"]
    group_w = (ax_x1 - ax_x0) / 3.0
    for gi, (glabel, sc, rq) in enumerate(groups):
        gx = ax_x0 + gi * group_w
        if gi > 0:
            parts.append(f'<line x1="{gx:.1f}" y1="{ax_y1}" x2="{gx:.1f}" y2="{ax_y0+28}" stroke="#cbd5e1" stroke-dasharray="3,2" stroke-width="0.8"/>')
        parts.append(f'<text x="{gx+group_w/2:.1f}" y="242" text-anchor="middle" font-family="{FONT_SANS}" font-size="9" font-weight="bold" fill="#0f172a">{esc(glabel)}</text>')
        for pi, pol in enumerate(policies):
            leaked, redacted = e1_map[f"{sc}/{pol}/{rq}"]
            px = gx + 12 + pi * 44
            bw = 15
            # leaked bar
            lh = (leaked / max_v) * (ax_y0 - ax_y1)
            if leaked > 0:
                parts.append(f'<rect x="{px:.1f}" y="{ax_y0-lh:.1f}" width="{bw}" height="{lh:.1f}" fill="#dc2626"/>')
            parts.append(f'<text x="{px+bw/2:.1f}" y="{ax_y0-lh-3:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.8" fill="#991b1b">{leaked}</text>')
            # redacted bar
            rh = (redacted / max_v) * (ax_y0 - ax_y1)
            if redacted > 0:
                parts.append(f'<rect x="{px+bw+2:.1f}" y="{ax_y0-rh:.1f}" width="{bw}" height="{rh:.1f}" fill="#2563eb"/>')
            parts.append(f'<text x="{px+bw+2+bw/2:.1f}" y="{ax_y0-rh-3:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.8" fill="#1d4ed8">{redacted}</text>')
            parts.append(f'<text x="{px+bw+1:.1f}" y="224" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="#334155">{pol}</text>')

    # Divider
    parts.append('<line x1="504" y1="14" x2="504" y2="250" stroke="#cbd5e1" stroke-width="1"/>')

    # Right panel: E2 pool capacity
    parts.append(f'<text x="518" y="23" font-family="{FONT_SANS}" font-size="11.5" font-weight="bold" fill="#0f172a">(b) E2: pool 크기별 배정/거부</text>')
    parts.append(f'<text x="518" y="37" font-family="{FONT_SANS}" font-size="8.6" fill="#475569">공격 3연결 유지, 양 OS 동일 (각 3회, leaked=0)</text>')

    parts.append('<rect x="520" y="46" width="10" height="10" fill="#0d9488"/>')
    parts.append(f'<text x="534" y="55" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">decoy (200, ok)</text>')
    parts.append('<rect x="622" y="46" width="10" height="10" fill="#d97706"/>')
    parts.append(f'<text x="636" y="55" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">400 (exhausted)</text>')

    bx_x0, bx_x1 = 548, 742
    bx_y0, bx_y1 = 212, 72
    for tick in range(0, 4):
        ty = bx_y0 - (tick / 3.5) * (bx_y0 - bx_y1)
        parts.append(f'<line x1="{bx_x0}" y1="{ty:.1f}" x2="{bx_x1}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="0.8"/>')
        parts.append(f'<text x="{bx_x0-6}" y="{ty+3:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" fill="#475569">{tick}</text>')
    parts.append(f'<line x1="{bx_x0}" y1="{bx_y0}" x2="{bx_x1}" y2="{bx_y0}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'<line x1="{bx_x0}" y1="{bx_y1}" x2="{bx_x0}" y2="{bx_y0}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'<text x="524" y="144" transform="rotate(-90 524 144)" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" fill="#334155">연결 수 (개)</text>')

    for idx, cond in enumerate(["pool=0", "pool=1", "pool=2"]):
        decoy_c, rej_c, leaked_c = e2_map[cond]
        assert leaked_c == 0
        cx = bx_x0 + 18 + idx * 60
        bw = 34
        dh = (decoy_c / 3.5) * (bx_y0 - bx_y1)
        rh = (rej_c / 3.5) * (bx_y0 - bx_y1)
        # Stacked bar: decoy at bottom, reject on top
        if decoy_c > 0:
            parts.append(f'<rect x="{cx}" y="{bx_y0-dh:.1f}" width="{bw}" height="{dh:.1f}" fill="#0d9488"/>')
            parts.append(f'<text x="{cx+bw/2:.1f}" y="{bx_y0-dh/2+3:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="bold" fill="#ffffff">{decoy_c}</text>')
        if rej_c > 0:
            parts.append(f'<rect x="{cx}" y="{bx_y0-dh-rh:.1f}" width="{bw}" height="{rh:.1f}" fill="#d97706"/>')
            parts.append(f'<text x="{cx+bw/2:.1f}" y="{bx_y0-dh-rh/2+3:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="bold" fill="#ffffff">{rej_c}</text>')
        parts.append(f'<text x="{cx+bw/2:.1f}" y="226" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="bold" fill="#0f172a">{cond}</text>')
        parts.append(f'<text x="{cx+bw/2:.1f}" y="241" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="#475569">{decoy_c}/{rej_c}</text>')

    parts.append('</svg>')
    (FIG_DIR / "fig2_e1_e2.svg").write_text("\n".join(parts), encoding="utf-8", newline="\n")


def _draw_horizontal_panel(parts, x0, y0, pw, ph, title, subtitle, series, x_max, ticks, unit="ms"):
    """Draw a clean box-plot + individual raw data points panel."""
    parts.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>')
    parts.append(f'<text x="{x0+12}" y="{y0+19}" font-family="{FONT_SANS}" font-size="10.8" font-weight="bold" fill="#0f172a">{esc(title)}</text>')
    parts.append(f'<text x="{x0+12}" y="{y0+33}" font-family="{FONT_SANS}" font-size="8.3" fill="#475569">{esc(subtitle)}</text>')

    plot_x0 = x0 + 92
    plot_x1 = x0 + pw - 16
    plot_y0 = y0 + 44
    plot_y1 = y0 + ph - 30

    def sx(v):
        return plot_x0 + (v / x_max) * (plot_x1 - plot_x0)

    # Grid lines and x-axis ticks
    for tv in ticks:
        tx = sx(tv)
        parts.append(f'<line x1="{tx:.1f}" y1="{plot_y0}" x2="{tx:.1f}" y2="{plot_y1}" stroke="#e2e8f0" stroke-width="0.8"/>')
        lbl = f"{tv:.1f}" if isinstance(tv, float) and tv % 1 != 0 else f"{int(tv)}"
        parts.append(f'<text x="{tx:.1f}" y="{plot_y1+13}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" fill="#475569">{lbl}</text>')

    parts.append(f'<line x1="{plot_x0}" y1="{plot_y1}" x2="{plot_x1}" y2="{plot_y1}" stroke="#334155" stroke-width="1"/>')
    parts.append(f'<text x="{(plot_x0+plot_x1)/2:.1f}" y="{y0+ph-5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.4" fill="#334155">응답 시간 ({unit}) — OS별 독립 축</text>')

    n_rows = len(series)
    row_h = (plot_y1 - plot_y0) / max(n_rows, 1)

    for idx, (label, color, fill_light, vals) in enumerate(series):
        st = calc_stats(vals)
        cy = plot_y0 + (idx + 0.5) * row_h
        # Row label & median text
        parts.append(f'<text x="{plot_x0-8}" y="{cy-2:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" font-weight="bold" fill="#0f172a">{esc(label)}</text>')
        parts.append(f'<text x="{plot_x0-8}" y="{cy+10:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="7.6" fill="#475569">med {st["med"]:.3f}</text>')

        # Whisker min -> max
        parts.append(f'<line x1="{sx(st["min"]):.1f}" y1="{cy:.1f}" x2="{sx(st["max"]):.1f}" y2="{cy:.1f}" stroke="{color}" stroke-width="1.3"/>')
        parts.append(f'<line x1="{sx(st["min"]):.1f}" y1="{cy-6:.1f}" x2="{sx(st["min"]):.1f}" y2="{cy+6:.1f}" stroke="{color}" stroke-width="1.3"/>')
        parts.append(f'<line x1="{sx(st["max"]):.1f}" y1="{cy-6:.1f}" x2="{sx(st["max"]):.1f}" y2="{cy+6:.1f}" stroke="{color}" stroke-width="1.3"/>')

        # IQR Box
        bx0 = sx(st["q1"])
        bx1 = sx(st["q3"])
        bw = max(bx1 - bx0, 1.5)
        parts.append(f'<rect x="{bx0:.1f}" y="{cy-10:.1f}" width="{bw:.1f}" height="20" rx="2" fill="{fill_light}" stroke="{color}" stroke-width="1.4"/>')
        # Median line
        mx = sx(st["med"])
        parts.append(f'<line x1="{mx:.1f}" y1="{cy-11:.1f}" x2="{mx:.1f}" y2="{cy+11:.1f}" stroke="#0f172a" stroke-width="2.2"/>')

        # Individual 30 raw points (deterministic vertical jitter)
        jitter_offsets = [-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5]
        for vi, v in enumerate(sorted(vals)):
            jy = cy + jitter_offsets[vi % len(jitter_offsets)]
            parts.append(f'<circle cx="{sx(v):.1f}" cy="{jy:.1f}" r="2.0" fill="{color}" fill-opacity="0.72"/>')


def make_fig3_e3_latency():
    """E3 latency distribution: separate Windows and macOS panels from raw.json."""
    w_raw = json.loads((REPO_ROOT / "results/week14/windows/e3/raw.json").read_text(encoding="utf-8"))
    m_raw = json.loads((REPO_ROOT / "results/week14/macos/e3/raw.json").read_text(encoding="utf-8"))

    modes = [
        ("unpatched", "#475569", "#e2e8f0"),
        ("patched", "#2563eb", "#dbeafe"),
        ("honeypatched", "#dc2626", "#fee2e2"),
    ]
    w_series = [
        (m, col, fl, [r["elapsed_ms"] for r in w_raw if r["condition"] == m and not r["is_warmup"] and r["ok"]])
        for m, col, fl in modes
    ]
    m_series = [
        (m, col, fl, [r["elapsed_ms"] for r in m_raw if r["condition"] == m and not r["is_warmup"] and r["ok"]])
        for m, col, fl in modes
    ]

    w, h = 760, 218
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>',
    ]
    _draw_horizontal_panel(
        parts, 2, 2, 372, 214,
        "(a) Windows 11 · Python 3.14.3 (E3 본측정)",
        "attack ② 요청, mode별 n=30 (예열 3회 제외·보존, 실패 0)",
        w_series, x_max=80.0, ticks=[0, 10, 20, 30, 40, 50, 60, 70, 80]
    )
    _draw_horizontal_panel(
        parts, 386, 2, 372, 214,
        "(b) macOS 26.6.2 · Python 3.13.13 (E3 본측정)",
        "attack ② 요청, mode별 n=30 (예열 3회 제외·보존, 실패 0)",
        m_series, x_max=2.5, ticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
    )
    parts.append('</svg>')
    (FIG_DIR / "fig3_e3_latency.svg").write_text("\n".join(parts), encoding="utf-8", newline="\n")


def make_fig4_e4_recycle():
    """E4 pool=1 recycle time distribution: separate Windows and macOS panels from raw.json."""
    w_raw = json.loads((REPO_ROOT / "results/week14/windows/e4/raw.json").read_text(encoding="utf-8"))
    m_raw = json.loads((REPO_ROOT / "results/week14/macos/e4/raw.json").read_text(encoding="utf-8"))

    w_vals = [r["elapsed_ms"] for r in w_raw if not r["is_warmup"] and r["ok"]]
    m_vals = [r["elapsed_ms"] for r in m_raw if not r["is_warmup"] and r["ok"]]

    w, h = 760, 146
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>',
    ]

    # Custom bounded x-axis panels for E4 so distribution spread is clearly readable
    def draw_e4_panel(x0, title, subtitle, vals, x_min, x_max, ticks, color, fill_light):
        pw, ph = 372, 142
        parts.append(f'<rect x="{x0}" y="2" width="{pw}" height="{ph}" rx="5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>')
        parts.append(f'<text x="{x0+12}" y="20" font-family="{FONT_SANS}" font-size="10.6" font-weight="bold" fill="#0f172a">{esc(title)}</text>')
        parts.append(f'<text x="{x0+12}" y="33" font-family="{FONT_SANS}" font-size="8.1" fill="#475569">{esc(subtitle)}</text>')
        px0, px1 = x0 + 82, x0 + pw - 16
        py0, py1 = 44, 112

        def sx(v):
            return px0 + ((v - x_min) / (x_max - x_min)) * (px1 - px0)

        for tv in ticks:
            tx = sx(tv)
            parts.append(f'<line x1="{tx:.1f}" y1="{py0}" x2="{tx:.1f}" y2="{py1}" stroke="#e2e8f0" stroke-width="0.8"/>')
            parts.append(f'<text x="{tx:.1f}" y="{py1+12}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.1" fill="#475569">{int(tv)}</text>')

        parts.append(f'<line x1="{px0}" y1="{py1}" x2="{px1}" y2="{py1}" stroke="#334155" stroke-width="1"/>')
        parts.append(f'<text x="{(px0+px1)/2:.1f}" y="138" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" fill="#334155">close 직전 ~ available 관측 (ms, OS별 독립 축)</text>')

        st = calc_stats(vals)
        cy = (py0 + py1) / 2.0
        parts.append(f'<text x="{px0-8}" y="{cy-3:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" font-weight="bold" fill="#0f172a">pool=1</text>')
        parts.append(f'<text x="{px0-8}" y="{cy+9:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="7.6" fill="#475569">med {st["med"]:.3f}</text>')

        parts.append(f'<line x1="{sx(st["min"]):.1f}" y1="{cy:.1f}" x2="{sx(st["max"]):.1f}" y2="{cy:.1f}" stroke="{color}" stroke-width="1.4"/>')
        parts.append(f'<line x1="{sx(st["min"]):.1f}" y1="{cy-7:.1f}" x2="{sx(st["min"]):.1f}" y2="{cy+7:.1f}" stroke="{color}" stroke-width="1.4"/>')
        parts.append(f'<line x1="{sx(st["max"]):.1f}" y1="{cy-7:.1f}" x2="{sx(st["max"]):.1f}" y2="{cy+7:.1f}" stroke="{color}" stroke-width="1.4"/>')

        bx0, bx1 = sx(st["q1"]), sx(st["q3"])
        parts.append(f'<rect x="{bx0:.1f}" y="{cy-12:.1f}" width="{max(bx1-bx0, 1.5):.1f}" height="24" rx="2" fill="{fill_light}" stroke="{color}" stroke-width="1.4"/>')
        mx = sx(st["med"])
        parts.append(f'<line x1="{mx:.1f}" y1="{cy-13:.1f}" x2="{mx:.1f}" y2="{cy+13:.1f}" stroke="#0f172a" stroke-width="2.2"/>')

        jit = [-9, -6, -3, 0, 3, 6, 9]
        for vi, v in enumerate(sorted(vals)):
            parts.append(f'<circle cx="{sx(v):.1f}" cy="{cy+jit[vi%len(jit)]:.1f}" r="2.2" fill="{color}" fill-opacity="0.72"/>')

        # Annotate min/max cleanly above whisker ends
        parts.append(f'<text x="{sx(st["min"]):.1f}" y="{cy-16:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" fill="#475569">{st["min"]:.1f}</text>')
        parts.append(f'<text x="{sx(st["max"]):.1f}" y="{cy-16:.1f}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.5" fill="#475569">{st["max"]:.1f}</text>')

    draw_e4_panel(
        2,
        "(a) Windows 11 · Python 3.14.3 (E4 본측정)",
        "pool=1, n=30 (예열 3회 제외·보존, 실패 0, 10ms 폴링 포함)",
        w_vals, 320, 460, [320, 340, 360, 380, 400, 420, 440, 460], "#0f766e", "#ccfbf1"
    )
    draw_e4_panel(
        386,
        "(b) macOS 26.6.2 · Python 3.13.13 (E4 본측정)",
        "pool=1, n=30 (예열 3회 제외·보존, 실패 0, 10ms 폴링 포함)",
        m_vals, 46, 54, [46, 48, 50, 52, 54], "#0f766e", "#ccfbf1"
    )
    parts.append('</svg>')
    (FIG_DIR / "fig4_e4_recycle.svg").write_text("\n".join(parts), encoding="utf-8", newline="\n")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_fig1_architecture()
    make_fig2_e1_e2()
    make_fig3_e3_latency()
    make_fig4_e4_recycle()
    print("Generated 4 SVG figures in", FIG_DIR)


if __name__ == "__main__":
    main()
