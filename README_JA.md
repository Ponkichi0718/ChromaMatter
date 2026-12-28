<a id="snorca-cm-v13"></a>

# Snorca CM v1.3 + Mix Lab 1.11.0

[English](README.md) · **[v1.3 正式版を入手](https://chromamatter.app/download#v13)** · [リリースノート](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/snorca-cm-v1.3) · [マニュアルと動画](https://chromamatter.app/manual#guides) · [7分の紹介動画・英語](https://chromamatter.app/manual#tour)

塗り分け、カット、スライスをひとつのアプリで。[作例「Aster」](https://chromamatter.app/v13/learn/JA/Aster.html)では、3本のフィラメントから8色を作ります。3MFと、そのモデルをスライスしたG-codeをMix Labで開き、薄層と通常混色を比べて、再スライス後の経路と予測色を確認できます。

<a href="https://chromamatter.app/manual#tour"><img src="https://chromamatter.app/media/snorca/Snorca-CM-v1.3-Release-Tour-EN.jpg" width="520" alt="英語版の7分紹介動画を見る。3本から8色を作るAsterの積層。" /></a>

## Snorca CM v1.3 をインストール

Snapmaker Orca 2.4.2をもとにした正式版です。全OSにMix Lab 1.11.0を同梱しています。旧版は別のフォルダーに残し、プロジェクトはコピーを開いてください。

| 対応環境 | ダウンロード | 起動方法 |
| --- | --- | --- |
| Windows x64 | [ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-Windows-x64.zip) | すべて展開し、フォルダー内の `Snorca CM.exe` を開きます。 |
| macOS・Apple Silicon | [ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-macos-arm64-app.zip) | Macで `Snorca CM.app` を展開します。macOS 15で確認しています。 |
| Linux x86_64 | [tar.gz](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-Linux-x86_64.tar.gz) | 権限とリンクを保って展開し、`./Start-Snorca-CM.sh` を実行します。Ubuntu 22.04で確認しています。 |

**Mac版について**　アドホック署名のみです。Developer ID署名とAppleの公証がないため、起動を制限される場合があります。保存後の終了時に1回、異常終了がありました。その後の17回は正常でしたが、原因は未特定です。終了前に保存してください。

[ブラウザー用の単体版 Mix Lab](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Mix-Lab-1.11.0-20261227.zip) · [3 OSの対応ソースとビルド手順](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-source.zip) · [SHA-256](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/SHA256SUMS.txt)

## 目的から探す

各章に短い操作動画と、1手順ずつ読める画面解説があります。日本語版は日本語画面、英語版は英語画面で、作例がある章では同じファイルを使って試せます。

**[日本語の操作ガイド](https://chromamatter.app/v13/learn/JA/index.html)** · [PDF全132ページ](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-1.3-Guide-JA.pdf) · [操作事典72項目](https://chromamatter.app/v13/learn/JA/Tools.html) · [作例一覧](https://chromamatter.app/v13/learn/JA/Projects.html) · [English guide](https://chromamatter.app/v13/learn/EN/index.html)

<details>
<summary>操作動画12本を章ごとに見る</summary>

| 章 | 動画 | 再生時間 |
| --- | --- | --- |
| 00 | [GLBの色を読み込む](https://chromamatter.app/v13/learn/JA/index.html#00) | 1:21 |
| 01 | [まとめて最適化](https://chromamatter.app/v13/learn/JA/index.html#01) | 1:36 |
| 02 | [粒と短い外壁](https://chromamatter.app/v13/learn/JA/index.html#02) | 1:06 |
| 03 | [配合を次の作品へ](https://chromamatter.app/v13/learn/JA/index.html#03) | 1:18 |
| 04 | [透明コートと下地の密着](https://chromamatter.app/v13/learn/JA/index.html#04) | 1:05 |
| 05 | [芯と外側の積層ピッチ](https://chromamatter.app/v13/learn/JA/index.html#05) | 0:59 |
| 06 | [六角タワーの仕組み](https://chromamatter.app/v13/learn/JA/index.html#06) | 1:04 |
| 07 | [移動と交換後の糸引き](https://chromamatter.app/v13/learn/JA/index.html#07) | 1:04 |
| 08 | [沿わせて分けるカット](https://chromamatter.app/v13/learn/JA/index.html#08) | 1:57 |
| 09 | [曲面と塗り残しを直す](https://chromamatter.app/v13/learn/JA/index.html#09) | 1:29 |
| 10 | [溝ごとに墨の太さを変える](https://chromamatter.app/v13/learn/JA/index.html#10) | 1:22 |
| 11 | [実物に合わせて予測を育てる](https://chromamatter.app/v13/learn/JA/index.html#11) | 1:35 |

</details>

[日英の教材一式](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-Lessons-JA-EN.zip) · [Asterの最適化比較](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-Aster-JA-EN.zip) · [透明コートのガイド](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-Coat-Guide-JA-EN.zip)

日英の教材一式には、両言語のマニュアル、字幕付き動画24本、作例が入っています。ZIPをすべて展開し、`START_HERE.html` を開くとオフラインでも利用できます。

### 主な変更点

- **Mix Lab**　薄層と通常混色を選んでまとめて最適化できます。モデル全体への通常混色では、初層を保ち、2層目以降を0.10 mmに設定します。配合や短い外壁の調整案を確認してから反映できます。
- **透明コート**　厚みと積層ピッチを別々に設定し、斜面や張り出しでの均一性と下地への密着を改善しました。プレビューでコートを隠すと下地の色を確認できます。
- **ペイントとカット**　曲面への回り込み、塗り残しの窓選択、墨入れ幅の部分調整、折り目や色の境界に沿ったカットができます。
- **六角タワー**　隣り合うセルで壁を共用し、指定したプライム量を保ちながら省スペース化を図ります。移動中とツール交換後の糸引き対策も、作例で確認できます。

[v1.2からの変更](https://chromamatter.app/v13/learn/JA/Tools.html#Compare) · [βからの変更](https://chromamatter.app/v13/learn/JA/Tools.html#FromBeta) · [突出だけを変えた6個の実験](https://chromamatter.app/v13/outset/index.html#ja)

作例はご自身のプリンターと材料の順序に合わせて再スライスし、経路・サポート・温度を確認してください。予測色と時間は目安です。密着やはめ合いは試し刷りで確認してください。

<a id="snorca-cm-v13-beta"></a>

[旧v1.3β](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/snorca-cm-v1.3-beta) · [βの動画](https://chromamatter.app/manual#beta-guides) · [旧v1.2](#sorca-cm-v12をダウンロード)

---

<a id="sorca-cm-v12"></a>

## Snorca CM v1.2 · 旧版

**配色・色編集・混色・スライスをSnapmaker Orcaの中で。**

[English](README.md) · **[ダウンロード](https://chromamatter.app/download#orca-trial)** · **[マニュアル](docs/sonca-cm/README.md)** · [公式サイト](https://chromamatter.app/) · [作例・動画](#作例動画)

**Sorca CM v1.2 は Snorca CM v1.2 に改名しました。** 改称時の変更は名称のみです。機能とファイル形式は同じで、これまでの3MFプロジェクト・材料ライブラリ・配合レシピを引き続き使えます。

<a href="https://www.reddit.com/r/snapmaker/comments/1ya3i7e/sorca_cm_v12_is_out_colour_editing_cutting_and/"><img src="publication/images/snorca-cm-v12-introduction.png" width="320" alt="紹介動画の冒頭に映るModel Studioの画面" /><br /><strong>Snorca CM v1.2の紹介動画をRedditで見る ↗</strong></a>

外部3MFのU1向け読み込み、Model Studioでの色編集、色や平面を使ったパーツ分割を紹介します。

ChromaMatterはプロジェクト名、Snorca CMはアプリ名です。色処理の単体アプリとして始まったChromaMatterの機能をSnapmaker Orcaへ統合し、Orca with CMを経て、現在はSnorca CMとして開発しています。v1.2はSnapmaker Orca 2.4.0を基にした非公式版です。

<a id="sorca-cm-v12をダウンロード"></a>

## Snorca CM v1.2をダウンロード

下の表から、お使いのOSに合うアプリを選んでください。[Snorca CM v1.2のリリースノート](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2)。

以前のプロジェクト向けに、[v1.1開発版](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1)も公開しています。

**v1.2の検証範囲**

- 改名後のWindows・macOS・Linux各版で、従来の3MFを5件保存して開き直しました。試験片のG-codeでは薄層の指定138件すべてが一致しました。
- Windowsでは従来の材料ライブラリの読み込みと保存済みレシピの適用も確認しました。改名前のv1.2では、実画面でFull Spectrum、名前付き材料セット、GLBの読み込みから3MFの保存までを確認しています。
- Linuxの画面には新しいアプリ名、Snapmaker U1、4本のABSが表示されました。macOSではApple Silicon版の動作、アプリ名とad-hoc署名を確認しました。メイン画面のタイトルと「このアプリについて」の表示は目視未確認です。
- **全OSの実印刷・ダボ嵌合は未検証です。**

原本と旧版を残し、アーカイブ全体を新しいフォルダーへ展開してください。印刷前にスライス結果を確認してください。

[旧単体版ChromaMatter v0.9の配布物・対応ソース・チェックサム](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/v0.9)

### お使いのOSのアプリを選んでください

| Windows | macOS | Linux |
| --- | --- | --- |
| **[ZIPをダウンロード](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-Windows-x64.zip)** | **[アプリZIPをダウンロード](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-macos-arm64-app.zip)** | **[tar.gzをダウンロード](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-Linux-x86_64.tar.gz)** |
| Windows x64 | Apple Silicon・macOS 15以降 | Ubuntu 22.04・x86_64 |
| `Snorca CM.exe` | `Snorca CM.app` | `Start-Snorca-CM.sh` |

[更新内容・チェックサム](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2) · [対応ソース](#対応ソース) · [過去版](https://chromamatter.app/download#previous-versions)

アーカイブ全体を新しいフォルダへ展開してください。**Mac版はad-hoc署名のみで、Apple公証はありません。Intel Macは非対応です。** Linuxにはリリースノート記載の依存ライブラリが必要です。開発版のため、原本を残し、印刷前にスライス結果を確認してください。

## v1.2で加わった機能

- **Model Studio**で色塗り、カット、層の設定、材料の選択をひとつの画面で進められます。
- **Full Spectrum**では4本のフィラメントで最大64色のパレットを作れます。赤・黄・青・白のABSセットにはKexcelledとeSUNの材料を使用。選んだ4本に名前を付けて保存し、別のモデルでも呼び出せます。
- **材料ライブラリ**では一覧でTDと手持ちを編集し、材料をスロットに装填できます。ABSを装填するとスライサーにも対応するABSプリセットが反映されます。ライブラリ全体の保存と、マージ・上書きを選んでの読込もできます。

「面全体」で塗りつぶすと、範囲内に描いた模様も塗り替わります。必要に応じて「元に戻す」で戻せます。


## 作例・動画

写真をクリックすると、印刷条件や仕上がりを紹介するRedditの動画が開きます。

<table>
  <tr>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1ybuj73/printing_with_rybw_abs_results_and_workflow_in/"><img src="publication/images/rybw-cmyk-comparison.png" width="320" alt="半透明CMYKとRYBW ABSで印刷した青髪のフィギュアを並べた写真" /><br /><strong>半透明CMYKとRYBW ABSの比較</strong></a><br />青髪のフィギュアを同じ形状で印刷。髪の色の移り変わりは、この作例では半透明CMYKの方が滑らかでした。</td>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1y7mzi9/abs_color_mixing_with_rybw_on_a_snapmaker_u1/"><img src="publication/images/rybw-abs-skin-tone.jpg" width="320" alt="手に持った緑髪のゾロの胸像" /><br /><strong>RYBWで印刷したゾロの肌色</strong></a><br />ゾロの胸像の肌は赤5％・黄20％・白75％。薄層の積み順と外壁の突出量を動画で確認できます。</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1xy9onr/clear_abs_colored_abs_silk_abs/"><img src="publication/images/clear-abs-shell.png" width="320" alt="透明外皮の比較用に印刷したグレーABSの試験片" /><br /><strong>透明ABSの外皮で変わる質感</strong></a><br />グレーABSのみ、透明ABSの外皮0.3 mmを付けたもの、さらに表面処理したものの3点を比較します。</td>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1xxjksr/godzilla_mangastyle_vegeta_and_a_preview_of_sorca/"><img src="publication/images/godzilla-dorsal-plates.jpg" width="320" alt="黒いゴジラの背中に並ぶ青い背びれの実物写真" /><br /><strong>ゴジラの背びれと漫画風ベジータ</strong></a><br />色で切り離した背びれを青系のFull Spectrumで配色。ベジータは光源を指定し、白から黒の4階調で印刷しました。</td>
  </tr>
</table>

### 操作と実験の動画

- [Snorca CM v1.2の紹介動画](https://www.reddit.com/r/snapmaker/comments/1ya3i7e/sorca_cm_v12_is_out_colour_editing_cutting_and/) — U1用のモデルを読み込み、色を編集して部品を切り分ける流れ。
- [色でカットするベジータと中空の卵](https://www.reddit.com/r/snapmaker/comments/1xmuf2g/sorca_cm_v11_is_out_colorbased_cutting_and_a/) — 動画はフラットカラーでの切断と透明外皮の卵を紹介。投稿本文では切断位置をFull Spectrumに引き継ぐ方法にも触れています。
- [ベジータを一から塗り分ける](https://www.reddit.com/r/snapmaker/comments/1xgvi0u/sorca_cm_v11_preview_painting_tool_improvements/) — 塗りつぶし、曲線で囲む操作、ブラシでの仕上げ。
- [v1.0の機能紹介](https://www.reddit.com/r/snapmaker/comments/1xe84lt/sorca_cm_v10_a_feature_overview_and_user_manual/)

<details>
<summary>以前の作例と操作動画を見る</summary>

<table>
  <tr>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1wsehu7/tanjiro_and_a_few_of_my_earlier_prints/"><img src="publication/images/print-collection.jpg" width="280" alt="炭治郎やメカなど、カラー印刷したフィギュアの作例集" /></a><br /><strong>カラー印刷の作例</strong><br />Full SpectrumとCore/Shellの試み。<br /><a href="https://www.reddit.com/r/snapmaker/comments/1wsehu7/tanjiro_and_a_few_of_my_earlier_prints/">炭治郎と過去のプリント ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1ww6efo/a_pumpkin_with_layered_walls_clear_yellow_magenta/"><img src="publication/images/clear-coated-pumpkin.jpg" width="280" alt="透明コートのかぼちゃ試作品" /></a><br /><strong>4層のかぼちゃ</strong><br />透明→黄→マゼンタ→黒。<br /><a href="https://www.reddit.com/r/snapmaker/comments/1ww6efo/a_pumpkin_with_layered_walls_clear_yellow_magenta/">層構造の実験 ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1xasrxa/an_innovation_fund_thankyou_and_a_zinogremonster/"><img src="publication/images/zinogre-rybw.png" width="280" alt="赤・金・青のSilk PLAと白で印刷したジンオウガ" /></a><br /><strong>Silk PLAでRYBW</strong><br />赤・金・青のSilk PLA＋白で配色。<br /><a href="https://www.reddit.com/r/snapmaker/comments/1xasrxa/an_innovation_fund_thankyou_and_a_zinogremonster/">ジンオウガの実験 ↗</a></td>
  </tr>
</table>

### 操作を動画で見る

<table>
  <tr>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1x4lkq4/orca_with_cm_flat_color_painting_and_cutting/"><img src="publication/images/painting-cutting-demo.png" width="240" alt="dev3 R8の色編集とカット機能の紹介画面" /><br /><strong>ペイント・カット</strong><br />旧dev3 R8の機能紹介 ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1whzk5l/cmy_coreshell_experiment_on_the_u1_using_a_black/"><img src="publication/images/cmy-core-shell-demo.png" width="240" alt="メカモデルにCMYと黒コアの陰影を使う実験画面" /><br /><strong>CMY＋Core/Shell</strong><br />黒コアによる陰影 ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1wk7kab/a_little_coreshell_experiment_color_inside_a/"><img src="publication/images/clear-shell-demo.png" width="240" alt="透明シェルの内側に色を配置した縞模様の試験片" /><br /><strong>透明シェル＋色</strong><br />小さな材料実験 ↗</a></td>
  </tr>
</table>

</details>

[Redditの新着投稿](https://www.reddit.com/user/Significant_Town_819/submitted/?sort=new) · [公式サイトの作例一覧](https://chromamatter.app/#demos)

## 旧v1.1の画像付きマニュアル — 日本語・英語

**[日本語で読む](https://chromamatter.app/manual/guide/manual-ja.html)** · **[Read in English](https://chromamatter.app/manual/guide/manual-en.html)**

オフライン保存：**[日本語ZIP](https://chromamatter.app/manual/download/Sorca-CM-v1.1-Manual-JA.zip)** · **[English ZIP](https://chromamatter.app/manual/download/Sorca-CM-v1.1-Manual-EN.zip)**

**2026-11-05更新・Sorca CM v1.1対応。** [9カテゴリ](docs/sonca-cm/README.md)から機能を選び、実画面と短い **ボタン → 結果** で確認できます。v1.1のカット・ふた・ダボ、面全体の塗りつぶし、折り目スライダー、層の操作を反映。英語版は英語UIです。

言語別ZIPを展開し、`index.html` を開くとオフラインで読めます。旧UIの作例や未確認結果は本文で区別しています。今回の更新は新たな実印刷・光学検証を示すものではありません。

## できること

| 作業 | 機能 |
| --- | --- |
| **モデルを読み込み、配色する** | 色付きGLB・頂点カラーOBJ、Flat Color・Full Spectrum・CMY。製品や色見本から4本を指定し、RYBWテンプレートも使えます。 |
| **色・陰影を修正する** | 2D／3Dブラシ、塗りつぶし、範囲内の色置き換え、上塗りの許可・拒否、形状ライン塗り、陰影・漫画調フィルター。 |
| **材料を選ぶ** | フィラメントライブラリ、分かる範囲でのHEX・TD表示、色差とTOP3候補。Flat Colorは最大16色で塗り分け・分割を検討できます。 |
| **材料を層に配置する** | Core/Shellと最大4層の構造。同じ層に複数材料を入れ、モデルの色に合わせて混色します。 |
| **分割・組み立てを準備する** | 色を保つ平面カット、位置・角度調整、保護ブラシ、ダボ、ブリッジ。 |
| **混色3MFをU1へ持ち込む** | 対応するBambu固定配合3MFを、プレート分け・塗り分け・配合を保って変換。CMで保存したプロジェクトは通常の設定復元で開きます。 |

以前の版の機能と実験項目は、[v1.1のリリースノート](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1)で確認できます。

U1で使う実フィラメントは、**1プレートにつき4本まで**です。パレット候補や混色の数が増えても、装填本数は増えません。多すぎる材料は調整が必要で、自動で4色のパーツへまとめる機能ではありません。

<details>
<summary><strong>導入・互換性・検証範囲</strong></summary>

- **バージョン：** Snorca CM v1.2はSnapmaker Orca 2.4.0がベースです。About・ファイル情報にはこのベース版が表示される場合があります。
- 原本を残し、新しいフォルダへ展開して別名保存してください。既存CM版と設定先を共有する場合があります。設定をバックアップし、切り替え前に他のCM版を閉じてください。
- WindowsのWeb機能にはMicrosoft Edge WebView2 Runtimeが必要です。LinuxはUbuntu 22.04／glibc 2.35向けで、GTK・WebKit・GStreamer・OpenGL等が必要です。AppImageではありません。
- OS別の検証範囲とチェックサムは[v1.2のリリースノート](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2)に記載しています。この配布版での実印刷とダボの嵌合は未検証です。
- 表示色やTDによる推定は、光学的に校正された印刷色ではありません。カットや保護は形状を扱い、部位の意味を理解する機能ではないため、複雑なモデルでは失敗する場合があります。
- CM専用設定には互換性のあるCM版が必要です。純正Orcaや過去版で同じ結果になるとは限りません。

</details>

## Snapmaker U1 Innovation Fund 受賞

**Ponkichi0718** の **ChromaMatter -AI Model Print Studio** が、**Snapmaker U1 Innovation Fund 第1期（2026年）**の最終結果で **第3賞（賞金1,500米ドル）**を受賞しました。

[公式結果](https://www.snapmaker.com/innovation-fund) · [公式フォーラムの発表](https://forum.snapmaker.com/t/built-by-makers-meet-the-20-snapmaker-u1-innovation-fund-winners/43667/1)

応募時は独立アプリでしたが、現在は **Snorca CM** として開発を続けています。受賞は応募したプロジェクトに対するもので、現在の開発版の検証完了や動作保証を意味するものではありません。

## 対応ソース

[Snorca CM v1.3の対応ソース、追加資源、ビルド手順](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3/Snorca-CM-v1.3-source.zip)

タグの自動生成アーカイブはMac版のビルド時点の内容です。3 OS分の対応ソースは上記の添付ZIPをお使いください。

[旧v1.2の3 OS共通ソースtar.gz](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-source.tar.gz)

Orca版には、**各リリースに対応するソース**を使ってください。リポジトリ内の旧単体版ソース・バージョン記録は履歴として保持しています。ビルド情報は[v1.2リリース](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2)から参照できます。旧[v1.1](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1)・[v1.0](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.0)・[20261022-r2](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-r2-20261022)・[dev3-R8](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/cm-orca-dev3-r8-20261013)と[その他のリリース](https://github.com/Ponkichi0718/ChromaMatter/releases)も引き続き利用できます。

[ライセンス](LICENSE) · [第三者ライセンス](licenses/) · [セキュリティ](SECURITY.md)

