<a id="snorca-cm-v13-beta"></a>

# Snorca CM v1.3β + Mix Lab 1.10.1

[日本語](README_JA.md) · **[Download the beta](https://chromamatter.app/download#beta)** · [GitHub release](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/snorca-cm-v1.3-beta) · [Video guides](https://chromamatter.app/manual#guides) · [Stable v1.2](#download-sorca-cm-v12)

**Paint just the scarf, split a part along its colour boundary and check the fit.** Start with the [four-colour practice model](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Pico-Practice.zip) and [watch the controls in action](https://chromamatter.app/v13/cm/en/index.html#mode=0&t=0).

**Carry a colour from one print to the next.** Open a 3MF and its matching G-code in [Mix Lab](https://chromamatter.app/v13/mix/en/index.html#mode=0&t=0). Adjust the blend and wall outset, check predicted colours against the toolpaths, then save a fixed-cycle blend as a `.mix-recipe.json` file. [Compare six prints made with one recipe](https://chromamatter.app/v13/outset/index.html#en).

| Windows x64 | macOS 15+ · Apple Silicon | Linux x86_64 | Browser only |
| --- | --- | --- | --- |
| [Windows ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Snorca-CM-v1.3-beta-Windows-x64.zip) | [Mac app ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Snorca-CM-v1.3-beta-macos-arm64-app.zip) | [Linux tar.gz](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Snorca-CM-v1.3-beta-Linux-x86_64.tar.gz) | [Mix Lab ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Mix-Lab-1.10.1-20261218.zip) |

Snorca CM v1.3β is based on Snapmaker Orca 2.4.2. All three desktop builds include Mix Lab. Keep v1.2 separate and try the beta with copies of your projects. The Mac build is ad hoc signed and has no Apple notarization. Testing of these packages covered re-slicing on all three systems, with macOS checked in CI. Live printer operation remains unverified.

[Complete v1.3β source and build instructions](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/Snorca-CM-v1.3-beta-source.zip) · [SHA-256](https://github.com/Ponkichi0718/ChromaMatter/releases/download/snorca-cm-v1.3-beta/SHA256SUMS.txt) · [Prints and demos](#prints--demos)

---

<a id="sorca-cm-v12"></a>

## Snorca CM v1.2 · Stable

**Colour editing, mixing and slicing inside Snapmaker Orca.**

[日本語](README_JA.md) · **[Download](https://chromamatter.app/download#orca-trial)** · **[Manual](docs/sonca-cm/README.md)** · [Website](https://chromamatter.app/) · [Prints & demos](#prints--demos)

**Sorca CM v1.2 is now Snorca CM v1.2.** Only the name has changed. The features and file formats are the same. Existing 3MF projects, material libraries and recipes still work.

<a href="https://www.reddit.com/r/snapmaker/comments/1ya3i7e/sorca_cm_v12_is_out_colour_editing_cutting_and/"><img src="publication/images/snorca-cm-v12-introduction.png" width="320" alt="Model Studio at the start of the v1.2 introduction" /><br /><strong>Watch the Snorca CM v1.2 introduction on Reddit ↗</strong></a>

See how to import an external 3MF for the U1, edit colours in Model Studio and split a model by colour or with cutting planes.

ChromaMatter is the project name; Snorca CM is the application. ChromaMatter began as a standalone colour-processing app. Its workflows were integrated into Snapmaker Orca as Orca with CM, and development now continues as Snorca CM. Snorca CM v1.2 is an independent build based on Snapmaker Orca 2.4.0.

<a id="download-sorca-cm-v12"></a>

## Download Snorca CM v1.2

Choose the application package for your operating system below. [Snorca CM v1.2 release notes](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2).

The [v1.1 pre-release](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1) is also available for earlier projects.

**v1.2 verification**

- Each renamed build saved and reopened five existing 3MF projects and reproduced all 138 thin-sublayer markers in the G-code for the test coupon.
- Windows also loaded an existing material library and applied a saved recipe. The earlier v1.2 Windows GUI checks covered Full Spectrum, named filament sets and GLB import through saving a 3MF.
- On Linux, the application window showed the new name, the Snapmaker U1 and four ABS filaments. On macOS, the Apple Silicon app, bundle name and ad-hoc signature were verified. Its main-window title and About dialog have yet to be checked visually.
- **Physical printing and connector fit remain unverified on every platform.**

Keep original projects and older versions, and extract the complete archive into a new folder. Inspect the sliced result before printing.

[Legacy standalone ChromaMatter v0.9: application packages, corresponding source and checksums](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/v0.9)

### Choose the application package for your OS

| Windows | macOS | Linux |
| --- | --- | --- |
| **[Download ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-Windows-x64.zip)** | **[Download app ZIP](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-macos-arm64-app.zip)** | **[Download tar.gz](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-Linux-x86_64.tar.gz)** |
| Windows x64 | Apple Silicon · macOS 15+ | Ubuntu 22.04 · x86_64 |
| `Snorca CM.exe` | `Snorca CM.app` | `Start-Snorca-CM.sh` |

[Release notes & checksums](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2) · [Corresponding source](#source) · [Previous versions](https://chromamatter.app/download#previous-versions)

Extract the complete archive into a new folder. **Mac is ad-hoc signed, without Apple notarization; Intel Macs are not supported.** Linux needs the system libraries listed in the release notes. This is a development release; keep original projects and check the sliced result.

## New in v1.2

- **Model Studio** brings painting, cutting, material layers and filament selection into one workspace.
- **Full Spectrum** builds a palette of up to 64 colours using four filaments. The red, yellow, blue and white ABS set uses Kexcelled and eSUN filaments. Save a four-filament selection under a name and load it for your next model.
- **Filament library** lets you edit TD and ownership in the list and load a filament into a slot. Loading ABS also selects a matching ABS slicer preset. Export your library and choose merge or overwrite when importing it.

Whole-surface fill also repaints intentional patterns within the selected area. Use Undo to restore them.


## Prints & demos

Select a photo to watch the print comparison and see the settings on Reddit.

<table>
  <tr>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1ybuj73/printing_with_rybw_abs_results_and_workflow_in/"><img src="publication/images/rybw-cmyk-comparison.png" width="320" alt="Side-by-side photos of the blue-haired figure printed in CMYK and ABS" /><br /><strong>Translucent CMYK and RYBW ABS</strong></a><br />Two prints of the same blue-haired figure. The hair gradient was smoother in the CMYK print.</td>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1y7mzi9/abs_color_mixing_with_rybw_on_a_snapmaker_u1/"><img src="publication/images/rybw-abs-skin-tone.jpg" width="320" alt="Hand holding a printed Zoro bust with green hair" /><br /><strong>Skin tones on a Zoro bust printed in RYBW</strong></a><br />The skin on this Zoro bust uses 5% red, 20% yellow and 75% white. The video shows the layer order and wall offset.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1xy9onr/clear_abs_colored_abs_silk_abs/"><img src="publication/images/clear-abs-shell.png" width="320" alt="Grey ABS sample held beside other samples from the clear-shell test" /><br /><strong>What a clear ABS shell changes</strong></a><br />Compare grey ABS alone, a 0.3 mm clear shell, and the same shell after surface finishing.</td>
    <td width="50%" valign="top"><a href="https://www.reddit.com/r/snapmaker/comments/1xxjksr/godzilla_mangastyle_vegeta_and_a_preview_of_sorca/"><img src="publication/images/godzilla-dorsal-plates.jpg" width="320" alt="Blue translucent-looking dorsal plates on the dark printed Godzilla figure" /><br /><strong>Godzilla’s dorsal plates and manga-style Vegeta</strong></a><br />Cutting by colour separated the dorsal plates for a blue Full Spectrum mix. Vegeta uses four shades from white to black.</td>
  </tr>
</table>

### Workflow videos

- [Snorca CM v1.2 introduction](https://www.reddit.com/r/snapmaker/comments/1ya3i7e/sorca_cm_v12_is_out_colour_editing_cutting_and/) — See how to import, recolour and cut a U1 project.
- [Colour-based cuts and a hollow egg](https://www.reddit.com/r/snapmaker/comments/1xmuf2g/sorca_cm_v11_is_out_colorbased_cutting_and_a/) — See the Flat Color cut and the clear-shell egg. The post explains how to reuse the cut positions for Full Spectrum.
- [Painting Vegeta from scratch](https://www.reddit.com/r/snapmaker/comments/1xgvi0u/sorca_cm_v11_preview_painting_tool_improvements/) — Fill, curved boundaries and brush touch-ups.
- [v1.0 feature tour](https://www.reddit.com/r/snapmaker/comments/1xe84lt/sorca_cm_v10_a_feature_overview_and_user_manual/)

<details>
<summary>Earlier prints and tool demos</summary>

<table>
  <tr>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1wsehu7/tanjiro_and_a_few_of_my_earlier_prints/"><img src="publication/images/print-collection.jpg" width="280" alt="A collection of physical colour prints, including Tanjiro and a mech bust" /></a><br /><strong>Colour prints</strong><br />Full Spectrum and Core/Shell experiments.<br /><a href="https://www.reddit.com/r/snapmaker/comments/1wsehu7/tanjiro_and_a_few_of_my_earlier_prints/">Tanjiro &amp; earlier prints ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1ww6efo/a_pumpkin_with_layered_walls_clear_yellow_magenta/"><img src="publication/images/clear-coated-pumpkin.jpg" width="280" alt="A clear-coated pumpkin on the printer bed" /></a><br /><strong>Layered pumpkin</strong><br />Clear → yellow → magenta → black.<br /><a href="https://www.reddit.com/r/snapmaker/comments/1ww6efo/a_pumpkin_with_layered_walls_clear_yellow_magenta/">Four-layer experiment ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1xasrxa/an_innovation_fund_thankyou_and_a_zinogremonster/"><img src="publication/images/zinogre-rybw.png" width="280" alt="A Zinogre print using red, gold and blue silk PLA plus white" /></a><br /><strong>RYBW with silk PLA</strong><br />Red, gold and blue silk PLA + white.<br /><a href="https://www.reddit.com/r/snapmaker/comments/1xasrxa/an_innovation_fund_thankyou_and_a_zinogremonster/">Zinogre experiment ↗</a></td>
  </tr>
</table>

### Watch the workflow

<table>
  <tr>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1x4lkq4/orca_with_cm_flat_color_painting_and_cutting/"><img src="publication/images/painting-cutting-demo.png" width="240" alt="The dev3 R8 painting and cutting feature overview" /><br /><strong>Paint &amp; cut</strong><br />dev3 R8 overview ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1whzk5l/cmy_coreshell_experiment_on_the_u1_using_a_black/"><img src="publication/images/cmy-core-shell-demo.png" width="240" alt="A CMY mech model with black Core/Shell shading" /><br /><strong>CMY + Core/Shell</strong><br />Black-core shading ↗</a></td>
    <td width="33%" valign="top" align="center"><a href="https://www.reddit.com/r/snapmaker/comments/1wk7kab/a_little_coreshell_experiment_color_inside_a/"><img src="publication/images/clear-shell-demo.png" width="240" alt="A striped colour sample inside a clear shell" /><br /><strong>Clear shell + colour</strong><br />A small material experiment ↗</a></td>
  </tr>
</table>

</details>

[Latest posts on Reddit](https://www.reddit.com/user/Significant_Town_819/submitted/?sort=new) · [Website gallery](https://chromamatter.app/#demos)

## Illustrated manual — Japanese / English

**[Read in English](https://chromamatter.app/manual/guide/manual-en.html)** · **[日本語で読む](https://chromamatter.app/manual/guide/manual-ja.html)**

Offline download: **[English ZIP](https://chromamatter.app/manual/download/Sorca-CM-v1.1-Manual-EN.zip)** · **[日本語ZIP](https://chromamatter.app/manual/download/Sorca-CM-v1.1-Manual-JA.zip)**

Updated **2026-11-05** for **Sorca CM v1.1**. Find a feature in [nine categories](docs/sonca-cm/README.md), then follow real screenshots and short **button → result** steps. Covers the v1.1 cut, cap and peg controls, whole-surface fill, crease slider and layer tools. The English guide uses English UI.

Extract a language ZIP and open `index.html` to read offline. Older UI examples and unverified results are labelled; this manual does not establish new print or optical validation.

## What you can do

| Workflow | Tools |
| --- | --- |
| **Import & choose colours** | Coloured GLB and vertex-colour OBJ, Flat Color, Full Spectrum and CMY. Specify four filaments from products or simple colour swatches; use RYBW templates. |
| **Edit paint & shading** | 2D/3D brushes, fill, local colour replacement, overpaint allow/block filters, shape-line painting, shading and manga-style filters. |
| **Plan your materials** | Filament library, HEX/TD information where available, colour-match values and Top 3 suggestions. Up to 16 Flat Color candidates for editing and part planning. |
| **Arrange material layers** | Core/Shell and up to four layers. Put several filaments in one layer for model-colour-based mixing. |
| **Prepare parts** | Colour-preserving planar cuts, position/angle controls, protection brushes, connectors and bridges. |
| **Bring mixed 3MF to U1** | Convert supported Bambu fixed-mixture projects while retaining their plate grouping, paint and recipes. Existing CM projects follow their normal settings-restoration route. |

For features and experiments documented for the previous release, see the [v1.1 release notes](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1).

U1 still uses **four physical filaments per plate**. Palette candidates and mixed colours do not add printer tools. A part using too many physical materials needs adjustment; automatic four-colour regrouping is not promised.

<details>
<summary><strong>Setup, compatibility and verification</strong></summary>

- **Version:** Snorca CM v1.2 is based on Snapmaker Orca 2.4.0, which may appear in the app’s About/file information.
- Keep originals, use a new extraction folder and save edited projects under new names. Existing CM editions may share settings; close other editions before switching and back up your settings.
- Windows web features require Microsoft Edge WebView2 Runtime. Linux targets Ubuntu 22.04 / glibc 2.35 and requires the documented GTK/WebKit/GStreamer/OpenGL libraries; it is not an AppImage.
- For platform-specific verification and checksums, see the [v1.2 release notes](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2). Physical printing and connector fit are unverified for these packages.
- Colour previews and TD-based estimates are not optically calibrated. Cutting and protection depend on geometry and do not understand named body parts; complex models can still fail.
- CM-specific project settings need a compatible CM build. Stock Orca and older CM versions may not reproduce them.

</details>

## Snapmaker U1 Innovation Fund Award

**ChromaMatter -AI Model Print Studio**, by **Ponkichi0718**, received **Third Prize (US$1,500)** in the final results of **Snapmaker U1 Innovation Fund Phase 1 (2026)**.

[Official results](https://www.snapmaker.com/innovation-fund) · [Official announcement](https://forum.snapmaker.com/t/built-by-makers-meet-the-20-snapmaker-u1-innovation-fund-winners/43667/1)

The original submission was a standalone app; development now continues as **Snorca CM**. The award recognizes the submitted project, not validation or a guarantee of the current development builds.

## Source

[Common source for Windows, macOS and Linux (tar.gz)](https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/Snorca-CM-v1.2-source.tar.gz)

Use the **release-specific corresponding source** for Orca builds; the repository’s older standalone source tree and version records remain historical. The [v1.2 release](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.2) links the build information. Previous [v1.1](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.1), [v1.0](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-v1.0), [20261022-r2](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/sorca-cm-r2-20261022), [dev3-R8](https://github.com/Ponkichi0718/ChromaMatter/releases/tag/cm-orca-dev3-r8-20261013) and [other releases](https://github.com/Ponkichi0718/ChromaMatter/releases) remain available.

[License](LICENSE) · [Third-party notices](licenses/) · [Security](SECURITY.md)

