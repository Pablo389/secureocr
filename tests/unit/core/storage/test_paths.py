from core.storage.paths import final_json_path, original_object_key


def test_original_object_key_uses_extension() -> None:
    assert original_object_key("doc-1", "pdf") == "docs/doc-1/original.pdf"
    assert original_object_key("doc-1", "png") == "docs/doc-1/original.png"
    assert original_object_key("doc-1", "jpeg") == "docs/doc-1/original.jpeg"


def test_final_json_path() -> None:
    assert final_json_path("doc-2") == "docs/doc-2/outputs/final.json"
