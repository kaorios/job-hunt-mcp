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
