# RS-232C Tap Logger ハードウェアの管理ルール

設計・製造の基準は PCB_Rule に従う。隣のフォルダ `../PCB_Rule` を参照し、手元になければ [共有リポジトリ](https://github.com/fa-yoshinobu/PCB_Rule)（非公開）から取得する。必要なルールを読めない場合は、それに依存する判断を保留する。このファイルはリポジトリ内の置き場所・名前・版の決まりを定める。3製品（RS232C-Tap-Logger-HW、RS485-CAN-Wave-Logger-HW、CC-Link-Station-Simulator-HW）で共通。

## 管理する範囲

- このリポジトリは基板・ケース・その文書だけを置く。ファームウェアとPCソフトは別リポジトリで管理する。
- 設計・製造・検査の文書は、対象の設計データと同じリポジトリで版を揃えて管理する。複数製品に共通する設計ルールと知見は PCB_Rule に置く。

## フォルダ構成

```
README.md          製品概要・現在の状況（短く）・主要リンク
AGENTS.md          このルール
pcb/               KiCadプロジェクト一式（RS232C-Tap-Logger.kicad_pro/.kicad_sch/.kicad_pcb、子シート、ライブラリ、3d-models/）
manufacturing/Rev<n>/  入稿一式。発注済みの版はそのまま保存する
docs/              Status.md（状況・残件）・Design.md（設計）・Manufacturing.md（製造・部品手配）・Assembly.md（Rev1の組み立てで問題になる箇所）
  design/          回路図PDF、配線図、ピン照合表
  wiring/          接続図
  verification/Rev<n>/  DRC・ERC・DFMなどの検査記録、Review.md（発注記録とレビュー）（Rev1は jlcdfm/・jlcpcb/・kicad/・case/ に分ける）
case/         3d-models/（STEP）・drawings/（組立図・寸法）・print/（印刷用STL）
scripts/           出力・検査スクリプト
```

## ファイル名

- 製品名は `RS232C-Tap-Logger`。KiCadプロジェクトは版を付けず `RS232C-Tap-Logger.*` とする。
- 入稿・出力ファイルは `RS232C-Tap-Logger-Rev<n>-<種類>` とする：`-Gerber.zip`、`-PCBA-BOM.csv`、`-PCBA-CPL.csv`（JLCPCB向け回転補正済み）、`-Hand-BOM.csv`、`-Schematic.pdf`、`-PCBA.step`、`-DRC.rpt`／`-DRC.json`、`-ERC.rpt`。
- 文書（.md）は内容名で付け、版や日付を名前に入れない。日付つきの検査記録は `docs/verification/Rev<n>/` に置く。
- 状況と残件は Status.md、発注と検査の経過は `docs/verification/Review.md` にまとめ、ほかの文書からはリンクする。
- 基板で使うSTEPは `pcb/3d-models/` に1つずつ置き、`${KIPRJMOD}/3d-models/` で参照する。

## Rev管理

- 初回発注版はRev1。発注前の修正・再出力・DFM再検査ではRevを上げない。途中の履歴はGit・日付・SHA-256で追う。
- 基板シルク、回路図・基板の表題欄（Rev・日付）、入稿ファイル名、検査記録のRevを揃える。
- 発注したら、そのコミットにタグ `rev<n>-order-YYYYMMDD` を付け、入稿ZIP・BOM・CPLのSHA-256と発注条件を `docs/Manufacturing.md` に記録する。注文番号・支払い・製造審査は、ユーザー申告とサイトで確認した事実を区別する。
- 発注後の軽微な変更（構想を保ったまま部品・配線・寸法を直す）は、このリポジトリでRev2へ上げる。入稿一式は `manufacturing/Rev<n>/` に分け、発注済みの版は実物の組立・評価に使うため残す。発注済みのファイルは上書き・再出力しない。
- 大幅な作り直し（電源方式、モジュールの使い方、基板構成など構想から変える）は、Revを上げずに別のリポジトリで新しい設計として始める。同じリポジトリに入れると、発注した版と新しい設計の資料が混ざるため。新しい設計のリポジトリは、作ると決めてから用意する。このリポジトリは発注した版の記録として残す。発注した版の不具合と、それを直すための要件は、記録の一部として `docs/Improvements.md` に置く。

## 出力と検査

- 出力：`scripts/export_fabrication.py`（出力先は `manufacturing/Rev<n>/` と `docs/verification/Rev<n>/kicad/`。版は基板の表題欄から取る。KiCad付属のPythonで実行。ERCエラー・DRC違反があれば出力しない。BOM・CPLは手で管理し、スクリプトが基板と照合する）
- 再出力したら、入稿ZIP・BOM・CPLのSHA-256を文書に記録し、変更した層だけが変わったことを前の出力と比べて確認する。シルクを変えたらJLCDFMで再確認する。
- 基板画像はリポジトリのルートで `python scripts/render_images.py` を実行して再生成する。KiCad 10とChromeを使用し、層順・ミラー・寸法はスクリプト内で指定する。共通3Dモデルは既定で隣の `PCB_Rule` を参照する。 両面配線図はF.Cu、B.Cuの順で指定し、裏面の銅箔を上に描く。
- ブラウザー用3Dビューア（`case/viewer/index.html`）のモデルは、`python scripts/build_viewer_models.py` で再生成する。STEPの変換には `cadquery-ocp`、基板の変換にはKiCad 10の `kicad-cli` を使う。共通3Dモデルは既定で隣の `PCB_Rule` を参照する。
- 手はんだ実装図は `python -m pip install reportlab` の後、`python scripts/render_hand_solder.py` で再生成する。現在の設定はRev1用で、表題欄がRev2の `pcb/` では止まる。Rev2の図を作るときは、手はんだBOMを用意してスクリプトの版と日付を変える。現行PCBと手はんだBOMを参照し、KiCad 10付属PythonとChromeで基板図を出力する。
- ケース組立STEPと干渉検査記録は、`cadquery-ocp` 7.9.3を入れたPythonで `python scripts/build_case_assembly.py` を実行して再生成する。Rev1のPCBAとケース単体のSTEPを使う。Rev2で使うときは、Rev1の記録を上書きしないように入出力のファイル名を変える。
