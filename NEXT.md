2026-12-27T16:00:28Z
6ce20cda
縦画面の60案の配置と各主役の計測を作成した。大判と再描画を確認中。
layouts-vertical-v1 内で make の後、python3 render.py work/mini 640 4 で一覧用の絵、python3 verify.py で照合。
python3 render.py work/chosen 1280 7 $(python3 -c 'from picks import choices;print(*choices)') で大判を作る。
次は拡大の再確認、使い方と検査結果をまとめ、python3 gallery.py を実行する。
