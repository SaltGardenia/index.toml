import shutil
from pathlib import Path

import pytest
from index_toml_adapter_python import PythonWorkspaceAdapter

FIXTURE = Path(__file__).parent / "fixtures/mixed-workspace"


@pytest.mark.parametrize("field", ["members", "exclude"])
@pytest.mark.parametrize("value", ['"abc"', "42", '["python/app", 3]'])
def test_malformed_workspace_lists_are_diagnosed(tmp_path: Path, field: str, value: str) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "pyproject.toml").write_text(f"[tool.uv.workspace]\n{field} = {value}\n", encoding="utf-8")
    snapshot = PythonWorkspaceAdapter().discover(root)
    diagnostic, = snapshot.diagnostics
    assert diagnostic.code == "python_manifest_error"
    assert diagnostic.manifest == "pyproject.toml"
    assert field in diagnostic.message


def test_valid_member_and_exclude_globs_still_work(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    shutil.copytree(FIXTURE, root)
    snapshot = PythonWorkspaceAdapter().discover(root)
    assert not snapshot.diagnostics
    assert {member.path for member in snapshot.members} == {"python/app", "python/shared"}
    edge, = snapshot.dependencies
    assert (edge.target, edge.category) == ("python/shared", "runtime")


def test_inherited_sources_and_member_override(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURE, root)
    (root / "pyproject.toml").write_text(
        '[tool.uv.workspace]\nmembers = ["python/app", "python/shared"]\n'
        '[tool.uv.sources]\nIndex_Toml_Fixture_Shared = { path = "python/shared" }\n',
        encoding="utf-8",
    )
    member = root / "python/app/pyproject.toml"
    base = '[project]\nname = "index-toml-fixture-app"\n[project.optional-dependencies]\nui = ["Index_Toml_Fixture_Shared"]\n'
    member.write_text(base, encoding="utf-8")
    adapter = PythonWorkspaceAdapter()
    snapshot = adapter.discover(root)
    assert not snapshot.diagnostics
    assert [(edge.target, edge.category) for edge in snapshot.dependencies] == [("python/shared", "extra:ui")]
    member.write_text(base + '[tool.uv.sources]\nindex-toml-fixture-shared = { index = "mirror" }\n', encoding="utf-8")
    assert adapter.discover(root).dependencies == ()
