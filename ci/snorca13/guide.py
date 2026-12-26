"""Extend both pinned offline guides while preserving their original fragment links."""
from pathlib import Path
from html import escape
import sys

STYLE = """
.v13{margin:1.35rem 0 2.2rem;line-height:1.65;scroll-margin-top:20px}
.v13 h2{margin:4px 0 12px;font-size:clamp(22px,3vw,30px)}
.v13 p{max-width:82ch}
.v13 .module{border-radius:16px;background:#fff;border:1px solid #cfdee2;margin:1rem 0;padding:clamp(14px,2.4vw,27px);scroll-margin-top:22px}
.v13 .topic{color:#006569;font-size:.81rem;font-weight:750;letter-spacing:.07em}
.v13 .twin{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:1rem 0}
.v13 figure{margin:0;background:#f1f6f7;border:1px solid #dfebee;border-radius:12px;padding:18px}
.v13 figcaption{line-height:1.55;font-size:.95rem;margin:0}
.v13 strong{color:#074d51}
.v13 figure strong{display:block;margin:4px 0;font-size:1.03rem}
.v13 svg{display:block;margin:auto;width:100%;max-width:410px;height:auto}
.v13 .key{font-size:.9rem;color:#385560;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
.v13 .square{display:inline-block;vertical-align:middle;border-radius:4px;margin-right:6px;width:14px;height:14px}
.v13 .clear{background:#7cd5ed;border:1px solid #007797}.v13 .base{background:#f0a562;border:1px solid #a74816}
.v13 .path{font-weight:650;color:#0a6268}
.v13 .n{margin-right:12px;color:#18767a;font-variant-numeric:tabular-nums}
.v13 .step{display:flex;align-items:baseline;margin:.66rem 0}
.v13 .check{margin:1rem 0 0;padding:14px 18px;border-left:4px solid #067e82;background:#f1fbfa}
.v13 .sub{font-size:.92em;color:#465e65}
.v13 .sub:last-child{margin-bottom:0}
.v13 .return{font-size:.91rem}
@media(max-width:760px){.v13 .twin{grid-template-columns:1fr}.v13 figure{padding:13px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.v13 .module,.v13 figure{break-inside:avoid}.v13 .twin{grid-template-columns:1fr 1fr}.v13 .return{display:none}}
"""


def cross_section(even, alt, left, right):
    # Fixed outside silhouette in each pair. Each row is one schematic layer.
    parts = [f'<svg role="img" aria-label="{escape(alt)}" viewBox="0 0 404 152" xmlns="http://www.w3.org/2000/svg">']
    def line(x, width, y, clear):
        fill, stroke = ('#7cd5ed','#007797') if clear else ('#f0a562','#a74816')
        parts.append(f'<rect x="{x}" width="{width}" y="{y}" height="15.5" rx="4.5" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    for side, label in enumerate((left, right)):
        start = 11 + 210*side
        for i in range(6):
            y = 7 + i*17
            dx = max(0, 3-i)*15 if even else 0
            edge = start + (129+dx if even else 169)
            depth = (30 if side else 51) if even and i < 4 else (26 if even else 40)
            rim = edge - depth
            gap = (9 if not side and i in (1,2,3,4) else 0) if not even else 0
            line(start, rim-start-gap, y, False)
            line(rim-(1 if side and not even else 0), depth+(1 if side and not even else 0), y, True)
        parts.append(f'<text x="{start+84}" y="134" text-anchor="middle" fill="#17313a" font-family="system-ui,sans-serif" font-size="16" font-weight="600">{escape(label)}</text>')
    parts.append('<path d="M193 55h16m-6-6 6 6-6 6" fill="none" stroke="#14777a" stroke-linecap="round" stroke-width="2.5"/></svg>')
    return ''.join(parts)


def new_pages(lang):
    def tr(en, ja):
        return ja if lang=='ja' else en
    def step(n, en, ja):
        return f'<div class="step"><b class="n">{n:02d}</b><div>{tr(en,ja)}</div></div>'
    def block(anchor, topic, heading, info):
        return f'<div class="module" id="{anchor}"><div class="topic">{topic}</div><h2>{heading}</h2>{info}</div>'
    def diagram(slope, heading, description):
        image = cross_section(slope, description, tr('Off','オフ'), tr('On','オン'))
        return f'<figure>{image}<figcaption><strong>{heading}</strong>{description}</figcaption></figure>'
    title = tr('Model Studio guide','Model Studio 操作ガイド')
    badge = tr('OFFLINE GUIDE   /   MIX LAB 1.11.0','オフラインガイド　/　Mix Lab 1.11.0')
    intro = tr('Choose a part on the plate. Open Model Studio to edit its colours and structure.',
               'プレート上で部品を選び、Model Studioで色や構造を編集します。')
    nav = [('coat13',tr('Clear coat','透明コート')),('palette13',tr('Mix Lab palettes','Mix Lab の色を使う')),
           ('detail13',tr('Panel lines and stringing','墨入れ・糸引き対策'))]
    links = ''.join(f'<a href="#{k}">{s}</a>\n' for k,s in nav)
    first = tr('Hide the coat to check the colour beneath it. Show it again to inspect the outer path.',
               '下地の色はコートを隠して確認し、外周の経路はコートを表示して確認します。')
    coat = '<p class="path">Model Studio → '+tr('Structure → Clear coat','構造 → 透明コート')+'</p>'
    coat += step(1, 'Choose a clear filament that is separate from the inner colours. Set a target thickness. The mixed colours stay underneath.',
                 '内側の配色に使っていない透明材を選び、目標の厚みを設定します。表面に透明な層を重ね、下に混色を残します。')
    coat += step(2, 'Choose the corrections for this part. Check the switches when opening an older project.',
                 '部品に合わせて補正を選びます。以前のプロジェクトを開いたときは、各項目のオン・オフも確認してください。')
    coat += '<div class="key"><span><i class="square clear"></i>'+tr('Clear material','透明材')+'</span><span><i class="square base"></i>'+tr('Colour layer','下地')+'</span>'+tr('Section diagrams · gaps exaggerated','仕組みの断面図　隙間は拡大して表示')+'</div><div class="twin">'
    coat += diagram(True, tr('Even thickness on slopes','均一化　斜面の厚みをそろえる'),
        tr('A sloped wall can collect too much clear material. The correction moves the colour boundary closer to the surface while keeping the outside shape.',
           '斜面や張り出しの下で透明材が厚くなりすぎる場合に使います。外形を保ちながら下地の境界を表面に近づけます。'))
    coat += diagram(False, tr('Contact with the colour layer','密着　下地との隙間を減らす'),
        tr('Where two paths barely meet, the clear path expands towards the colour layer. Its outer edge stays in place.',
           '透明材と下地が接しにくい所で、透明材の経路を下地側に少し広げます。外側の輪郭を保ったまま隙間を減らします。'))+'</div>'
    coat += '<p><strong>'+tr('Reduce visible infill','透け対策')+'</strong>　'+tr('Adds dense colour behind clear top and bottom surfaces. The clear region uses solid infill. The core can keep a lower density.',
        '透明な上面・底面のすぐ裏に色材を密に入れ、格子を目立ちにくくします。透明部は100％充填のまま、奥の充填率を別に選べます。')+'</p>'
    def pitch_figure(clear_half):
        outer, inner = tr('Clear coat','外側・透明'), tr('Core','内部')
        if clear_half:
            title = tr('Thin clear coat passes','外側の透明だけを半ピッチに')
            caption = tr('Use two clear passes per layer with a single-material core. Keep the core at 0.20 mm.',
                         '内部は単色のまま0.20 mmで積み、透明コートだけ0.10 mmずつ2回に分けます。')
        else:
            title = tr('Fine colour layers inside','内側の混色を薄層に')
            caption = tr('The two colours share one layer. Keep the clear coat at the base pitch.',
                         '中の2色を配合に応じて薄く積み、外側の透明コートは通常のピッチで積みます。')
        svg = f'<svg viewBox="0 0 352 206" role="img" aria-label="{escape(caption)}"><g fill="#24434b" text-anchor="middle" font-size="14" font-weight="650"><text x="100" y="21">{outer}</text><text x="240" y="21">{inner}</text></g>'
        for x, case in [(36, "half" if clear_half else "clear"), (176, "core" if clear_half else "mix")]:
            stage = {"half":[(61,"#9adaee","0.10"),(61,"#9adaee","0.10")],
                     "clear":[(122,"#9adaee","0.20")],"core":[(122,"#f3b584","0.20")],
                     "mix":[(73,"#efac75","0.12"),(49,"#f9cd69","0.08")]}[case]
            y = 35
            for height, colour, label in stage:
                svg += f'<rect x="{x}" y="{y}" rx="7" width="128" height="{height-2}" fill="{colour}"/><text x="{x+64}" y="{y+height/2+4}" fill="#173540" text-anchor="middle" font-size="15" font-weight="600">{label} mm</text>'
                y += height
        svg += '<path d="M18 155V36m-5 7 5-8 5 8M36 174H164m-122-4-6 4 6 4m116 0 6-4-6-4" fill="none" stroke="#1a6169" stroke-width="2"/><g font-size="13" fill="#174d54" text-anchor="middle"><text x="18" y="24">Z</text><text x="100" y="197">'+tr('Depth 0.30 mm','厚み 0.30 mm')+'</text></g></svg>'
        return f'<figure>{svg}<figcaption><strong>{title}</strong>{caption}</figcaption></figure>'
    coat += '<h3>'+tr('Coat thickness and layer height','コートの厚みと積層ピッチを分けて考える')+'</h3><p>'+tr(
        'In <b>Depth &amp; pitch</b>, thickness goes inward from the surface. Layer height is vertical. Both examples use a 0.30 mm coat and a 0.20 mm base layer. The sketches show one layer, with Z enlarged.',
        '「厚みとピッチ」で設定します。厚みは表面から内側に取る深さ、積層ピッチは上下方向の刻みです。下の例はいずれもコート厚0.30 mm、通常ピッチ0.20 mmです。1層分を縦に拡大して示しています。')+'</p>'
    coat += '<div class="twin">'+pitch_figure(False)+pitch_figure(True)+'</div>'
    coat += '<p>'+tr(
        'Leave <b>Use two passes for the clear coat</b> off for the example with a mixed core. Turn it on to halve the coat step even when using a sublayer recipe inside. Both passes follow the same outline. With contact correction on, the slicer can add a little clear material at shallow joins. This does not change the core recipe. Slicing may require more tool changes.',
        '内側だけを薄層混色にする例では「透明コートだけを半ピッチで積む」をオフにします。オンにすると内側の配合設定はそのまま、透明側も同じ輪郭を半分の高さで2回積みます。「密着」をオンにすると、下地との接触が浅い外周だけ透明材の量を補います。材料交換が増える場合があります。')+'</p>'
    coat += '<p class="sub">'+tr(
        'The first layer, layers with bridges in the clear region and steps below the nozzle minimum retain their original pitch. A 0.12 mm layer stays at 0.12 mm when the minimum is 0.08 mm. In Preview, the Z ranges show the sliced model paths across the plate, including the first layer.',
        '初層、透明材にブリッジを含む層、半分にするとノズルの下限を下回る層などは元のピッチを保ちます。例えば下限0.08 mmなら、0.12 mmはそのままです。プレビューのZ表示は初層を含むプレート全体の造形物の経路から集計します。')+'</p>'
    coat += step(3,'For a sublayer mix, set the percentage in <b>Core infill</b>. For a solid colour, open <b>Infill &amp; holes</b>, leave <b>Hollow interior</b> off and use the percentage just below it. Choose <b>Review</b>, then <b>Apply</b> and save the project.',
                 '薄層混色では「内部の充填」で充填率を指定します。単色の下地では「充填・中空」を開き、「内部を中空にする」をオフにして、すぐ下の「内部の充填率」を調整します。「確認」から「適用」を押し、プロジェクトを保存します。')
    coat += step(4,'Slice and open <b>Preview</b>. In the filament view, move the layer slider across a slope. Use <b>Hide coat</b> and <b>Show coat</b> at the same height.',
                 'スライスし「プレビュー」のフィラメント表示へ。層スライダーを斜面に合わせ、同じ高さで「コートを隠す」と「コートを表示」を切り替えます。')
    coat += '<p class="check"><strong>'+first+'</strong> '+tr('The display switch leaves the G-code intact. Thin edges can limit thickness. To judge adhesion, print a small sample using the intended materials.',
        '表示の切り替えで印刷経路は変わりません。細い先端では指定の厚みを確保できない場合があります。剥がれにくさは同じ材料の小さな試験片で確認してください。')+'</p>'
    body = block('coat13',tr('01  /  STRUCTURE','01　/　構造'),tr('Add a clear coat over colour','混色の上に透明コートを重ねる'),coat)
    mix = '<p class="path">Mix Lab → '+tr('Paint palette','ペイント用パレット')+' → Model Studio → '+tr('Paint','色塗り')+'</p>'
    mix += step(1,'Open a plain STL. In Mix Lab, choose the colours you want from <b>Paint palette</b> and click <b>Copy palette</b>.',
                '単色のSTLを開きます。Mix Labの「ペイント用パレット」で使いたい色を選び、「パレットをコピー」を押します。')
    mix += step(2,'Select the model in Snorca CM. In <b>Paint</b>, choose <b>Paste from Mix Lab</b>. Check each physical filament. If copying is unavailable, use <b>Save palette</b> in Mix Lab and <b>Import palette…</b> in Snorca CM.',
                'Snorca CMでモデルを選び、「色塗り」から「Mix Labから貼り付け」へ。実機の材料と順番を確認します。コピーできない場合はMix Labで「パレットを保存」し、本体の「パレットを読み込む…」を使います。')
    mix += step(3,'Start painting. Pick a colour, then use <b>Fill</b> for a region bounded by a crease or <b>Horizontal line</b> to keep a boundary level. Importing a palette alone leaves the original surfaces intact.',
                '「色塗りを開始」で色を選び、折り目で囲まれた面は「塗りつぶし」、高さをそろえる境界は「水平ライン」で塗ります。パレットを読み込んだ段階では元の面の色は変わりません。')
    mix += '<p class="sub">'+tr('To compare a mix, save the 3MF and the corresponding G-code from the same slice. Mix Lab can compare the design with the generated paths. Re-slice after changing a recipe. Predicted colour is an estimate.',
            '配合を検討するときは、同じ状態の3MFとスライスしたG-codeを一緒に保存します。Mix Labで設計と出力経路を照らし合わせ、配合変更後は再スライスしてください。予測色は仕上がりの目安です。')+'</p>'
    body += block('palette13','02  /  MIX LAB',tr('Paint a plain model with saved colours','単色のモデルにパレットの色を使う'),mix)
    detail = '<p><strong>'+tr('For panel lines near a small edge','細い縁の墨入れ')+'</strong>　'+tr(
        'Open the panel line tools in Paint and preview the lines. Use <b>Auto-pick sides</b> to compare the space on both sides of each groove. To taper just one end, use <b>Adjust one line</b>. Check the sliced line before printing.',
        '色塗りから墨入れを開き、線をプレビューします。「塗る側を自動選択」で溝の両側を比較し、線が収まりやすい側に寄せられます。先だけ細くするには「1本ずつ幅・塗る側を調整」を使い、スライス後に線の残り方を確認します。')+'</p>'
    detail += '<p><strong>'+tr('For an existing layered part','コート済みの部品')+'</strong>　'+tr(
        'When <b>Paint under the coat</b> is offered, use it to change a patch of colour. Use <b>Edit panel lines</b> to change line widths.',
        '「コートの下を塗る」が表示されたら、面の色の変更にはそのボタンを、線幅の変更には「墨入れを編集」を使います。')+'</p>'
    detail += '<p><strong>'+tr('For threads between features','離れた部分の間に糸が残るとき')+'</strong>　'+tr(
        'Open <b>Stringing</b> by the filament list. Compare the proposed changes for each material. Choose <b>Auto by material</b> for supported PLA and ABS profiles or <b>Motion only</b> to retain your temperature settings. Re-slice to check the result.',
        'フィラメント一覧の「糸引き対策」で材料ごとの変更案を確認します。対応するPLA・ABSには「材料に合わせて自動」、調整した温度を保ちたい場合は「動作のみ（温度を維持）」を選んで再スライスします。')+'</p>'
    body += block('detail13',tr('03  /  DETAILS','03　/　細部の調整'),tr('Keep fine details clean','細部をきれいに仕上げる'),detail)
    ref = tr('Illustrated reference from v1.2 and earlier. Some labels and layouts have changed in v1.3.',
             'この先はv1.2以前の画面を使った基本操作です。v1.3で名称や配置が変わった項目があります。')
    header = f'<div class="badge">{badge}</div><h1>Snorca CM v1.3 — {title}</h1><p class="lead">{intro}</p></header>'
    return header,links,f'<div class="v13">{body}<p class="sub">{ref}</p></div>'


def extend(folder):
    entry = folder/'index.html'
    if entry.is_file():
        page_text = entry.read_text(encoding='utf8')
        entry.write_bytes(page_text.replace('Snorca CM v1.2 Guide','Snorca CM v1.3 Guide').encode('utf8'))
    for lang in ('ja','en'):
        page = folder / f'index-{lang}.html'
        source = page.read_text(encoding='utf8')
        assert source.count('Snorca CM v1.2') >= 2
        assert source.count('</nav>') == 1 and 'id="coat13"' not in source
        header, links, body = new_pages(lang)
        nav = source.index('>',source.index('<nav '))+1
        content = source[:source.index('<div class="badge">')]+header+source[source.index('</header>')+9:nav]+'\n'+links+source[nav:]
        content = content.replace('</head>', '<style>'+STYLE+'</style></head>', 1)
        content = content.replace('Snorca CM v1.2', 'Snorca CM v1.3', 1).replace('</nav>', '</nav>\n'+body)
        assert content.count('<main>') == 1 and content.count('</header>') == 1
        page.write_bytes(content.encode('utf8'))


if __name__ == '__main__':
    extend(Path(sys.argv[1]))