# Building positions and heights · Round 31

[Planning sheet, Guangzhou, p. 1](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf) · [local text anchors](../source/building-levels.json) · [grade evidence](residences.md)

Run `python study/campusaudit.py tmp/audit` for live tables. `buildings.csv` includes local bounds, plan and base areas, their symmetric difference, perimeter samples, wall candidates and the largest flat surfaces as height/area. `sections.csv` intersects horizontal faces with plan text centres. A void at an annotation can indicate a misplaced label. Multiple slab faces at a level and roofs with no horizontal faces both occur. The optional second argument selects another campus archive for geometric comparison. Plan IDs and C wing specifications always refer to the current source.

## Reading the snapshot

- **XY** is the centre of area of upward triangle projections in local metres. Δ is its signed offset from the comparison outline. Glazing, overhangs, verandas, open links and interior floors can change it. It is unsuitable for blindly translating a building.
- **IDs** give the comparison outline and ground trace in lines.json. B12/13 and E1–3 use the same trace twice. A1–3 and A4/5 have shared ground records. Missing/excess give the two *directional* differences in m² before → after. A4 excludes A5, the central light well and the approximate west court. The hotel excludes both white openings. Sites are limits only. The stone uses its own material. Other rows use upward faces above 3 m with projected area over 0.15 m².
- **Base** is the viewer slab datum (range for multiple wings, terrain at vertices for the stone). **Ground** is the interpolated terrain along the projected perimeter including holes at intervals ≤0.5 m. These are relative levels. Local peak includes plant, frames, roof screens and vents. The world peak includes grading. Plan H may refer to a different datum or envelope. A difference alone cannot establish a wrong floor count.
- **Plan** lists nearby text including ambiguous tags. **Model** gives storeys or wing sequence, then selected local roof/slab heights or typical pitch. C-block floor pitch excludes parapets and applies to the main bars. Heights and splits without dimensions are estimates. Figures are rounded for comparison. The two construction sites and Renhouli leisure space have no independent surveyed building outline here.

## Evidence key

P1. 1-21 and 1-20. `terra/a1.jpg`, `commons66–68.jpg`, `air7.jpg`, `a4front.jpg`. South classroom bars share a roof frame with the higher-count wings. The 5-storey and 6-storey pitches are approximately 4.78 and 3.98 m. Exact service core limits and links between classroom buildings remain open.

P2. `terra2/B1.jpg`, `B2.jpg`, `b357.jpg`, `b456.jpg`, `wings.jpg`, `med.jpg`, `terra/air7.jpg` and `terra7/labs/b11.png`. For B3–8 all twelve 4层 anchors intersect the lowered slab and all twelve 5层 anchors retain the upper slab. 1-18 places the 2-storey oval at (171.9,331.4). 1-19 and the ground trace coincide at B11's west entrance and south projection. The 4-storey link widens on the typical plan only. The corner photograph shows one fewer louvred level than the end screen. It does not locate the exact transition. The archive pitch is 4.08 m. Keep the archive H discrepancy visible.

P3. `terra/commons80.jpg`, `terra4/dorm/ground/paper-86.jpg`, `terra4/check/n40-3.jpg` and the [residence record](residences.md). Group evidence only for many buildings. The plan is stronger evidence for individual wing counts. The narrow C12 connection is labelled 2F near (−599,612). The adjacent small footprint at (−579,592) has a conflicting 13F string and no verified section. No tower was added.

P4. `terra/dblock2.jpg`, `terra5/photos/pc-24.jpg` and `terra5/photos/res-2.jpg`. D1–5 have about 3.14 m pitch. The photos support a pale core and roof overrun but neither footprint supports the second projecting east mass. The overrun position within the neck is estimated. E wings step by 3.6 m. The north E1 text overlaps the perimeter.

P5. `terra4/academic/ground/hotelgallery-0.jpg`, `terra2/29-57.jpg`, `29-42.jpg`, `terra/13-4.jpg`, `13-12.jpg`. The reception building has two different screen heights. 40463/40464 enclose unhatched courts. The medical centre photograph confirms a low emergency front. It does not establish seven storeys at the rear. Administration, service and cooling heights lack measured sections.

P6. `terra2/build2026.jpg` is a guide. The two student-centre heights are project inputs in districts.py, not ground or completion measurements. `terra/commons95.jpg` shows the Renhouli group. Pitched roof profiles are inferred, with single halls and a separate two-level waterside volume.

P7. `terra/pool.jpg`, `terra/2-5.jpg`, `2-7.jpg`, `2-9.jpg`, `terra2/commons79.jpg`, [reference notes](references.md) and entrance trace 48955. Special roofs, galleries and high halls cannot be audited by dividing their peak by the number of floor labels.

## Per-mesh comparisons

Mesh | Outline / base IDs | XY · Δ | Missing / excess m² | Plan | Model | Base / ground | Local peak m before → after | World peak m | Finding
---|---|---|---|---|---|---|---|---|---
A1 | 63932 / 22256 | -56.5, 165.5 · 2.7, 0.1 | 0.0 / 760.6→760.7 | 5层 6层 H=23.35 | 5/6 · 24 | 11.84 / 10.44–11.84 | 27.42 | 39.3 | South teaching front 6→5, shared trellis. West service end retained. P1
A2 | 63933 / 22256 | -56.0, 254.1 · 3.2, 0.6 | 0.0 / 698.3 | 5层 6层 H=23.35 | 5/6 · 24 | 12.14 / 10.19–12.14 | 27.42 | 39.6 | South front 6→5. Ground link to A1 not an upper classroom. P1
A3 | 63934 / 22256 | -56.0, 342.1 · 3.2, 0.6 | 0.0 / 697.6 | 5层 6层 H=23.35 | 5/6 · 24 | 11.82 / 7.40–11.82 | 27.42 | 39.2 | South front 6→5. Compound base 22256 truncates north end. P1
A4 | 63829–63831 / 22257–59 | -10.7, 434.2 · 0.9, -0.0 | 50.2 / 225.6 | 2层 4层 6层 H=53.75 | 2/4/6 · 8.62/16.2/24.46 | 7.30 / 7.30 | 30.05 | 37.3 | 53.75 belongs to A5. West court and light well open. P1
A5 | 30397 / 22257–59 | 57.5, 448.6 · -0.0, 0.0 | 0.0 / 256.5→121.6 | 12层 H=53.75 | 12 · 53.75 | 7.30 / 7.18–7.30 | 53.75 | 61.0 | Canopies removed. Water overlap 8.19→0.34 m² at east edge. P1
B9 | 63808 / 22235 | 128.1, 176.8 · 0.1, 0.5 | 161.2 / 270.0 | 3层 4层 5层 6层 H=23.95 | 3/4/6 · 12.8/16.88/25.04 | 7.14 / 7.14–7.18 | 28.17 | 35.3 | 5 tag intersects 6-slab bank. Step unresolved. P2
B10 | 63809–63818 / 22236–22245 | 136.5, 297.5 · 0.8, 0.4 | 517.4→165.4 / 227.1→308.5 | 2层 3层 4层 5层 6层 H=23.95 | 2/3/4/6 · 9.35–25.04 | 7.04 / 7.04 | 28.17 | 35.2 | Oval reassigned. 5 tag intersects 6-slab bank. P2
B11 | 63819–63828 / 22246–22255 | 180.2, 427.1 · -1.0, -0.3 | 687.9→181.4 / 892.8→452.6 | 2层 4层 5层 6层 H=23.95 | 2/4/5/6 · 7.65–25.04 | 6.93 / 6.87–6.93 | 32.02→29.76 | 36.7 | Restore west and south returns. Oval removed. 5/6 division uncertain. P2
B1 | 63796 / 22224 | 380.2, -92.3 · -1.5, -0.0 | 0.2 / 926.1 | 2层 4层 5层 6层 H=21.36 | main 5 · 20.07 | 3.93 / 3.60–3.94 | 22.76 | 26.7 | Smaller 2/4/6 tags unresolved. Roof frame 22.09. P2
B2 | 63791 / 22219 | 253.9, -298.1 · -0.0, -0.3 | 0.2 / 872.7 | 5层 H=22.2 | 5 · 20.07 | 4.83 / 4.83–4.88 | 22.76 | 27.6 | Trellis 22.09. Large base includes lower aprons. P2
B3 | 63797 / 22225 | 282.9, -51.2 · -0.1, -0.6 | 1.3→1.2 / 710.5→718.5 | 4层 5层 H=21.2 | 4/5 · 17.05/21.28 | 5.77 / 5.77–5.77 | 26.48 | 32.2 | Two 4-storey wings lowered. P2
B4 | 63838 / 22262 | 176.4, -234.9 · 0.8, 0.5 | 0.0 / 651.3→651.6 | 4层 5层 6层 H=21.2 | 4/5 · 17.05/21.28 | 6.12 / 6.12–7.13 | 26.48 | 32.6 | Two wings lowered. 6 at court edge unresolved. P2
B5 | 63798 / 22226 | 215.6, -14.2 · 0.3, 0.4 | 2.6→2.4 / 648.8→657.0 | 4层 5层 H=21.2 | 4/5 · 17.05/21.28 | 6.03 / 5.99–6.36 | 25.29 | 31.3 | East return and north bar lowered. P2
B6 | 63839 / 22261 | 112.3, -191.7 · -0.1, -0.7 | 1.3 / 618.6→618.1 | 4层 5层 H=21.2 | 4/5 · 17.05/21.28 | 8.09 / 7.29–8.99 | 25.29 | 33.4 | East return and north bar lowered. P2
B7 | 63799 / 22227 | 148.5, 27.0 · 0.4, 0.3 | 2.6→2.5 / 622.2→630.1 | 4层 5层 H=21.2 | 4/5 · 17.05/21.28 | 7.32 / 6.97–8.49 | 25.29 | 32.6 | East return and north bar lowered. P2
B8 | 63840 / 22260 | 44.3, -149.9 · 0.1, -0.7 | 2.5 / 619.7→601.0 | 4层 5层 H=21.2 | 4/5 · 17.05/21.28 | 10.01 / 9.14–10.01 | 25.29 | 35.3 | East return and north bar lowered. P2
B13 | 22263–22265 / 22263–22265 | 36.5, -384.0 · 1.9, 0.5 | 41.9 / 640.4 | 12层 1层 2层 4层 H=48.2 | main 12 · 48.2 | 8.09 / 7.86–8.09 | 51.39 | 59.5 | Podium and high link inferred. P2
B12 | 22268–22270 / 22268–22270 | 103.5, -464.8 · 0.5, 1.3 | 0.0 / 840.9 | 2层 3层 4层 5层 H=22.2 | 2/3/4/5 · 8.88–22.2 | 6.58 / 6.52–7.53 | 23.06 | 29.6 | South setbacks approximate. P2
C1 | 63895–63897 / 22319–22321 | -439.3, 70.6 · -0.6, -0.1 | 90.9 / 228.5 | 6F H=28.2 | 6/7/6/1/3/4 · pitch 3.51 | 9.66–9.76 / 9.64–9.82 | 27.34 | 37.0 | Link and west court only partly annotated. P3
C2 | 63898 / 22332 | -524.7, 121.9 · -2.5, 1.3 | 352.9 / 277.0 | 6F | 7/6/3/6 · pitch 3.51 | 9.17–9.51 / 9.07–9.53 | 27.34 | 36.5 | Large low diagonal gap. No direct H paired. P3
C3 | 63891–63894 / 22316–22318 | -444.6, 148.8 · 0.3, 0.1 | 83.1 / 126.9 | 1F 5F 6F 7F H=26.8 | 7/7/6/5/1 · pitch 3.51 | 9.76–9.88 / 9.73–9.89 | 27.34 | 37.2 | 5/7 transition unclear. P3
C4 | 63890 / 22315 | -574.7, 207.7 · -0.3, 1.0 | 79.6 / 298.7 | 1F 6F 7F H=26.8 | 7/7/7/3/6/1 · pitch 3.51 | 8.06–9.05 / 7.97–9.12 | 27.34 | 35.9 | North entrance and inner steps. P3
C5 | 63886–63889 / 22312–22314 | -476.1, 211.1 · -0.6, -0.2 | 154.8 / 112.4 | 1F 5F 6F 7F H=26.8 | 7/7/6/5/1 · pitch 3.51 | 9.65–9.93 / 9.61–9.93 | 27.34 | 37.3 | Check 6/7 split against west return. P3
C6 | 63880–63882 / 22306–22308 | -475.0, 300.5 · -0.2, 0.5 | 124.6 / 274.9 | 1F 4F 5F 6F 7F H=26.8 | 7/7/6/4/5/1/3 · pitch 3.51 | 8.50–9.45 / 7.84–9.51 | 27.34 | 36.5 | Narrow links approximated. P3
C7 | 63883–63885 / 22309–22311 | -601.6, 296.0 · -1.1, 0.5 | 194.0 / 308.7 | 1F 5F 6F 7F H=24.75 | 7/6/7/7/5/7/7/6/1/2 · pitch 3.36 | 6.07–8.24 / 6.02–8.31 | 26.29 | 33.9 | Retain multi-wing courts. P3
C8 | 63879 / 22305 | -528.8, 367.8 · 0.1, -0.2 | 157.3→55.3 / 387.6→353.0 | 4F 5F 6F 7F H=25.05 | 5/7/6/4/6/7 · pitch 3.36 | 4.99–8.20 / 4.46–8.75 | 26.29 | 34.5 | 4-storey span 44.95→33.4 m. Western shoulder 6. P3
C9 | 63924 / 22322 | -517.0, 436.8 · -0.8, 0.1 | 228.2→72.9 / 373.6→336.4 | 1F 4F 5F 6F 7F H=25.05 | 7/5/7/6/4/6/7 · pitch 3.36 | 2.66–6.86 / 2.46–7.23 | 26.29 | 33.2 | 4-storey span 47.59→33.8 m. Southwest tip 7→5. P3
C10 | 63876–63878 / 22302–22304 | -461.0, 513.3 · 0.0, 1.1 | 232.2 / 324.7 | 1F 6F 7F H=24.75 | 7/6/7/6/7/7/6/7/1/2 · pitch 3.36 | 2.82–5.62 / 2.59–5.79 | 26.29 | 31.9 | Recesses approximate. P3
C11 | 63875 / 22300–22301 | -571.8, 513.4 · 0.8, 0.4 | 171.9 / 241.8 | 1F 6F 7F H=24.75 | 7/7/7/6/7/7/6/1/3 · pitch 3.36 | 1.38–5.61 / 1.26–5.86 | 26.29 | 29.2 | +0.67 m high foot belongs to glazing, not a structural wall. P3
C12 | 63869 / 22333 | -607.0, 609.5 · -1.4, 0.3 | 481.7→446.3 / 472.5→386.1 | 13F 2F 6F 7F H=25.8 | 7/7/7/7/7/2/7/6 · pitch 3.36 | 0.81–1.34 / 0.80–1.45 | 26.29 | 27.4 | East link 3→2, width 5.95→3.55. South depth 9.25→11.70. Isolated 13F suspect. P3
C13 | 63868 / 22296 | -528.9, 663.8 · -0.2, -0.3 | 221.6 / 190.4 | 2F 3F 6F 7F H=25.05 | 6/7/7/7/7/3/7 · pitch 3.36 | 1.33–1.66 / 1.30–1.71 | 26.29 | 28.0 | Centre 2/3 division unresolved. P3
C14 | 63867 / 22295 | -431.0, 702.2 · 0.1, 0.1 | 204.4 / 172.3 | 2F 3F 6F 7F H=25.05 | 6/7/7/7/7/3/7 · pitch 3.36 | 1.25–1.91 / 1.18–2.11 | 26.29 | 28.2 | Centre 2/3 division unresolved. P3
C15 | 63866 / 22330 | -333.3, 739.0 · 0.7, 1.4 | 168.6 / 217.2 | 2F 3F 6F 7F H=26.95 | 6/7/7/7/7/7/3 · pitch 3.36 | 1.18–2.24 / 1.10–2.31 | 26.29 | 28.5 | Check upper bars and low centre. P3
C16 | 63870–63872 / 22297–22299 | -346.9, 659.8 · 0.7, 1.1 | 124.9 / 150.2 | 1F 6F 7F H=25.2 | 7/1/7/6/7 · pitch 3.36 | 2.93–3.51 / 2.82–3.62 | 26.29 | 29.8 | Partial ground base and open end. P3
C17 | 63873 / 22331 | -433.1, 590.0 · 0.7, 1.0 | 306.8→244.6 / 372.9→253.7 | 2F 3F 6F 7F H=25.2 | 6/3/2/3/6/7/7/7/6/7/6 · pitch 3.36 | 2.31–4.21 / 2.18–4.30 | 26.29 | 30.5 | North bar 7/3/7→6/3/2/3/6. P3
D1 | 63745 / 22271 | -395.2, 33.6 · -0.0, -0.3 | 0.0 / 197.2→127.1 | 11F | 11 · 34.7 | 10.01 / 9.91–10.14 | 38.31 | 48.3 | H by group. East projection removed. P4
D2 | 63748 / 22273 | -374.5, 91.4 · -0.0, -0.3 | 0.0 / 196.2→126.9 | 11F | 11 · 34.7 | 9.52 / 9.44–9.58 | 38.31 | 47.8 | H by group. East projection removed. P4
D3 | 63747 / 22274 | -353.2, 149.7 · -0.0, -0.3 | 0.0 / 197.6→126.7 | 11F H=34.7 | 11 · 34.7 | 9.26 / 9.15–9.47 | 38.31 | 47.6 | Core seated. Base east edge differs by 0.12 m. P4
D4 | 63746 / 22272 | -382.0, 183.2 · -0.0, -0.3 | 0.0 / 196.3→126.9 | 11F H=34.7 | 11 · 34.7 | 9.97 / 9.74–10.04 | 38.31 | 48.3 | Recess restored. P4
D5 | 63749 / 22275 | -410.8, 217.9 · -0.0, -0.3 | 0.0 / 196.6→127.2 | 11F H=34.7 | 11 · 34.7 | 9.95 / 8.28–10.05 | 38.31 | 48.3 | Recess restored. Drive opening retained. P4
交流中心 | 63751 / 22180 | 29.6, 792.3 · 0.9, 0.4 | 92.9→0.2 / 785.5→295.9 | 1层 2层 3层 6层 H=31.5 | 1/2/3 + high · 7.68/10.6/15.3/31.5 | 2.78 / 2.78 | 35.13 | 37.9 | Two courts. 6 on plan versus 8 screen divisions. P5
医保中心 | 63943 / 22328 | -236.1, 692.9 · -0.5, -0.8 | 0.0 / 267.6→265.6 | 2F H=25.2 | 2/7? · 9.32/25.2 | 2.60 / 2.51–2.60 | 26.06 | 28.7 | Front 7→2. Rear count and split provisional. P5
第二冷站 | 63925 / 22323 | -205.1, 787.0 · -0.0, -0.0 | 0.1 / 56.1 | 4F | 4 · 16.2 | 0.37 / 0.37–0.86 | 19.18 | 19.6 | Equipment peak estimate. P5
学生服务中心 | 63864 / 22293 | -424.8, 268.7 · 0.4, -0.7 | 0.0 / 96.0 | 3F | 3 · 11.73 | 9.63 / 9.56–9.64 | 12.59 | 22.2 | Height estimated. P5
生活区商铺 | 63865 / 22294 | -399.2, 532.0 · 1.3, 0.5 | 0.0 / 153.8 | 2F H=9.15 | 2 · 9.15 | 5.75 / 4.67–5.76 | 12.02 | 17.8 | Body 7.82→9.15. Higher screen retained. P5
生活区配楼 | 63929 / 22327 | -250.7, 734.8 · 0.3, -0.3 | 0.0 / 74.4→74.2 | 3F 4F H=13.8 | 3/4 · 10.38/13.8 | 1.95 / 1.71–2.04 | 16.50→14.66 | 16.6 | Uniform 15.64 removed. NW limit estimated. P5
西门服务楼 | 63750 / 22277 | -650.9, 245.1 · 0.0, -0.0 | 0.0 / 24.9 | 1F | 1 · 3.91 | 7.84 / 7.84 | 8.68→4.77 | 12.6 | 2→1 per 5L-055. Current use uncertain. P5
第一饭堂 | 63848–63863 / 22278–22292 | -347.1, 270.8 · -0.1, -0.2 | 0.0 / 584.0 | 3F 4F H=14.6 | 3 · 14.6 | 10.24 / 9.27–10.24 | 15.90 | 26.1 | 4F at rim requires section. P5
第二饭堂 | 63947 / 22276 | -274.1, 602.6 · -0.4, -0.5 | 0.0 / 662.6 | 1F 2F 3F H=15.55 | 3 · 15.55 | 4.05 / 4.05 | 21.12 | 25.2 | 1/2 tags at ends unresolved. P5
E1 | 22335 / 22335 | 186.0, 775.6 · -0.4, -0.4 | 0.7 / 426.0 | H=44.4 地上12层，地下1层 | 11/12 · 40.8/44.4 | 2.85 / 2.85 | 44.81 | 47.7 | Overprinted north H unclear. Ground trace only. P4
E2 | 22337 / 22337 | 289.4, 799.5 · 0.6, 0.2 | 0.6 / 463.6 | H=44.4 H=48 地上12层，地下1层 地上13层，地下1层 | 12/13 · 44.4/48 | 3.30 / 3.30–3.43 | 48.41 | 51.7 | South high, ground trace only. P4
E3 | 22336 / 22336 | 378.7, 799.7 · -0.4, 0.0 | 0.7 / 475.4 | H=44.4 H=48 地上12层，地下1层 地上13层，地下1层 | 12/13 · 44.4/48 | 4.09 / 3.92–4.09 | 48.41 | 52.5 | South high, ground trace only. P4
一站式学生社区西栋（在建） | site centerWest / — | -140.3, 547.6 · 1.1, -2.9 | 717.3 / 0.0 | — | 2 · 17.7 | 3.76 / 3.76–4.64 | 18.23 | 22.0 | Site only. 8.85 per level exceptional. P6
一站式学生社区东栋（在建） | site centerEast / — | -69.1, 557.1 · 0.1, -0.0 | 232.7 / 0.0 | — | 5 · 24 | 6.01 / 4.95–6.01 | 24.53 | 30.5 | Site only. 4.8 per level assumed equal. P6
仁厚里休闲空间 | unpaired / — | 273.9, 554.1 | — | — | 2 · 7.01 | 6.24 / 6.01–6.53 | 7.26 | 13.5 | Photo only. No plan correspondence. P6
仁厚里1 | 36159 / — | 312.4, 549.0 · -0.3, -0.5 | 2.3 / 22.4 | — | 1 · eave 5.48 | 6.01 / 6.01–6.43 | 8.53 | 14.5 | Hipped profile approximate. P6
仁厚里2 | 36160 / — | 299.8, 543.2 · 0.0, 0.0 | 0.0 / 4.0 | — | 1 · eave 4.4 | 6.07 / 6.01–6.51 | 7.13 | 13.2 | Hipped profile approximate. P6
仁厚里3 | 36161 / — | 292.5, 545.3 · 0.0, -0.0 | 0.2 / 3.7 | — | 1 · eave 4.4 | 6.01 / 6.01–6.45 | 7.49 | 13.5 | Hipped profile approximate. P6
仁厚里4 | 36162 / — | 285.8, 554.0 · -0.3, -0.1 | 0.9 / 12.2 | — | 1 · eave 5.48 | 6.01 / 6.01–6.26 | 7.80 | 13.8 | Hipped profile approximate. P6
仁厚里5 | 36163 / — | 276.0, 561.1 · 0.0, 0.1 | 0.4 / 6.0 | — | 1 · eave 4.4 | 6.01 / 6.01–6.02 | 6.37 | 12.4 | Hipped profile approximate. P6
仁厚里6 | 36164 / — | 289.0, 569.1 · 0.0, 0.0 | 0.0 / 4.3 | — | 1 · eave 4.4 | 6.01 / 6.01 | 6.76 | 12.8 | Hipped profile approximate. P6
仁厚里7 | 36165 / — | 282.3, 577.4 · 0.1, -0.1 | 0.3 / 12.1 | — | 1 · eave 4.4 | 6.01 / 6.01 | 6.50 | 12.5 | Hipped profile approximate. P6
游泳场配楼 | 63752–63757 / 22181–22186 | -135.8, 370.0 · 0.0, 0.1 | 0.1 / 24.3 | 1层 | 1 · 5.15 | 10.98 / 9.78–10.98 | 5.95 | 16.9 | Single hall. Roof profile estimated. P7
图书馆 | 63763-76 + 63843-47 / 22187–22217 | -74.1, 47.7 · 0.9, 1.0 | 196.4 / 495.2 | 10层 7层 9层 H=40.1 | 7/9/10 · 28.4–40.11 | 12.19 / 12.19 | 40.11 | 52.3 | West return and concert interface overlap. P7
音乐厅 | 63778-87 + link / — | -117.1, -4.3 · 2.2, 1.0 | 0.2 / 163.9 | 2层 | 2 · 14.11/17.69 | 12.19 / 12.19 | 17.78 | 30.0 | Double-height hall, link composite. P7
学术大讲堂 | 63801–63807 / 22228–22234 | 76.4, 70.8 · -0.0, -0.2 | 0.0 / 47.6 | 3F H=22.75 | 3 zones · 7.71/16.65 | 8.62 / 7.46–8.93 | 21.83 | 30.4 | Plan H 0.92 above peak. Datum unclear. P7
体育馆 | 63789 / 22334 | -193.7, 243.5 · 0.0, -0.0 | 94.3 / 13.4 | 1层 H=32.05 | 1 hall · 31.98 | 11.87 / 11.87 | 32.23 | 44.1 | Large span, concourse and canopy. P7
铭石 | 48955 / — | 303.8, -186.5 · -0.0, -0.0 | 0.4 / 1.4 | — | stone only | 4.99–5.57 / 5.20–5.26 | 3.98 | 9.2 | 48955 excludes plaza and hedge. Surface peak estimate. P7
