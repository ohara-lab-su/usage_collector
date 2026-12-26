# usage_collector

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/usage_collector/en/index.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/usage_collector/ja/index.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fusage_collector-181717?logo=github)](https://github.com/ohara-lab-su/usage_collector/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/usage_collector/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

PyPI Stats と Google Analytics 4（GA4）の利用統計を取得し、日別CSVとして蓄積・解析・可視化するPythonライブラリです。Python API、CLI、PySide6 GUI、運用リポジトリ向けの実行スクリプト・GitHub Actionsテンプレートを提供します。

**Python 3.10以上。** 開発版 `0.0.1` からの運用例です。収集対象、認証情報、CSVは公開ライブラリと分けて管理します。

## 1. 設計と責務の分離

```text
【公開】usage_collector（ライブラリ）
  PyPI Stats API ── pypi.py ──┐
                              ├─ collection.py ─ csv_store.py ─ CSV
  GA4 Data API ─── ga4.py ────┘                            │
                                                          ▼
                          analysis.py ◀─ history.CSVHistory
                               │                          │
                               └── application.py / gui.py

  cli.py ─ install / run
     └─ scripts/ と templates/ からスクリプト・設定例・Actions例を配布

【非公開】usage_collector_data（利用者の運用リポジトリの一例）
  main：scripts/collect.py、scripts/plot.py、scripts/settings.yml、Actions
  data：data/pypi/*.csv、data/ga4/*.csv
  GitHub Secrets：GA4認証JSON／Variables：GA4プロパティID
```

ライブラリは**運用リポジトリ名を前提としません**。`usage_collector_data` は一つの構成例です。PyPI・GA4の取得ロジック、CSVの更新、Gitからの履歴取り込み、解析、GUIを別モジュールに分けています。ただし、**現行の `PyPICollector` / `GA4Collector` はCSVへの保存まで実行します**。データ取得と保存を完全に独立させた抽象ストレージAPIではありません。

Git同期は任意です。ローカルCSVを直接読み込む場合、Gitの設定や認証は不要です。公開ライブラリから非公開リポジトリへ自動アクセスする仕組みもありません。

## 2. 導入と必要環境

`pyproject.toml` に通常の依存関係として `requests`、`PyYAML`、`google-analytics-data`、`google-auth`、`matplotlib`、`PySide6` を定義しています。extrasは不要です。Git同期を使う場合は別途Gitが必要です。

```bash
python -m pip install .
usage_collector --help
python -m pytest -q tests
```

PyPIなどに配布済みのパッケージを使う場合は、配布元に応じて `pip install` の指定を変更します。GitHub上の公開ソースをインストールする例：

```bash
python -m pip install 'git+https://github.com/ohara-lab-su/usage_collector.git@main'
```

このURLは公開リポジトリの配置例です。利用するリポジトリの実際の公開状態を確認してください。開発中のライブラリを編集しながら使う場合は `python -m pip install -e .` も利用できます。

## 3. CLI：`install` と `run`

`usage_collector` は `pyproject.toml` の `[project.scripts]` で登録されたコマンドです。

```bash
usage_collector install scripts
usage_collector install collect
usage_collector install plot
usage_collector run collect --config scripts/settings.yml --output data
usage_collector run plot --data data
```

### `usage_collector install scripts`（推奨）

**カレントディレクトリ**に、利用者が編集・管理するための4ファイルを生成します。

```text
./
├── scripts/
│   ├── collect.py        # 収集アプリケーション
│   └── plot.py           # 履歴表示アプリケーション
├── config/
│   └── settings.yml      # 収集対象の設定例
└── collect.yml           # GitHub Actionsの配置用テンプレート
```

`collect.yml` は手動で `.github/workflows/collect.yml` に配置します。**既存ファイルが一つでもある場合、4ファイルとも作成せず終了**します。既存の設定やスクリプトを上書きしません。テンプレートのスクリプトは実行可能な通常のPythonファイルで、編集して利用できます。

`install collect` と `install plot` はカレントディレクトリへ `collect.py` と `plot.py` を個別にコピーし、既存ファイルを保護します。
`run collect` と `run plot` は同じ同梱スクリプトをコピーせずに実行します。
既定の設定パスはスクリプトの場所に依存するため、同梱版では `--config` と出力先を明示します。

### 収集コマンド

```bash
usage_collector run collect --source pypi --config scripts/settings.yml --output data
usage_collector run collect --config scripts/settings.yml --source ga4 --ga4-days 3 --output data
usage_collector run collect --config scripts/settings.yml --source all --output data

python scripts/collect.py --source pypi --config scripts/settings.yml --output data
python scripts/collect.py --source ga4 --ga4-days 3 --output data
```

`--source` は `pypi`、`ga4`、`all`、`--ga4-days` は1以上の整数です。
`ga4` と `all` はプロパティIDがないとエラーになります。PyPIだけなら `--source pypi` を指定します。
Python APIでは `make_collectors(..., skip_unconfigured_ga4=False)` で未設定のGA4を省けます。
`--output` はCSVの親ディレクトリです。

### 表示コマンド

```bash
usage_collector run plot --data data
usage_collector run plot --data data --save figure.png
usage_collector run plot --data data --refresh --config scripts/settings.yml

python scripts/plot.py --data data
python scripts/plot.py --data fetched --branch data --fetch
```

`--refresh` はAPIから再収集し、`--fetch` はGitから履歴を取得します。どちらも同梱版とコピー先で使えます。
`--fetch` はスクリプトの親ディレクトリの一つ上をリポジトリとして扱い、同名のCSVを上書きします。
手元のCSVを表示するだけなら両方とも不要です。

## 4. 設定ファイル

```yaml
pypi:
  packages:
    - example-package
    - another-package

ga4:
  property_id: null
```

`pypi.packages` は対象パッケージ名の配列です。`ga4.property_id` はGA4の数値プロパティIDで、環境変数 `GA4_PROPERTY_ID` が設定されていれば**環境変数を優先**します。秘密鍵をYAMLに書かないでください。

`Settings(path).load()` にはYAMLファイルのパスが必要です。ルートはマッピングにします。
収集スクリプトで `--config` を省略すると、スクリプトと同じ場所の `settings.yml` を読みます。

## 5. PyPI Stats：収集内容と仕様

PyPI Stats公開APIを使用し、PyPIアカウントやAPIキーなしでダウンロード統計を取得します。エンドポイントは次の4種類です。

| CSV | API区分 | 内容 |
| --- | --- | --- |
| `pypi/overall.csv` | `overall` | `with_mirrors` と `without_mirrors` を別々に保存 |
| `pypi/python_major.csv` | `python_major` | Pythonメジャーバージョン別 |
| `pypi/python_minor.csv` | `python_minor` | Pythonマイナーバージョン別 |
| `pypi/system.csv` | `system` | OS区分別 |

取得先の形式は `https://pypistats.org/api/packages/{package}/{dimension}` です。CSVの列は次のとおりです。

```csv
date,package,category,downloads
2026-11-01,example-package,without_mirrors,42
```

系列ごとにファイルを分け、`date + package + category` が同じ行を更新します。
ミラーを除く集計には `without_mirrors` だけを使います。取得件数は行数です。
HTTPエラーは `raise_for_status()` から呼び出し元に伝わります。既定の取得処理に自動再試行はなく、
エラーが起きた系列の書き込み前に処理が止まります。先に更新した系列は戻りません。

## 6. GA4：認証と収集内容

GA4はGoogle Analytics Data APIを使用します。認証はGoogle公式クライアントの **Application Default Credentials（ADC）** に委ねます。ローカルのサービスアカウントJSONを利用する場合：

```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
export GA4_PROPERTY_ID=123456789
usage_collector run collect --config scripts/settings.yml --source ga4 --output data
```

Google CloudでData APIを利用できるようにし、サービスアカウントに対象GA4プロパティの読み取り権限を付与してください。サービスアカウントJSONはGitにコミットせず、公開リポジトリにも配置しません。GitHub Actionsのテンプレートでは、GitHub Secret `GOOGLE_CREDENTIALS_JSON` を実行時に一時ファイルへ書き出し、`GOOGLE_APPLICATION_CREDENTIALS` を設定します。`GA4_PROPERTY_ID` はGitHub Variableを参照します。**このテンプレートはWorkload Identity FederationではなくJSON鍵方式です。**

| CSV | GA4ディメンション | GA4指標 |
| --- | --- | --- |
| `ga4/daily.csv` | `date` | `sessions`, `activeUsers`, `screenPageViews` |
| `ga4/pages.csv` | `date`, `pagePath` | `screenPageViews` |
| `ga4/countries.csv` | `date`, `country` | `sessions`, `activeUsers` |
| `ga4/regions.csv` | `date`, `country`, `region` | `sessions`, `activeUsers` |
| `ga4/cities.csv` | `date`, `country`, `region`, `city` | `sessions`, `activeUsers` |
| `ga4/sources.csv` | `date`, `sessionSourceMedium` | `sessions` |
| `ga4/devices.csv` | `date`, `deviceCategory` | `sessions` |

GA4のAPIが返す `YYYYMMDD` はCSVでは `YYYY-MM-DD` に変換します。APIのページングは `row_count` に達するまで実行します。収集終了日は**実行日の前日**です。既存CSVがあれば通常 `--ga4-days`（デフォルト3日）分を再取得し、該当レポートのCSVがなければ**初回30日分**を取得します。GA4の遅延反映を考慮した直近日の再取得に対応しますが、古い履歴を自動的に全期間取得する機能ではありません。

**現行CSVにGA4プロパティID列はありません。** 複数プロパティを扱う場合は、必ず別の出力ディレクトリに保存してください。同じ `ga4/*.csv` に複数プロパティを混在させると、同じディメンションキーの行が上書きされます。

## 7. CSV履歴の更新・読み込み

`usage_collector.csv_store.merge_csv(path, rows, fields, keys)` は、指定キーに一致する既存レコードを置換し、その他の履歴を保持します。更新時は同一ディレクトリに一時ファイルを作り、`os.replace` で置換します。空の `rows` は既存CSVを消しません。

```python
from usage_collector.history import CSVHistory

history = CSVHistory("data")
pypi_rows = history.read("pypi", "overall")
ga4_rows = history.read("ga4", "daily")
print(history.exists(), len(pypi_rows), len(ga4_rows))
```

`CSVHistory.read(source, report)` はファイルが存在しない場合に空リストを返し、存在する場合は文字列値の辞書のリストを返します。`CSVHistory.exists()` は配下にCSVが一つでもあれば真です。**すべてのCSVが揃っているかを検査する機能ではありません。**

## 8. Python API：独自アプリケーションから使う

収集の組み合わせは `usage_collector.collection` のクラスで指定します。

```python
from usage_collector.collection import CollectionJob, PyPICollector, GA4Collector

job = CollectionJob({
    "pypi": PyPICollector(["example-package"], "data"),
    # "ga4": GA4Collector("123456789", "data", days=3),
})
result = job.collect()
print(result)  # {'pypi': 取得した行数}
```

設定から組み立てる場合：

```python
from usage_collector.settings import Settings
from usage_collector.collection import CollectionJob, make_collectors

settings = Settings("scripts/settings.yml").load()
collectors = make_collectors(settings, "data", source="all", ga4_days=3)
result = CollectionJob(collectors).collect()
```

`usage_collector.pypi.collect(packages, directory, session=None)` はCSVを更新し、行数を返します。
GA4で保存前の行を得るには `usage_collector.ga4.fetch(client, property_id, name, start_date, end_date)`
または `GA4ReportClient(client, property_id).fetch(name, start_date, end_date)` を使います。
PyPIにはHTTPセッション、GA4にはGoogle Analytics Data APIのクライアントを渡せます。

```python
from usage_collector.analysis import TimeSeries
from usage_collector.history import CSVHistory

rows = CSVHistory("data").read("pypi", "overall")
series = TimeSeries(rows).group(["package", "category"], "downloads",
                                start="2026-11-01", end="2026-11-30")
```

`TimeSeries.group(dimensions, metric, start=None, end=None)` はディメンションの組み合わせと日付ごとに数値を合計し、辞書を返します。CSVを直接加工したい開発者はGUIを経由する必要がありません。

## 9. GUI：PyPI・GA4の履歴を表示

```python
from usage_collector.history import CSVHistory
from usage_collector.application import AnalyticsApplication

AnalyticsApplication(CSVHistory("data")).show()
```

PySide6とMatplotlibでPyPIとGA4を別ウィンドウに表示します。地図表示には `world_countries.json` が必要です。
このファイルは公開ソースツリーに含まれていません。ローカルCSVの表示にはGit同期もGA4認証も不要です。
データの更新には収集スクリプトまたは `--refresh` を使います。

## 10. GitHub Actions：公開ライブラリと非公開データを分離する

保護された `main` と履歴用の `data` を分ける場合の構成例です。同梱設定には変更が必要です。

```text
usage_collector（Public）
  src/usage_collector/  README.md  tests/  pyproject.toml

usage_collector_data（Private）
  main（保護）
    scripts/collect.py
    scripts/plot.py
    scripts/settings.yml
    .github/workflows/collect.yml
  data
    data/pypi/*.csv
    data/ga4/*.csv
  Settings → Secrets: GOOGLE_CREDENTIALS_JSON
  Settings → Variables: GA4_PROPERTY_ID
```

同梱例の設定と、ブランチを分ける場合の手順は次のとおりです。

1. 非公開の運用リポジトリを用意します。ブランチを分ける場合は `main` と `data` を作成します。
2. 非公開リポジトリの作業ツリーで `usage_collector install scripts` を実行し、`scripts/settings.yml` の対象パッケージを設定します。
3. `collect.yml` を `.github/workflows/collect.yml` に配置します。同梱例の導入コマンドは `pip install usage_collector` です。配布元に合わせて変更します。
4. `GOOGLE_CREDENTIALS_JSON` をシークレットに登録します。プロパティIDは設定ファイルに指定するか、Actions変数 `GA4_PROPERTY_ID` を同名の環境変数に渡します。PyPIだけなら認証工程を外し、収集に `--source pypi` を指定します。
5. 同梱例は実行中のブランチに `data/` をコミットします。履歴を分ける場合は `origin/data` から別の作業ツリーを作り、その中の `data/` を出力先とし、そこでコミットとpushを行います。`contents: write` と対象ブランチの保護規則を確認します。
6. `workflow_dispatch` で実行し、意図したブランチにCSVが保存されたことを確認します。

同梱例の定期実行は `17 1 * * *`（UTC 01:17、日本時間10:17）です。認証用JSONはランナーの一時領域に置きます。
収集結果に変更があるときだけコミットしてpushします。

**公開リポジトリのActionsが非公開リポジトリを呼び出す設計ではありません。** 非公開側が公開ライブラリを通常の依存パッケージとして取得する構成です。したがって、ライブラリ取得のために非公開リポジトリのアクセストークンを公開側へ渡す必要はありません。

### 既存運用リポジトリを改名した場合

既存の `usage_collector` を `usage_collector_data` にリネームして運用設定を引き継いだ場合、通常のサービスアカウントJSONをGitHub Secretsに保存する方式では、Google側のサービスアカウントを再作成する必要はありません。ただし、**ワークフローのライブラリインストール先**は新しい公開 `usage_collector` に変更してください。GitHub Secrets・Variablesの実際の登録状況と、Actionsの実行結果は運用側で確認してください。

## 11. 非公開 `data` ブランチの履歴をローカルへ取得

運用側のテンプレート `scripts/plot.py` は、`--fetch` を付けた場合に限り `GitHistorySync` を実行します。

```bash
python scripts/plot.py --branch data --data fetched --fetch
python scripts/plot.py --data fetched
```

`GitHistorySync` は指定ブランチをfetchし、`FETCH_HEAD` の `data/` にあるCSVを相対パスどおりにコピーします。
同名ファイルの内容は置き換わります。行単位でのマージは収集時の処理です。
リポジトリの読み取り権限が必要です。作業ブランチは切り替わりません。

**既知の制約：** 過去の運用環境では、`origin/data` にCSVが存在するにもかかわらずGit同期が空ツリーと判定された事象がありました。現行実装のすべてのGit環境での正常動作は保証していません。CSVがローカルに存在する場合は `--fetch` を付けずに表示してください。`--fetch` が失敗した場合、リポジトリ、ブランチ、Git参照、CSVのパスを切り分けてください。

## 12. 公開・運用上の注意

ソースコード、公開APIへのアクセス処理、設定例、Actionsのテンプレートは公開できます。一方、GA4の国・地域・都市別統計、流入元、ページ別アクセス数などの**実データは非公開運用側に保存**してください。公開ライブラリ側のGit履歴に実データや秘密鍵が過去にコミットされていないかも確認が必要です。現在のブランチから削除しただけでは過去のGit履歴は消えません。

公開用の設定例に本物のGA4プロパティIDや秘密鍵を埋め込む必要はありません。収集結果は日別CSVであり、利用者を個別に識別するアクセスログではありませんが、研究室の運用統計として公開可否を判断してください。

## 13. 実装ファイルとテスト

| ファイル | 役割 |
| --- | --- |
| `collection.py` | `PyPICollector`、`GA4Collector`、`CollectionJob`、設定からの生成 |
| `pypi.py` | PyPI Stats APIの取得、HTTPエラーの通知、CSV更新 |
| `ga4.py` | GA4 Data APIの7レポート、ページング、CSV更新 |
| `csv_store.py` | キー付きCSVマージ、原子的ファイル置換 |
| `history.py` | `CSVHistory`、`GitHistorySync` |
| `settings.py` | YAML設定の読み込み |
| `analysis.py` | `TimeSeries` による日別集計 |
| `gui.py` / `application.py` | PySide6 GUIと起動用API |
| `cli.py` | `install` / `run` コマンド |
| `scripts/` | ライブラリ同梱の単独実行スクリプト |
| `templates/` | 運用リポジトリ向けの編集可能な雛形 |
| `tests/` | CLI、収集、CSV、Git同期、表示などのテスト |

```bash
python -m pytest -q tests
python -m compileall -q src/usage_collector
```

テストで確認できるのはローカルで再現した条件です。実際のGA4権限、GitHub ActionsのSecrets、保護ブランチへのアクセス、GitHubからのインストール、実運用のGit同期は、対象環境で別途確認してください。

## 14. 拡張の方向性と現状の制約

PyPIとGA4以外の収集元を追加する場合、既存の `CollectionJob` に `collect()` メソッドを持つ独自の収集クラスを登録できます。ただし、**`make_collectors` とCLIの `--source` は現在 `pypi` / `ga4` / `all` の固定選択**です。新しい収集元をCLIから扱うには、設定とコマンドの拡張が必要です。

現行のGA4 CSVはプロパティIDをキーに含めず、CSVの保存先はローカルファイルです。SQLite等のストレージ切替や複数GA4プロパティの単一CSV統合は未実装です。また、Git履歴の同期機能はCSVの**取得・同名ファイルの置換**であり、ライブラリ側がGitへpushするAPIではありません。Gitへのコミットとpushは運用側のActionsが担当します。

このように、ライブラリの機能と運用側の責務を明確に区別することで、利用者は収集対象、保存場所、実行スケジュール、可視化方法を自分の環境に合わせて変更できます。


## 15. 公開解析API（GUI非依存）

`PyPIAnalytics` と `GA4Analytics` はCSV履歴に対する読み取り専用の解析インターフェースです。GUIを起動せずにPythonから呼び出せます。集計結果は `{分類キーのtuple: {YYYY-MM-DD: float}}` です。

```python
from usage_collector.history import CSVHistory
from usage_collector.analytics_api import PyPIAnalytics, GA4Analytics

history = CSVHistory("data")
pypi = PyPIAnalytics(history)
print(pypi.downloads("overall", start="2026-10-01"))
ga4 = GA4Analytics(history)
print(ga4.report("countries", "sessions"))
print(ga4.report("pages", "screenPageViews"))
```

GUI拡張では `AnalyticsApplication(history).create_window("ga4")` でウィンドウを生成できます。Qtアプリケーションのイベントループは呼び出し側で管理してください。`AnalyticsApplication(history).show()` は従来どおりPyPIとGA4の2画面を起動します。

## 16. 配布テンプレートの単一化

`install scripts` と個別の `install collect`、`install plot` は同じ `src/usage_collector/scripts/` の原本をコピーします。
一括導入では `templates/` の設定とActionsの雛形も配置します。コピー後の編集はライブラリ本体に影響しません。

詳細は [日本語ドキュメント](index.md)、[English documentation](../en/index.md)、[導入](installation.md)、[クイックスタート](quickstart.md)、[API](api.md) を参照してください。


[導入](installation.md) · [クイックスタート](quickstart.md) · [API](api.md) · [English](../en/index.md)


```{toctree}
:maxdepth: 2
:caption: Contents

installation
quickstart
api
自動生成 API 一覧 </autoapi/usage_collector/index>
```
