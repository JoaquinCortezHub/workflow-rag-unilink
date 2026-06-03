from support_assistant.chunking import chunk_document, chunk_documents
from support_assistant.documents import Document


def test_chunk_document_groups_paragraphs_until_max_size() -> None:
    document = Document(
        source="doc.txt",
        file_type="txt",
        text="Primer parrafo.\n\nSegundo parrafo.\n\nTercer parrafo.",
    )

    chunks = chunk_document(document, max_chars=35, overlap_chars=5)

    assert len(chunks) >= 2
    assert chunks[0].source == "doc.txt"
    assert chunks[0].file_type == "txt"


def test_chunk_documents_keeps_stable_ids_per_source() -> None:
    documents = [
        Document(source="a.txt", file_type="txt", text="A" * 20),
        Document(source="b.txt", file_type="txt", text="B" * 20),
    ]

    chunks = chunk_documents(documents, max_chars=10, overlap_chars=2)

    assert chunks[0].id == "a.txt::chunk-0000"
    assert any(chunk.id == "b.txt::chunk-0000" for chunk in chunks)


def test_chunk_document_prefers_structural_error_sections() -> None:
    document = Document(
        source="errores.txt",
        file_type="txt",
        text=(
            "3.2 Error: no se puede conectar con la base de datos\n"
            "Mensaje mostrado\nError de conexión.\n"
            "Solución\nRevisar parametros.\n\n"
            "3.3 Error: código de material duplicado\n"
            "Mensaje mostrado\nYa existe un material.\n"
            "Solución\nActualizar registro existente."
        ),
    )

    chunks = chunk_document(document, max_chars=500, overlap_chars=50)

    assert len(chunks) == 2
    assert chunks[0].text.startswith("3.2 Error")
    assert chunks[1].text.startswith("3.3 Error")


def test_chunk_document_rejects_invalid_overlap() -> None:
    document = Document(source="doc.txt", file_type="txt", text="contenido")

    try:
        chunk_document(document, max_chars=100, overlap_chars=100)
    except ValueError as exc:
        assert "overlap_chars" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
