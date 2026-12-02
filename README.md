### 実行コマンド

```
mise run inspect   # Inspectorを起動
mise run test      # テストを実行
mise run lint      # 型チェック
mise run fmt       # フォーマット修正
```

### 初期設定コマンド

```
mise use @latest
uv init --package .
```

### テストコマンド

```
uv run pytest

# 最初の失敗で止まる
uv run pytest -x

# 詳しく表示する
uv run pytest -v
```
