# core/storage/paths.py
def original_pdf_path(document_id: str) -> str:
    return f"docs/{document_id}/original.pdf"

def final_json_path(document_id: str) -> str:
    return f"docs/{document_id}/outputs/final.json"
