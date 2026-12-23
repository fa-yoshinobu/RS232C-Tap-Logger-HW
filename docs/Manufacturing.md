# RS-232C Tap Logger 製造・部品手配（Rev1）

[README](../README.md) ／ [設計資料](Design.md) ／ [作業状況](Status.md) ／ [Rev1の発注記録とレビュー](verification/Review.md)

**Rev1は2026-11-30に試作発注済み。** 黒・有鉛HASL、基板5枚、裏面Economic実装2枚。[発注記録](verification/Review.md)

**Rev2は作業中・未発注で、製造データを出力していない。** この資料の「現行」はRev1の発注版を指す。Rev2を発注するときは、BOM・CPL・ガーバーを `manufacturing/Rev2/` に作り、JLCDFMと見積をやり直す。

## 実装と部品手配

RS-232C Tap Loggerの表面の挿入部品と裏面のはんだ付け箇所は、手はんだ実装図の1・2ページに掲載した。[手はんだ実装図](../case/drawings/RS232C-Tap-Logger-Rev1-Hand-Solder-Assembly.pdf)・[発注版のJLCDFM結果](https://jlcdfm.com/viewer?pcbUploadFileId=650297045425614850)

**2026-11-30版の変更**　C32（22 µF／25 V、C12891）をPS1出力のBUCK_5Vに、D3（SMAJ15A、C113958、Extended部品）をDC_INに追加した。C29・C30の接続先をGNDからBIASに変え、R44・R45と並列になる位置へ移した。実装BOMと配置CSVは23品種106点で一致し、裏面ペースト開口は273。C24のCPLはX=23.0000、Y=−63.8500 mm、90°。C32はDFM再確認で移動し、X=35.1500、Y=−57.6000 mm、90°。D3はX=62.7500、Y=−90.0000 mm、180°（JLCDFMの裏面配置表示でカソードのパッド1が右側）。JLCDFMの結果と実装向きの照合は[発注前の検証結果](verification/Review.md#発注前の検証結果2026-11-30)を参照。

RTCはPCF8563T（U12）を裏面に実装し、水晶振動子Y1は秋月104005（VT-200-F）を表面で直立させて手はんだする。時計保持用の秋月104250（1.5 F／5.5 V）は液晶の下に平置きする。5 V電源は秋月BP5293-50（PS1）を表面に直立させて手はんだする。記録操作にはEC11の押し込み（GP18）を使用する設計。[液晶下の寸法・取付条件](../case/RTC-Assembly.md) ／ [基板の両面配線図](design/PCB_Routing_Both.png)

| 用途 | 現行ファイル | 内容 |
|---|---|---|
| JLCPCB実装部品 | [RS232C-Tap-Logger-Rev1-PCBA-BOM.csv](../manufacturing/Rev1/RS232C-Tap-Logger-Rev1-PCBA-BOM.csv) | LCSC番号・型番・定数・数量/枚。23品種106点 |
| JLCPCB配置 | [RS232C-Tap-Logger-Rev1-PCBA-CPL.csv](../manufacturing/Rev1/RS232C-Tap-Logger-Rev1-PCBA-CPL.csv) | 106点の座標と回転。全点Bottom、mm |
| 手配・手はんだ | [RS232C-Tap-Logger-Rev1-Hand-BOM.csv](../manufacturing/Rev1/RS232C-Tap-Logger-Rev1-Hand-BOM.csv) | 秋月の部品・ソケット、AliExpressのWeActと表示器、電源モジュール、スーパーキャパシタ、C22、Grove端子J7・J8。標準品と条件付きのピンヘッダを区分 |
| 端子照合 | [主要部品ピン照合.csv](design/Pin_Mapping.csv) | 回路ネット・パッド番号・基板上の座標 |
| 基板製造 | [ガーバー・ドリル一式](../manufacturing/Rev1/RS232C-Tap-Logger-Rev1-Gerber.zip) | 100 × 100 mm、2層、外形・ドリル入り |

### Rev1の入稿ファイル

発注時のファイルをそのまま保存している。上書きや再出力をしない。

| ファイル | SHA-256 |
|---|---|
| RS232C-Tap-Logger-Rev1-Gerber.zip | `c9d93c8897e26d0294605a470f546e4d6d536f6c73dc784d9e3409c3b2c71776` |
| RS232C-Tap-Logger-Rev1-PCBA-BOM.csv | `2b8e30209b77b64031dc4cb65f19d8bc43a3d386dd900a26952c90bb1f13e56c` |
| RS232C-Tap-Logger-Rev1-PCBA-CPL.csv | `c9e80d79e9a235e1413f7121e143d9b2c8518e7e7383fc17372863eceb3bac88` |
| RS232C-Tap-Logger-Rev1-Hand-BOM.csv | `f2ba26d3c0919e7f7d93f4e4abb52a36259f4a0a7612c60ee9716533a48da039` |

CPLは改行がLFの状態の値。[発注時の検査記録](verification/Rev1/kicad/RS232C-Tap-Logger-Rev1-validation.txt)にある `3113c913…` は、同じ内容で改行がCRLFの値で、改行を変えて一致することを確かめた。発注時点の[回路図PDF](../manufacturing/Rev1/RS232C-Tap-Logger-Rev1-Schematic.pdf)も同じフォルダに置いた。

R67（RTCバックアップ充電、1 kΩ）、C1〜C8（100 pF）、R69・R70（Grove GPIO直列、各100 Ω）は工場実装。Grove端子J7・J8（Seeed 110990037、秋月112634）は表面でWeActより先に手はんだする。R66（シールド選択、0 Ω）は初回未実装。裏面では、Groveの実装位置に `J7 I2C 3V3` と `J8 GPIO 3V3` を表示する。測定点はTP1から順に `5V_A`、`3V3`、`GND`、`BIAS`、`VHI`、`VLO`。信号名は対応する番号と測定パッドの間に印刷する。[裏面実装図](../case/drawings/PCBA_Back.png)

記録バッファの増量が必要なら、WeAct RP2350B Core Board裏面のU7（Secondary Flash / PSRAM）に **AP Memory `APS6404L-3SQR-SN`**（8 MiB／64 Mbit、3.3 V系、SOP-8）を実装する。使用時はファームウェア側で初期化とバッファ割り当てが必要。[WeAct公式基板資料](https://github.com/WeActStudio/WeActStudio.RP2350BCoreBoard/tree/main/HDK) ／ [AP Memoryデータシート](https://www.apmemory.com/wp-content/uploads/APS6404L-3SQR.pdf)

## JLCPCB入稿時の確認

Gerber ZIPと検査記録は `scripts/export_fabrication.py` で出力する（KiCad付属のPythonで実行。ERCエラー・DRC違反があれば出力しない）。BOM・CPLは手で管理し、スクリプトが参照番号・座標・裏面ペースト開口を基板と照合する。結果は `docs/verification/Rev<n>/kicad/` の `-validation.txt` に残る。出力先は基板の表題欄のRevで決まり、`manufacturing/Rev<n>/` にBOMとCPLがないと止まる。

表面処理は有鉛HASL、配送を日本向けOCSとする場合の発注条件です。表の現行ガーバー・BOM・CPLを組み合わせて入稿する。現行Gerberには表面校正パッドTP7～TP14、TP7・TP10のパッド外へのビア移動、裏面TP6の移設を反映済み。表面は校正パッド8点の位置、裏面はGroveの用途・電圧とTP1〜TP6の信号名を確認する。[発注前の検証結果](verification/Review.md#発注前の検証結果2026-11-30)

### 裏面の実装向き

106点版の裏面2Dで、U1〜U9・U12の1番ピン、D1〜D3のカソード、Q3の3端子を照合した。D1のカソードは下、D2は左、D3は右。

### D3の工場配置照合条件（106点版）

- 部品：SMAJ15A、LCSC C113958。現行CPLはBottom、X=62.7500 mm、Y=−90.0000 mm、180°。
- パッド1（カソード）はDC_IN、パッド2（アノード）はGND。KiCad座標はそれぞれ (159.25, 145.00)、(163.25, 145.00) mm。裏面をGrove端子が下になる向きで見たとき、カソード帯が右（2026-11-30のJLCDFM再検査で確認）。
- JLCDFMの裏面2D配置では、CPLの180°でカソード帯が右側のDC_INパッド1に一致した。[D3配置](verification/Rev1/jlcdfm/JLCDFM_Priority_D3_2026-11-30.jpg)
- 手動アップロードするファイルは同じフォルダーの `RS232C-Tap-Logger-Rev1-PCBA-BOM.csv` と `RS232C-Tap-Logger-Rev1-PCBA-CPL.csv`。アップロード後、D3の帯を上記パッド1と照合する。[数値記録](verification/Rev1/kicad/Power_D3_Review_2026-11-30.json)
