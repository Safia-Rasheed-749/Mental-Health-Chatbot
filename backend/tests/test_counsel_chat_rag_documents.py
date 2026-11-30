from app.ai.counsel_chat.rag_documents import (
    COUNSEL_CHAT_PROCESSED,
    load_counsel_chat_documents,
)


def test_counsel_chat_documents_load_from_dataset_directory():
    assert COUNSEL_CHAT_PROCESSED.is_file()

    documents = load_counsel_chat_documents()

    assert documents
    assert all(document.metadata["source"] == "counsel_chat" for document in documents)
