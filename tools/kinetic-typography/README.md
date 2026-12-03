# Kinetic Typography / Dev grade

SPDX-License-Identifier: CC-BY-4.0

状態: RECONSTRUCTED / LOCAL-SMOKE-TESTED / NOT-STABLE

「パリピ将門とMC藤原」の制作時の演出仕様をもとに再構築した独立ツール。元のR04実行コードではない。Core、PLI、CLIの既存契約は変更しない。

## 入出力・実行

Python 3、Pillow (RAQM)、FFmpeg (libx264/AAC) が必要。ローカルで `python renderer.py manifest.json` を実行する。例は manifest.example.json。相対パスは実行時の作業ディレクトリ基準。入力映像は事前に編集したものを渡し、背景は冒頭から再生・必要に応じてループ。start は音声とSRTの切り出し位置。出力は新規ファイルで、既存ファイルを上書きしない。ローカルCPUでフレーム生成・エンコードする。

## Asset Supply

フォント、楽曲、映像、字幕、利用者の実データを同梱しない。font は呼出側が解決した利用許諾のあるローカルファイルへの明示パス。Manifest Assetまたはユーザー端末のアプリ用正規供給を使用する。フォントベンダー、Adobe、Git等の正規配布元のライセンス・利用条件・配布範囲に従い、供給を委ねる。自動ダウンロード、Adobe連携、Manifest Asset resolver、権利認証は未実装。ネットワーク入力を渡さずローカル素材で使用すること。欠損フォントの暗黙置換なし。第三者のフォントを再配布しない。

## 責務

Meaning: 歌詞・演出意図。Vessel: Python描画。Bridge: Pillow/RAQM、FFmpeg、外部asset参照。Supply: 本索引、manifest例、検証記録。既存mainの scripts、atlantis_cli、help、tests、protonをディレクトリ一覧で確認し、同等の描画ツールは一覧上見当たらなかったため独立ディレクトリを提案。全文コード監査は未実施。

## 実装範囲

SRT順次処理、水平paltの指定、文字単位のIN/HOLD/OUT、Expo風補間、拡大・透明度、4拍目裏パルス、RGB背景合成。字形のbbox中心を利用。縦組み/vpal、複数書体選択、完全な光学補正、Back easing、グロー、元R04との画素一致、任意タイムラインのBPM位相調整は未検証または未実装。実行対象のパスと出力は信頼済みローカルManifestから供給する。入力検証・異常終了・リソース制限の強化は残課題。

## 検証 receipt (2026-12-03)

ローカルLinux、Pillow 12.3.0 (RAQM)、FFmpeg 7.1.5、ユーザー提供フォントと素材。103 BPM、start=13.610s、duration=60s、720x1280、24fps。ffprobe: H.264 1440 frames, AAC, 60.000s, 60422230 bytes。5秒間隔コンタクトシートを目視確認。終了時のdecoder pipe closeでBroken pipeログが出たがencoderは成功。原本R04同等性、音声同期の聴感、他OS、フォント互換、異常入力、自動テストは未確認。素材および動画は公開Gitに含めない。

Source code SHA-256: 75e5577ee797ca7b0be7932b38d3847a1987c8df7989d3c7c9f240f59dbb8de8
Base revision: 2932ae7659685a1fc7684f6baf194d5ea42d00e6
MAGI: bundle/core契約および3 Position Skill読取。正式resolverによるsource deck mountと全source監査は未実施（SOURCE-BLOCK for formal audit）。このreceiptは局所試験結果のみ。過去OAEは遡及生成しない。
