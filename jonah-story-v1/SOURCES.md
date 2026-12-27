# 資料・寸法・許諾

2026年12月27日 UTC 確認。以下の「設計値」はすべて ours。資料で数値が確かめられたものだけを実測・公称値欄に挙げる。引用先の文や写真を材質に使っていない。図版は比較用のCC0写真１枚を同梱。

## 形の根拠

|対象と資料|資料から分かること・実測・公称値|この配置で決めたこと|
|---|---|---|
|[ヨッパ](https://www.britannica.com/place/Jaffa)、[1章3節](https://biblehub.com/text/jonah/1-3.htm)、[5節](https://biblehub.com/text/jonah/1-5.htm)|港から乗船し、下へ降りて眠る。岸の構造と寝床の場所を断定できる記述はない|港の石敷を海面上1.587 m、乗り板を3.074 m、寝ござを0.944 × 2.139 m。船底は独立した撮影用の空間|
|[原語 1章17節](https://biblehub.com/text/jonah/1-17.htm)、[2章5節](https://biblehub.com/text/jonah/2-5.htm)、[6節](https://biblehub.com/text/jonah/2-6.htm)|דג גדול（dāg gādōl）は「大きな魚」。くじらとは書かれていない。海草、山の根に相当する言葉がある。節番号はリンク先に従った|水面の基準高18.151 mと岩の形は比喩の造形。内部は解剖や魚種の想定を避け、ぬれた囲みと光の穴に絞った|
|[アッシリアの年代](https://www.metmuseum.org/essays/assyria-1365-609-b-c)、[ニネベ](https://www.britannica.com/place/Nineveh-ancient-city-Iraq)、[3章6節](https://biblehub.com/text/jonah/3-6.htm)|ニネベの首都化と大規模な整備は前704–681年の治世。前８世紀末と前７世紀にまたがる。王は席を離れ灰に座る|前８世紀の都市の作例。大路幅11.264 m、庭には空いた座、衣、厚さ最大約0.11 mの灰。後代の全市壁・宮殿の大きさを遡らせていない|
|[シカゴ大学 ISAC、OIP 38『Khorsabad, Part 1』](https://isac.uchicago.edu/publications/khorsabad-part-1-excavations-palace-and-city-gate)、第１章 Gate 7、特に図3〜5と本文|ホルサバードの発掘記録。石の腰板と張り出した台、石敷、白く仕上げた泥塗り、下の焼きれんがのアーチ。花文の破片は原位置不明|見えるアーチの半径2.601 m、起拱点4.271 m、塔幅4.871 m。手前に石の腰板、塔脇に土色のれんが。花文の位置と数、塔上の形は設計値。発掘図・写真は転載せず、観察事項と数値を比較紙に併記|
|[The Met 32.143.1](https://www.metmuseum.org/art/collection/search/322608) と [32.143.2](https://www.metmuseum.org/art/collection/search/322609)|前883〜859年頃のニムルドの守護像。牛の像は高さ313.7、幅67.3、奥行309.9 cm。前９世紀の別都市の例。翼と足の配置の比較に使用|横向きの浅浮彫を左右に設置。高さ3.137 m、幅3.092 m。遠景のシルエットのため片側４本脚。ニネベの当該門での出土を主張しない|
|[4章5節](https://biblehub.com/text/jonah/4-5.htm)、[6節](https://biblehub.com/text/jonah/4-6.htm)、[7節](https://biblehub.com/text/jonah/4-7.htm)、[8節](https://biblehub.com/text/jonah/4-8.htm) と [NC State Extension](https://plants.ces.ncsu.edu/plants/ricinus-communis/)|町の東、小屋、日陰、枯れ、熱い東風。ヘブライ語の植物名だけで種は決まらない。トウゴマは５〜11裂の掌状葉、歯のある縁|７裂を選択し、縮れと枝垂れで２状態を作った。柱の中心間2.332 × 1.628 m。風の下流は町の側の +Y|

## 壁の文字

|写した語の単位|元の場所|読み|意味・扱い|
|---|---|---|---|
|𒂍𒃲（É.GAL）|上記 OIP 38、印刷頁129、No. 2、玉座室の瓦礫の中の焼きれんが銘文、第４行頭。語形の照合に[辞書項目](https://en.wiktionary.org/wiki/𒂍𒃲)も参照|シュメール語の表記 e₂-gal。アッカド語 ēkallu。原文の連語中は ēkal|宮殿。刻んだのはこの１語だけ。原資料の２字を読んで自作のくさびで組んだ。向きは左から右。庭の壁に拡大して置いた場所と大きさは設計値。王名や架空の行を足していない|

## 入力と利用条件

- [32.143.1 の写真](https://images.metmuseum.org/CRDImages/an/web-large/DT879.jpg) は [館の方針](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) と [個別API](https://collectionapi.metmuseum.org/public/collection/v1/objects/322608) の Public Domain、CC0を確認。reference/32.143.1.jpg と比較紙に使用。32.143.2 も同じ公開条件で目視のみ。他の研究文献・辞書・原語ページは事実の確認に限り、原文や図版を配布していない。
- [delivery-ships-v2](https://github.com/clarityframework/bible-props/tree/03a4a71a20ee3e1a0edfcfcc4fc503324279419d) の ships-v2/models/trader.glb が inputs/trader.glb。設計長18.6 m、甲板は水面上0.82 m。生成済みの同じ制作元の商船を再利用。静止姿勢、乗り板と交差する帆の操作綱 sheet は外した。既存の船への新規の再許諾はない。
- [既存の組立・検査コード](https://github.com/clarityframework/bible-props/tree/696a43ac2ef94e5a8fb99c8de9d3cd0c20aed476/polish-paul-journeys-v1) から parts、mesh、glbout、preview、light、frames、validate とビルド設定を転用、調整。MITの表示を継承。新規の形、光、静止画、映像は手続き生成。コードの許諾は [LICENSE](LICENSE)。
- [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://scipy.org/) は BSD 系、[Pillow](https://pillow.readthedocs.io/en/stable/about.html#license) は HPND 系。描画に [Embree 4](https://github.com/RenderKit/embree) と検査に [OpenCV](https://opencv.org/license/) および [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) を使用。後３者は Apache 2.0。実行に [Node.js](https://github.com/nodejs/node/blob/main/LICENSE)（MITほか）、ビルドに [GCC](https://gcc.gnu.org/onlinedocs/libgomp/Copying.html)（GPL とランタイム例外）、GNU Make（GPL）。[FFmpeg](https://ffmpeg.org/legal.html) は libx264 有効版（GPL）、[x264](https://www.videolan.org/developers/x264.html) は GPL。比較紙の [Noto Sans CJK](https://github.com/notofonts/noto-cjk) は SIL OFL 1.1。ツール、フォント、ライブラリの本体は同梱しない。
