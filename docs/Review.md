# RS-232C Tap Logger Rev1の発注記録とレビュー

[README](../README.md) ／ [作業状況](Status.md) ／ [製造・部品手配](Manufacturing.md)

この資料はRev1の記録です。「現行」は2026-11-30の発注時点を指します。Rev2の状況は[作業状況](Status.md)を参照。

## Rev.1 試作発注記録（2026-11-30）

2026-11-30 23:11 JSTにJLCPCBへ試作発注し、注文画面で支払い済みを確認した。

- PCB：黒、板厚1.6 mm、有鉛HASL、5枚。
- PCBA：Economic、裏面実装2枚。
- 商品代：PCB US$3.93、PCBA US$18.48、計US$22.41（送料別）。
- 入稿データ：[manufacturing/Rev1/](../manufacturing/Rev1/)、タグ `rev1-order-20261130`。[SHA-256](Manufacturing.md#rev1の入稿ファイル)
- 発注時の状態：ファイル審査。

## 発注前の検証結果（2026-11-30）

発注版のGerberで、PCB DFMはDanger 0／Warning 266、SMT DFMはDanger 0／Warning 0（23品種106点）。シルク対パッド・穴はDanger・Warningとも0件。表面シルクの製品名・REV.1・発行日を確認した。D3のカソード帯は裏面2Dで右側のDC_INパッド1に一致する。KiCadのERC・DRC・未配線・回路図との不一致は各0件。[発注版のJLCDFM結果](https://jlcdfm.com/viewer?pcbUploadFileId=650297045425614850)

| 確認箇所 | 発注版のKiCad最小実寸 |
|---|---:|
| Y1と周囲の裏面SMDランド | 3.296 mm |
| PS1–Q3 | 3.386 mm |
| PS1–C32 | 3.330 mm |
| J2.10–J6.1 | 3.105 mm |

Y1を移設し、RTC_OSCI・RTC_OSCOに各1個のビアを追加して引き直した。Q3を回転・移設し、電源配線とSD_CSを引き直した。C32を移設し、J2.10の銅径を4.80 → 4.20 mmにした。J2.10のφ3.20 mmの穴を維持し、環幅は0.50 mm。基板外形、非めっき穴、Y1以外の部品穴の加工寸法は維持した。Gerber、CPL、ピン照合表、組立図、STEPを更新した。Q3のCPLは270°で、裏面表示の左下のピン1がUSB_VBUSのランドに一致する。 [Q3照合画面](verification/Rev1/jlcdfm/JLCDFM_Land14_Q3_2026-11-30.jpg)

残る基板DFMのWarningは環幅100件、レジスト開口50件、シルク線幅100件、ランドのないめっき穴16件。表示上限を含む。評価根拠は下記。ケースとのモデル上の体積干渉は0件。RTCの発振配線の合計長はRTC_OSCIが6.075 → 7.688 mm、RTC_OSCOが4.388 → 9.739 mm。**RTCの発振開始・安定性と電源起動の実測は試作基板で確認する。**

## 既知の基板DFM警告の評価

- 環幅0.15 mm：該当するのはビア。部品の挿入穴の環幅は最小0.20 mm。ビアと部品穴の基準を区別すると適合する。
- レジスト開口−0.04 mm：銅箔と対応する全開口（裏面409、表面136）の座標・アパーチャ定義は完全一致。負の開口縮小はなく、残り各8開口は非メッキ取付穴。
- シルク線幅・シルク対パッド0.15 mm：公開最小値0.15 mmを満たす。可視フットプリント文字146個は高さ1 mm以上・線幅0.15 mm以上。
- `Pth without pad` 16件：対象はNPTH.drl。ファイルにはNonPlated属性と8個の非メッキ穴があり、両面分で16件。解析画面は両方のドリルをPlatedと分類している。非メッキ穴に銅ランドを追加する修正は不要。

## 発注版の基板データ

- 8線の入力しきい値を決めるR44を750 Ω、R45を820 Ωに変更した。5.00 V給電時の線路換算値は公称+2.42 Vと−2.17 V。±3 Vでの入力判定は試作で確認する。[入力回路と判定点](Design.md#入力回路)
- 基板外形は100 × 100 mm。PCBAは裏面23品種106点。C29・C30（VHI・VLO–BIAS 100 nF）、C32（BUCK_5V 22 µF）、D3（DC_IN TVS）、R71（BIAS 1.5 kΩ）、C31（RTC_OSCI 22 pF）を実装する。秋月104005（Y1）はφ0.55 mmの穴2か所、ピッチ1.27 mmで表面に直立させて手はんだする。秋月BP5293-50（PS1）も表面に直立させ、穴は3か所ともφ1.2 mm。ランド径1.6 mm、リード寸法とピッチの公差から見積もった必要穴径は約1.08 mm。[PS1の寸法図 Fig.31](https://akizukidenshi.com/goodsaffix/BP5293_DataSheet_J_VerC_161013.pdf#page=18)
- Grove端子J7・J8は表面で手はんだする。J7はSCL・SDA、J8は裏面に追加したR69・R70（各100 Ω）経由のGP22・GP24。各端子の3番は3.3 V、4番はGND。裏面に `J7 I2C 3V3` と `J8 GPIO 3V3` を表示する。TP1〜TP6には順に `5V_A`・`3V3`・`GND`・`BIAS`・`VHI`・`VLO` を併記した。KiCadのネットリストで接続を照合した。今回のBOMとCPLの部品番号は裏面106点で一致し、重複・欠落は0件。[裏面実装図](../enclosure/drawings/PCBA_Back.png)・[ピン照合表](design/Pin_Mapping.csv)
- J7のSCLを内側に通す案はDSR_POSとのクリアランスに制約があり、従来の外回り（50.4 mm、ビア5個）を維持した。Groveピン付近で同層の最小間隔は、3.3 V–J8.4（GND）0.2358 mm、DC_IN–J7.4（GND）0.2400 mm、3.3 V–DC_IN 1.7067 mm。[Grove配線図](verification/Rev1/kicad/Grove_Routing.png)
- R66は未実装で、専用フットプリントにペースト層を設定していない。PS1・C22・C27・J7・J8は工場実装の位置ファイルの出力対象外。C28のGND接続はパッド外のビアを使用する。J7・J8のめっきピン穴は計8か所。現行ガーバーの裏面ペースト開口273か所は、工場実装106点のパッド中心とすべて一致した。11月30日に増えた4開口はC32・D3の両端子。ドリルはめっき594か所（ビア・長穴を含む）と非めっき8か所の位置・径、長穴の長さを基板と照合した。
- 補助原点は (98.5, 55) mm。製造用CPLはKiCadの座標出力に対し、U1〜U9・U12を90°、D1・D2を180°補正済み。現行版のD3はJLCDFM配置表示と照合した180°。現行のQ3は270°で、JLCDFMの裏面表示でピン1が左下と照合した。 現行の106点版でIC 10個・D1〜D3・Q3を照合した。D1のカソードは下、D2は左、D3は右。[発注前の検証結果](#発注前の検証結果2026-11-30)
- 基板の表裏のシルク文字は高さ1.00 mm以上、線幅0.15 mm以上。DC入力の極性表示 `DC 12V CENTER +` は高さ1.20 mm、線幅0.18 mm。JLCPCBの公表値を適用したローカル検査で、文字寸法とパッドへの重なりの警告は0件。[JLCPCBの製造仕様](https://jlcpcb.com/capabilities/pcb-capabilities/)

## 発注版の3Dモデルとケース

- DCジャック（MJ-179PH）の2番端子とケースの支柱Bのすきまは3.41 mm。[トレーSTL](../enclosure/print/Case_Print_Rev1_Tray.stl)

- [基板STEP](../enclosure/3d-models/RS232C-Tap-Logger-Rev1-PCBA.step)と[ケース組立STEP](../enclosure/3d-models/Case_Print_Rev1_Assembly.step)には、C31・C32・D3を含む表面12点・裏面106点と基板本体を収録した。11月30日に119項目とケースを239組で照合し、体積干渉0件。ケースまでの最小すきまはPS1が1.70 mm、Y1が5.20 mm、追加したC29・C30が各5.12 mm、R71が5.47 mm。
- 固定部の張り出しを含むケース最大外寸は幅121.10 × 奥行114.05 × 高さ32.80 mm。Groveは前パネル、DCジャックはその周囲のくぼみと面一にした。DE-9押さえリブ下端は基板操作面から13.45 mm。基板用タッピング下穴はφ2.5 mm・深さ5.5 mmで、ねじはM3×6、ゴム足用の座ぐりはφ10 mm・深さ1.0 mm。[最新外観・寸法・STEP・STL](../enclosure/drawings/Case_Print_Rev1.md)

干渉検査に使った液晶モデルは、その後つまみの軸の位置が直っている。[つまみ用開口の確認事項](Status.md#rev2で未対応の項目)

## フットプリントとピン割り当ての照合（2026-11-25）

資料と設計データで、次の項目を確認した。

- 現行基板のパッドに割り当てられた90ネットのうち、9ネットは未接続指定。ピン照合表245行のパッド番号・座標・ネットが基板と一致した。ERC・DRCと回路図との不一致は各0件。[ピン照合表](design/Pin_Mapping.csv)
- J1・J2（DMR-09PGG／SGG）は同番号の全9ピンを直結。端子ピッチ2.77 mm、列間2.84 mm、取付穴間隔24.99 mm。嵌合面の幅広い5ピン側が上になる配置。[J1メーカー図面](https://akizukidenshi.com/goodsaffix/DMR-09PGG_20220218.PDF)・[J2図面](https://akizukidenshi.com/goodsaffix/DMR-09SGG.pdf)
- J6（MJ-179PH）は奥の1番がセンター＋、口側の2番がスリーブ、横の3番がスイッチ端子。配置と端子割り当てが一致した。[メーカー図面](https://akizukidenshi.com/goodsaffix/mj179ph_mj180ph.pdf)
- J3（AE-MICRO-SD-DIP）は部品面を上から見てカード口を手前にすると右端が1番DAT2。1〜10番の信号順と角パッドの位置が一致した。カード口側の支持用に電気的に未接続のφ1.02 mm穴を4か所追加し、製造データと組立CADに反映した。付属細ピンとソケットの嵌合は現物で確認する。[秋月の説明書](https://akizukidenshi.com/goodsaffix/K-5488_AE-MICRO-SD-DIP.pdf)・[支持穴の配置図](https://akizukidenshi.com/goodsaffix/AE-MICRO-SD-DIP_plot.pdf#page=10)
- J4（TFT＋EC11）は参照写真の12ピン順と一致。画面を左、つまみを右にすると下端が1番GND。
- A1の60ピンとGPIO割り当てを照合した。microSDはSPI0のGP34〜36とDAT0〜3のGP36〜39、TFTはSPI1のGP26・GP27、I²C0はGP20・GP21、ADCはGP40〜47、比較器出力はGP1〜16。U1〜U9、U12、Q3、PS1の端子、D1・D2・C27の極性、VHI・VLOの判定点も照合済み。[WeAct公式ピン配置](https://github.com/WeActStudio/WeActStudio.RP2350BCoreBoard/blob/main/HDK/RP2350B_PINOUT.png)
- WeActのGP0（二次Flash/PSRAMのCS）、GP23（基板キー）、GP25（基板LED）はキャリアから駆動しない。
- WeActのVBUSと5Vの間は理想ダイオードIC（U2）。USB接続時のQ3のVGSは約+0.05 Vでオフ。
