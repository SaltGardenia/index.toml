import shutil
from pathlib import Path

import pytest
from index_toml_adapter_cargo import CargoWorkspaceAdapter

FIXTURE = Path(__file__).parent / "fixtures/mixed-workspace"


@pytest.mark.parametrize("field", ["members", "exclude"])
@pytest.mark.parametrize("value", ['"abc"', "42", '["rust/app", 3]'])
def test_malformed_workspace_lists_are_diagnosed(tmp_path: Path, field: str, value: str) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "Cargo.toml").write_text(f"[workspace]\n{field} = {value}\n", encoding="utf-8")
    snapshot = CargoWorkspaceAdapter().discover(root)
    diagnostic, = snapshot.diagnostics
    assert diagnostic.code == "cargo_manifest_error"
    assert diagnostic.manifest == "Cargo.toml"
    assert field in diagnostic.message


def test_valid_member_and_exclude_globs_still_work(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    shutil.copytree(FIXTURE, root)
    snapshot = CargoWorkspaceAdapter().discover(root)
    assert not snapshot.diagnostics
    assert {member.path for member in snapshot.members} == {"rust/app", "rust/shared"}


def test_inherited_renamed_path_adds_implicit_workspace_member(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURE, root)
    (root / "Cargo.toml").write_text(
        '[workspace]\nmembers = ["rust/app"]\nresolver = "2"\n'
        '[workspace.dependencies]\nalias = { package = "shared", path = "rust/shared" }\n',
        encoding="utf-8",
    )
    manifest = root / "rust/app/Cargo.toml"
    member = manifest.read_text(encoding="utf-8").split("[build-dependencies]")[0]
    manifest.write_text(
        member + "[target.'cfg(unix)'.dev-dependencies]\nalias.workspace = true\n",
        encoding="utf-8",
    )
    snapshot = CargoWorkspaceAdapter().discover(root)
    assert not snapshot.diagnostics
    assert {member.path for member in snapshot.members} == {"rust/app", "rust/shared"}
    edge, = snapshot.dependencies
    assert (edge.target, edge.declaration, edge.condition, edge.manifest) == (
        "rust/shared", "alias", "cfg(unix)", "Cargo.toml",
    )
