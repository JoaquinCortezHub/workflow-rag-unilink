from pathlib import Path

from support_assistant.documents import clean_text, load_document


def test_clean_text_removes_repeated_spaces_and_replacement_chars() -> None:
    assert clean_text(" Error   de  conexi\uFFFDn\n\n\nServidor ") == "Error de conexin\n\nServidor"


def test_json_document_is_flattened_into_searchable_text(tmp_path: Path) -> None:
    path = tmp_path / "doc.json"
    path.write_text('{"titulo": "Error 502", "solucion": ["Reintentar", "Escalar"]}', encoding="utf-8")

    document = load_document(path)

    assert "titulo: Error 502" in document.text
    assert "- Reintentar" in document.text


def test_text_document_keeps_source_metadata(tmp_path: Path) -> None:
    path = tmp_path / "doc.txt"
    path.write_text("Primer bloque.\n\nSegundo bloque con informacion.", encoding="utf-8")

    document = load_document(path)

    assert document.source == "doc.txt"
    assert document.file_type == "txt"
    assert "Segundo bloque" in document.text
