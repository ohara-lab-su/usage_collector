from pathlib import Path

project = "usage_collector"
release = "0.0.2"
extensions = ["autoapi.extension", "myst_parser"]
root_doc = "index"


# 集計処理を実行せずに、公開クラスと関数をソースから抽出する。
autoapi_dirs = [str(Path(__file__).resolve().parents[1] / "src" / "usage_collector")]
autoapi_add_toctree_entry = False
autoapi_options = ["members", "undoc-members", "show-inheritance"]
autoapi_ignore = ["*/install-pyi.py", "*/scripts/*", "*/templates/*"]
html_theme = "sphinx_rtd_theme"
exclude_patterns = ["_build"]
