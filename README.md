# cana-riya.com

カナリヤ株式会社のコーポレートサイト（GitHub Pages）。

- 元のデザイン：Claudeのデザイン「カナリヤ株式会社 コーポレートLP」
- 各ページは `tools/build.py` でデザインの `*.dc.html` から書き出したもの（ビルド用ファイルはプロジェクトの共有フォルダ「カナリヤ_LP/site_preview_20261217」にある）

## ページ

| URL | 内容 |
| --- | --- |
| / | トップ |
| /company/ | 会社情報（会社概要・事業目的・公告の方法） |
| /koukoku/ | 決算公告（電子公告。登記するURL） |
| /privacy/ | プライバシーポリシー |
| /support/ | 応援メルマガのご案内（特定商取引法に基づく表記を含む。申込みは準備中） |
| /support-terms/ | 応援メルマガ利用規約（Stripeの支払いリンクで同意を求めるページ） |
| /members/ | メンバー紹介 |
| /oshimai-design/ /hajimari-design/ /tsumameru/ /workshop/ | 事業紹介（/fun-facility/ はトップからの導線を外し、残すか検討中） |

## 決算公告の更新

1. 貸借対照表のPDFを `koukoku/` に置く（例：`koukoku/2027-11.pdf`）
2. `koukoku/index.html` の `<ul class="kk-list">` の先頭に `<li>` を1行足す（書き方はファイル内のコメント参照）
3. 定時株主総会の終結の日後5年を経過する日まで掲載する
