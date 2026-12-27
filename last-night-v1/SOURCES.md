# 形と寸法の根拠

2026-12-27 参照。外部の形、画像、文字列を部品へ取り込んでいない。すべて数式と座標から生成。資料ページは比較・事実確認用で、説明文を再配布しない。博物館の作品画像は [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) でパブリックドメイン作品に適用される CC0 の公開画像のみを目視比較に使用。

|資料|確かめた範囲|部品への適用と限界|
|---|---|---|
|[博物館の食事形式解説](https://www.metmuseum.org/essays/the-roman-banquet)|三方の寝台と中央の食卓、横たわる習慣。一般例は3台で9人。より大きい例もある|三方の配置を採用。富裕層のローマの類例。13席と分割した低卓の配置は設計値|
|[1世紀の遺跡の食事空間](https://pompeiisites.org/en/archaeological-site/house-of-the-triclinium/)|79年の遺構と庭の夏用食事空間|地域や屋内外の条件が異なる。三方形式の比較に限る|
|[食事姿勢と杯](https://www.sefaria.org/Mishnah_Pesachim.10.1)・[薄焼きパンと苦菜](https://www.sefaria.org/Mishnah_Pesachim.10.3)|後代に成文化された慣習と、左側を下にする姿勢の解説|食べ方と品目の参考。当時の特定の献立・容器・席順の証明には使えない|
|[250118](https://www.metmuseum.org/art/collection/search/250118) 紀元前15頃～紀元60頃|赤い陶製双耳杯。高さ11.6 cm、径11.4 cm|脚、把手、胴の帯。起伏の文様は独自の繰返し|
|[250120](https://www.metmuseum.org/art/collection/search/250120) 紀元5～40頃|高さ12.1 cm、径13.4 cm、円筒状の別型|比較用。上の丸い器形と混ぜて平均しない|
|[250112](https://www.metmuseum.org/art/collection/search/250112) 1世紀|水さし、高さ20.7 cm、径11.5 cm|胴の最大径、首の比率。把手と帯の形は推定|
|[241498](https://www.metmuseum.org/art/collection/search/241498) 40～100年|油灯、高さ2.5 cm、全長10 cm|受け皿と突き出た口。芯と炎は独自寸法|
|[249232](https://www.metmuseum.org/art/collection/search/249232) 1～2世紀|寝台全体の寸法105.4 × 76.2 × 214.6 cm|長辺の尺度だけを参照。寝床の高さは推定|
|[247015](https://www.metmuseum.org/art/collection/search/247015) 紀元前50～40頃|壁の赤い区画と細帯|色の比較のみ|

上記以外の寸法・材料設定・光量はすべて設計値（ours）。単位 m。食卓高0.300、敷布長1.998、床高3.12、段数18、踏面0.286、壁厚0.36。人型は配置確認用。年代や特定の建物を断定しない。

## 実装と使用条件

|範囲|出所・条件|
|---|---|
|器、食物、建物、架構、検査人形、照明、生成模様|独自のコードと数値。外部データなし|
|形状計算、石材、描画、GLB出力|同リポジトリの[先行部品](https://github.com/clarityframework/bible-props/tree/4a074682b701fdf6e80a2fd08b445fb9dcbfe27e/jerusalem-street-1c-v1)で作った自作処理を調整。親リポジトリの権利条件に従う。全体に別途の再配布許諾は付けていない|
|[既存の工作用検査](https://github.com/clarityframework/bible-props/tree/3e5f7c58a73e2cc7b18207d894e499ba700982c3)|独立した検査時のみ。元の検査処理の変更・同梱なし|
|実行環境|NumPy、SciPy は BSD 系、Pillow は HPND、Embree は Apache-2.0。各自の実行環境を使用。ライブラリの再配布なし|
