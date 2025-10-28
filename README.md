# 漢字練習プリントメーカー

## 概要
Python + Tkinter で作成した漢字練習プリント作成アプリです。  
ユーザーが自由に問題を作成し、PDF 形式でプリントを出力できます。
マスや文字サイズが調整可能なので、小学校の低学年から大人まで幅広く使えます。

## 機能
- センテンス入力／ファイル読み込み／保存
- PDF 生成
- PDF プレビュー
- ヘッダー設定
- マスや文字サイズの調整

## インストール
Python 3.12 推奨

```bash
pip install -r requirements.txt
```

## 実行
```bash
python app.py
```

## ディレクトリ構成
```
kanji_practice_maker/
├─ app.py
├─ kanji_pdf.py
├─ config.ini
├─ texts/
│ └─ sample.txt
├─ fonts/
│ ├─ KleeOne-Regular.ttf
│ └─ OFL.txt
├─ README.md
├─ LICENSE.txt
└─ requirements.txt
```

## センテンス構文
- 改行区切り
- ()でマスの指定、()の内側がふりがな
- @でページ区切り、@の後ろに文字があった場合、それをヘッダーにする
- サンプル
```text
@一年生のかん字
(あお)い(そら)
(おお)きい(き)
@二年生のかん字
(いえ)に(かえ)る
(と)(けい)を(う)る
```

## フォントについて
- Klee One フォント (OFLライセンス) を使用しています
- フォント配布元: [Google Fonts – Klee One](https://fonts.google.com/specimen/Klee+One)
- 同梱ファイル: `fonts/KleeOne-Regular.ttf`, `fonts/OFL.txt`

## ライセンス
- アプリ本体: MITライセンス
- フォント (Klee One): Open Font License (OFL)
  （`fonts/OFL.txt` を同梱）
