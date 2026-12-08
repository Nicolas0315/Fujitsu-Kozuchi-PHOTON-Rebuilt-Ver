# 推論制御に応用できる回路研究

## 最初の実験を再現する

6ビット入力に対する5個の二次式と、同じ写像を計算する6個のANDゲートを持つ回路を、C++17で個別に実装した。リポジトリのルートで次のコマンドを実行すると、モデルやGPUを用意せずに全64入力を照合できる。

```sh
c++ -std=c++17 -O2 research/quadratic_oracle.cpp -o /tmp/photon-quadratic-oracle
/tmp/photon-quadratic-oracle
```

成功時は `64 inputs x 5 outputs matched` を表示して終了コード0を返す。不一致時は最初の入力（最下位ビットが x1）、出力番号、期待値と実際の値を表示して1を返す。式の出典は [Obuchi, Six AND Gates Beat Seven（固定版）](https://github.com/ObuchiYuki/quadratic-mc-gap/tree/ec22ac162020a7700d32292a7115a87e0177fcd1)。

この実験で確認できるのは2つの計算経路の等価性である。原著の最小ゲート数の証明は出典を参照されたい。推論制御で候補の経路を比較する際には、全出力の一致を合格条件にできる。原著の計算量モデルではXORのコストはゼロで、実機のレイテンシやPHOTONの生成品質は別に測定する必要がある。

## 関連する5件と応用条件

| 研究 | 推論エンジンで検討できる課題 |
| --- | --- |
| [bilinear-mc-gap](https://github.com/ObuchiYuki/bilinear-mc-gap) | 対象演算が有限体 F₂ 上の双線形写像なら、ANDの段数を変えた回路の比較に使える。通常の量子化行列積への適用には、演算の対応付けが必要になる。 |
| [demorgan-probabilistic-degree](https://github.com/ObuchiYuki/demorgan-probabilistic-degree) | 制御条件をDe Morgan論理式で表せる場合、確率的多項式による近似判定を厳密判定と照合する。判定の不一致率と生成結果への影響は個別に測る。 |
| [fourier-bounded-depth](https://github.com/ObuchiYuki/fourier-bounded-depth) | 有限アーベル群のフーリエ変換を使う経路があれば、浅い線形回路の配線数と、実装が要するデータ移動量の関係を調べられる。 |
| [syntactic-parity-bp-lower-bounds](https://github.com/ObuchiYuki/syntactic-parity-bp-lower-bounds) | 各経路で入力を一度まで読む制御器を検討する際に、必要な状態数を考察する資料となる。下界は条件付きで、対象の分岐モデルとの対応も要確認。 |
| [watson-binary-rank](https://github.com/ObuchiYuki/watson-binary-rank) | 特定の0–1行列のテンソル冪について、1の位置を重複なく長方形に分解する問題を扱う。この形式でマスクを保持する場合に適用を検討できる。 |

5件は設計上の候補であり、上の実行コマンドが検証するのは最初の6ビット回路だけである。
