# Stone

Python 3で実装した、Stone風の小さなスクリプト言語インタプリタです。千葉滋さんの書籍『2週間でできる！スクリプト言語の作り方』のStoneに着想を得ていますが、この課題では学習しやすい独自のサブセットを定義しています。

## 実装している機能

- 整数・小数・文字列・真偽値・`null` のリテラル
- `let` による変数宣言と、既存変数への再代入
- `+ - * / %`、比較、等価、`and` / `or` / `not` 演算子
- `if` / `else`、`while`、ブロック
- `def` による関数定義、引数、再帰呼び出し、`return`
- `print(value)` による出力
- `#` と `//` から行末までのコメント
- 構文エラーと実行時エラーの行・列表示

クラス、オブジェクト、配列、モジュール読み込み、静的型検査は対象外です。

## 構文の概要

文はセミコロンで終えます。ブロックは `{}` で囲みます。

```stone
let answer = 6 * 7;

def greet(name) {
  return "Hello, " + name + "!";
}

if (answer == 42) {
  print(greet("world"));
}
```

`let` は新しい変数を宣言します。代入式は、現在または外側のスコープで宣言済みの変数にだけ行えます。条件式では `false`、`null`、数値の `0`、空文字列が偽として扱われます。

## 実行方法

リポジトリのルートから実行します。

```sh
python3 challenges/003-stone/main.py challenges/003-stone/examples/features.stone
python3 challenges/003-stone/main.py challenges/003-stone/examples/factorial.stone
```

依存パッケージはありません。

## ディレクトリ構成

- `main.py`: コマンドライン起動処理
- `stone_lang/lexer.py`: 字句解析
- `stone_lang/parser.py`: 再帰下降構文解析
- `stone_lang/ast_nodes.py`: ASTノード
- `stone_lang/interpreter.py`: 環境管理とAST評価
- `examples/`: 実行サンプル
