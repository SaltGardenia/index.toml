from index_toml_contracts import loads, schema


def test_installed_contract_reads_all_bundled_schemas() -> None:
    for version in ("1.0.0", "1.1.0"):
        document = loads(f'schema_version = "{version}"\nlayers = []\npackages = []\n')
        assert document["schema_version"] == version

    assert schema("2.0.0")["title"] == "Python package layout 2.0.0"
    document = loads(
        """schema_version = "2.0.0"

[[layers]]
id = "10-base"
path = "pkgs/10-base"

[[packages]]
id = "a-base"
layer = "10-base"
order = 0
path = "pkgs/10-base/a"
ecosystem = "pypi"
"""
    )
    assert document["schema_version"] == "2.0.0"
    assert document["layers"][0]["path"] == "pkgs/10-base"
    assert document["packages"][0]["path"] == "pkgs/10-base/a"
