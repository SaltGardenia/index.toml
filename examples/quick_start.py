from index_toml import load

index = load("index.toml")
assert index["schema_version"] == "2.0.0"

package = next(row for row in index["packages"] if row["id"] == "index.toml")
layer = next(row for row in index["layers"] if row["id"] == package["layer"])
print(f"index.toml -> {layer['id']} ({layer['path']})")
assert package["path"] == f"{layer['path']}/index.toml"
