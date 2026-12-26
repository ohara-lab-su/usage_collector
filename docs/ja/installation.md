# インストールと運用環境

[ホーム](index.md) · [English](../en/installation.md)

Python 3.10以上を用意し、公開リポジトリのルートで `python -m pip install .` を実行します。PySide6、matplotlib、requests、PyYAML、Google Analytics Data API関連ライブラリは通常の依存関係として導入されます。

運用用ディレクトリで `usage_collector install scripts` を実行すると、編集可能な `scripts/collect.py` と `scripts/plot.py`、`scripts/settings.yml`、`collect.yml` が生成されます。既存ファイルがあれば一括して中止します。

非公開の運用リポジトリに `.github/workflows/collect.yml` を配置します。
同梱例は `pip install usage_collector` で導入し、`data/` を実行中のブランチにコミットします。
保護された `main` と履歴用の `data` を分ける場合は、履歴用ブランチの作業先で
CSVの読み書きとコミットを行うよう、運用側のワークフローを変更してください。
対象ブランチに対する Actions の書き込み権限が必要です。

GA4プロパティに読み取り権限のあるサービスアカウントを用意し、
秘密鍵を含むJSONを Actions のシークレット `GOOGLE_CREDENTIALS_JSON` に登録します。
プロパティIDは非公開の `scripts/settings.yml` に指定するか、Actions の変数
`GA4_PROPERTY_ID` を収集ステップの同名環境変数に渡します。変数の登録だけでは渡りません。

ローカルではGoogle ADCを利用します。`GOOGLE_APPLICATION_CREDENTIALS` にJSON鍵のファイルパスを設定できます。秘密鍵はGitに追加しないでください。PyPI Statsの公開APIには認証不要です。
