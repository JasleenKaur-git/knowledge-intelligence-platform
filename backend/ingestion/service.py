
"""Coordinate document validation, storage and text extraction."""

from datetime import datetime, timezone
from uuid import uuid4
import mimetypes

from supabase import Client

from backend.ingestion.validation import validate_uploaded_file
from backend.parsing.extractors import parse_document


STORAGE_BUCKET = "knowledge-documents"


def ingest_document(
    supabase: Client,
    user_id: str,
    knowledge_base_id: str,
    file_bytes: bytes,
    file_name: str,
    relative_path: str | None = None,
) -> dict:
    """Validate, store and parse one document."""

    # Validate the file before creating database records.
    file_info = validate_uploaded_file(
        file_bytes,
        file_name,
        relative_path,
    )

    # Confirm that the knowledge base belongs to this user.
    knowledge_base = (
        supabase.table("knowledge_bases")
        .select("id")
        .eq("id", knowledge_base_id)
        .eq("user_id", user_id)
        .maybe_single()
        .execute()
    )

    if not knowledge_base or not knowledge_base.data:
        raise PermissionError("Knowledge base not found.")

    document_id = str(uuid4())

    # Preserve the folder structure inside the document's storage directory.
    storage_path = (
        f"{user_id}/{knowledge_base_id}/"
        f"{document_id}/{file_info['relative_path']}"
    )

    document_created = False
    job_created = False

    try:
        # Create the document record.
        supabase.table("documents").insert({
            "id": document_id,
            "knowledge_base_id": knowledge_base_id,
            "user_id": user_id,
            "file_name": file_info["file_name"],
            "file_type": file_info["file_type"],
            "file_size": file_info["file_size"],
            "file_hash": file_info["file_hash"],
            "storage_path": storage_path,
            "processing_status": "pending",
        }).execute()

        document_created = True

        # Create a processing job for this document.
        job = supabase.table("ingestion_jobs").insert({
            "document_id": document_id,
            "status": "pending",
        }).execute()

        job_created = True

        # Upload the original file to private Supabase Storage.
        mime_type = (
            mimetypes.guess_type(file_info["file_name"])[0]
            or "application/octet-stream"
        )

        supabase.storage.from_(STORAGE_BUCKET).upload(
            storage_path,
            file_bytes,
            file_options={
                "content-type": mime_type,
                "upsert": "false",
            },
        )

        # Mark the document as being processed.
        supabase.table("documents").update({
            "processing_status": "processing",
        }).eq("id", document_id).execute()

        supabase.table("ingestion_jobs").update({
            "status": "processing",
            "started_at": datetime.now(timezone.utc).isoformat(),
        }).eq("document_id", document_id).execute()

        # Extract text and metadata.
        parsed_document = parse_document(
            file_bytes,
            file_info["file_name"],
        )

        # Parsing is complete. Chunking and embeddings come later.
        supabase.table("documents").update({
            "processing_status": "parsed",
        }).eq("id", document_id).execute()

        supabase.table("ingestion_jobs").update({
            "status": "completed",
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }).eq("document_id", document_id).execute()

        return {
            "document_id": document_id,
            "file_name": file_info["file_name"],
            "relative_path": file_info["relative_path"],
            "file_size": file_info["file_size"],
            "file_hash": file_info["file_hash"],
            "storage_path": storage_path,
            "status": "parsed",
            "parsed_document": parsed_document,
        }

    except Exception as error:
        # Record failures so unsuccessful uploads are visible.
        if document_created:
            supabase.table("documents").update({
                "processing_status": "failed",
            }).eq("id", document_id).execute()

        if job_created:
            supabase.table("ingestion_jobs").update({
                "status": "failed",
                "error_message": str(error)[:500],
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }).eq("document_id", document_id).execute()

        raise
