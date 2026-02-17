import os
import hashlib
import pandas as pd
from pypdf import PdfReader

from document_registry import (
    register_document,
    remove_document,
    get_all_documents,
    document_exists
)

from vector_store import add_document, delete_by_file_hash


DOC_FOLDER = "storage/documents"


# 🔐 Generate SHA256 hash
def generate_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


# 📄 Extract text based on file type
def extract_text(filepath):
    file_ext = filepath.split(".")[-1].lower()

    # ----- PDF Handling -----
    if file_ext == "pdf":
        reader = PdfReader(filepath)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()

    # ----- CSV Handling -----
    elif file_ext == "csv":
        try:
            df = pd.read_csv(filepath)

            # Structured context for vector DB
            header_info = "Columns:\n" + ", ".join(df.columns) + "\n\n"

            # Add preview rows (avoid embedding entire huge CSV)
            preview_rows = df.head(100).to_string(index=False)

            return header_info + preview_rows

        except Exception:
            return ""

    return ""


# 🔄 Sync System
def sync_documents():
    os.makedirs(DOC_FOLDER, exist_ok=True)

    existing_files = os.listdir(DOC_FOLDER)
    registered = dict(get_all_documents())

    # ------------------------
    # ADD NEW FILES
    # ------------------------
    for file in existing_files:
        path = os.path.join(DOC_FOLDER, file)

        if not os.path.isfile(path):
            continue

        file_hash = generate_hash(path)

        if not document_exists(file_hash):
            text = extract_text(path)

            if not text.strip():
                continue

            add_document(
                text=text,
                metadata={
                    "filename": file,
                    "file_type": file.split(".")[-1]
                },
                file_hash=file_hash
            )

            register_document(
                file_hash=file_hash,
                filename=file,
                file_type=file.split(".")[-1]
            )

    # ------------------------
    # REMOVE DELETED FILES
    # ------------------------
    for file_hash, filename in registered.items():
        if filename not in existing_files:
            delete_by_file_hash(file_hash)
            remove_document(file_hash)
