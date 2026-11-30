# RS-232C Tap Logger Rev.1 作業状況

**Rev.1は2026-11-30に試作発注済み。** 黒・有鉛HASL、基板5枚、裏面Economic実装2枚。[発注記録と現行版のDFM結果](Review.md)

## 基板・製造データ


- 8線の入力しきい値を決めるR44を750 Ω、R45を820 Ωに変更した。5.00 V給電時の線路換算値は公称+2.42 Vと−2.17 V。±3 Vでの入力判定は試作で確認する。[入力回路と判定点](Design.md#入力回路)
- 基板外形は100 × 100 mm。PCBAは裏面23品種106点。C29・C30（VHI・VLO–BIAS 100 nF）、C32（BUCK_5V 22 µF）、D3（DC_IN TVS）、R71（BIAS 1.5 kΩ）、C31（RTC_OSCI 22 pF）を実装する。秋月104005（Y1）はφ0.55 mmの穴2か所、ピッチ1.27 mmで表面に直立させて手はんだする。秋月BP5293-50（PS1）も表面に直立させ、穴は3か所ともφ1.2 mm。ランド径1.6 mm、リード寸法とピッチの公差から見積もった必要穴径は約1.08 mm。[PS1の寸法図 Fig.31](https://akizukidenshi.com/goodsaffix/BP5293_DataSheet_J_VerC_161013.pdf#page=18)
- Grove端子J7・J8は表面で手はんだする。J7はSCL・SDA、J8は裏面に追加したR69・R70（各100 Ω）経由のGP22・GP24。各端子の3番は3.3 V、4番はGND。裏面に `J7 I2C 3V3` と `J8 GPIO 3V3` を表示する。TP1〜TP6には順に `5V_A`・`3V3`・`GND`・`BIAS`・`VHI`・`VLO` を併記した。KiCadのネットリストで接続を照合した。今回のBOMとCPLの部品番号は裏面106点で一致し、重複・欠落は0件。[裏面実装図](../enclosure/drawings/PCBA_Back.png)・[ピン照合表](Pin_Mapping.csv)
- J7のSCLを内側に通す案はDSR_POSとのクリアランスに制約があり、従来の外回り（50.4 mm、ビア5個）を維持した。Groveピン付近で同層の最小間隔は、3.3 V–J8.4（GND）0.2358 mm、DC_IN–J7.4（GND）0.2400 mm、3.3 V–DC_IN 1.7067 mm。[Grove配線図](verification/Grove_Routing.png)
- R66は未実装で、専用フットプリントにペースト層を設定していない。PS1・C22・C27・J7・J8は工場実装の位置ファイルの出力対象外。C28のGND接続はパッド外のビアを使用する。J7・J8のめっきピン穴は計8か所。現行ガーバーの裏面ペースト開口273か所は、工場実装106点のパッド中心とすべて一致した。11月30日に増えた4開口はC32・D3の両端子。ドリルはめっき594か所（ビア・長穴を含む）と非めっき8か所の位置・径、長穴の長さを基板と照合した。
- 補助原点は (98.5, 55) mm。製造用CPLはKiCadの座標出力に対し、U1〜U9・U12を90°、D1・D2を180°補正済み。現行版のD3はJLCDFM配置表示と照合した180°。現行のQ3は270°で、JLCDFMの裏面表示でピン1が左下と照合した。 現行の106点版でIC 10個・D1〜D3・Q3を照合した。D1のカソードは下、D2は左、D3は右。[現行版のDFM結果](Review.md)
- 基板の表裏のシルク文字は高さ1.00 mm以上、線幅0.15 mm以上。DC入力の極性表示 `DC 12V CENTER +` は高さ1.20 mm、線幅0.18 mm。JLCPCBの公表値を適用したローカル検査で、文字寸法とパッドへの重なりの警告は0件。[JLCPCBの製造仕様](https://jlcpcb.com/capabilities/pcb-capabilities/)
- ERC、DRC、未配線、回路図との不一致は各0件。[検証レポート](verification/)

## 3Dモデルとケース

- DCジャック（MJ-179PH）の2番端子とケースの支柱Bのすきまは3.41 mm。[トレーSTL](../enclosure/print/Case_Print_Rev1_Tray.stl)

- [基板STEP](../enclosure/3d-models/RS232C-Tap-Logger-Rev1-PCBA.step)と[ケース組立STEP](../enclosure/3d-models/Case_Print_Rev1_Assembly.step)には、C31・C32・D3を含む表面12点・裏面106点と基板本体を収録した。11月30日に119項目とケースを239組で照合し、体積干渉0件。ケースまでの最小すきまはPS1が1.70 mm、Y1が5.20 mm、追加したC29・C30が各5.12 mm、R71が5.47 mm。
- 固定部の張り出しを含むケース最大外寸は幅121.10 × 奥行114.05 × 高さ32.80 mm。Groveは前パネル、DCジャックはその周囲のくぼみと面一にした。DE-9押さえリブ下端は13.10 mm。簡略モデルとのすきまはJ1・J2とも0.55 mm。基板用タッピング下穴はφ2.5 mm・深さ5.5 mmで、ねじはM3×6、ゴム足用の座ぐりはφ10 mm・深さ1.0 mm。[最新外観・寸法・STEP・STL](../enclosure/drawings/Case_Print_Rev1.md)

## フットプリントとピン割り当ての照合（2026-11-25）

### 資料・設計データで確認済み

- 現行基板のパッドに割り当てられた90ネットのうち、9ネットは未接続指定。ピン照合表245行のパッド番号・座標・ネットが基板と一致した。ERC・DRCと回路図との不一致は各0件。[ピン照合表](Pin_Mapping.csv)
- J1・J2（DMR-09PGG／SGG）は同番号の全9ピンを直結。端子ピッチ2.77 mm、列間2.84 mm、取付穴間隔24.99 mm。嵌合面の幅広い5ピン側が上になる配置。[J1メーカー図面](https://akizukidenshi.com/goodsaffix/DMR-09PGG_20220218.PDF)・[J2図面](https://akizukidenshi.com/goodsaffix/DMR-09SGG.pdf)
- J6（MJ-179PH）は奥の1番がセンター＋、口側の2番がスリーブ、横の3番がスイッチ端子。配置と端子割り当てが一致した。[メーカー図面](https://akizukidenshi.com/goodsaffix/mj179ph_mj180ph.pdf)
- J3（AE-MICRO-SD-DIP）は部品面を上から見てカード口を手前にすると右端が1番DAT2。1〜10番の信号順と角パッドの位置が一致した。カード口側の支持用に電気的に未接続のφ1.02 mm穴を4か所追加し、製造データと組立CADに反映した。付属細ピンとソケットの嵌合は現物で確認する。[秋月の説明書](https://akizukidenshi.com/goodsaffix/K-5488_AE-MICRO-SD-DIP.pdf)・[支持穴の配置図](https://akizukidenshi.com/goodsaffix/AE-MICRO-SD-DIP_plot.pdf#page=10)
- J4（TFT＋EC11）は参照写真の12ピン順と一致。画面を左、つまみを右にすると下端が1番GND。
- A1の60ピンとGPIO割り当てを照合した。microSDはSPI0のGP34〜36とDAT0〜3のGP36〜39、TFTはSPI1のGP26・GP27、I²C0はGP20・GP21、ADCはGP40〜47、比較器出力はGP1〜16。U1〜U9、U12、Q3、PS1の端子、D1・D2・C27の極性、VHI・VLOの判定点も照合済み。[WeAct公式ピン配置](https://github.com/WeActStudio/WeActStudio.RP2350BCoreBoard/blob/main/HDK/RP2350B_PINOUT.png)
- WeActのGP0（二次Flash/PSRAMのCS）、GP23（基板キー）、GP25（基板LED）はキャリアから駆動しない。
- WeActのVBUSと5Vの間は理想ダイオードIC（U2）。USB接続時のQ3のVGSは約+0.05 Vでオフ。

### 現物で確認する項目

1. **J1・J2**の信号ピンと固定金具が基板の穴に入ることを確認する。J1のメーカー図面の外形寸法Eは12.55 ±0.38 mm（最大12.93 mm）。リブ下端は13.10 mmに上げたので、寸法上限でも0.17 mmのすきまが残る。念のため、ねじを締める前に上ぶたを仮合わせする。[J1メーカー図面](https://akizukidenshi.com/goodsaffix/DMR-09PGG_20220218.PDF)
2. **J4**の購入品で12ピンの並びと1番GND、取付穴の位置を確認する。
3. **A1**のU2をまたぐVBUS－5V間のジャンパーパッドが開放であることを確認する。短絡しているとDC給電時にUSBホストへ逆流する。
4. **PS1**のリードがφ1.2 mmの穴3か所に入ることを確認する。

## 試作機での確認

- PS1のピン挿入、ケース嵌合、DE-9押さえとタッピングねじの効き、負荷時の電源電圧・ピーク電流・温度を確認する。PS1の上限は1 A。
- RTC発振と115,200 bps連続記録を確認する。
