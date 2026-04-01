from sqlmodel import Session
from core.llm_client import client as LLMClient
from helpers.text_splitter import text_splitter
from repositories import vector_repo
from fastapi import BackgroundTasks, UploadFile
from core.exceptions import AppException
from openai import BadRequestError
from fastapi import HTTPException


async def process_and_store_embeddings(
    file: UploadFile,
    tenant_id: int,
    asset_id: int,
    session: Session,
):

    # File object is coming from case dependency that will be used by text splitter
    chunks = await text_splitter(file)
    chunk_processed = 0
    len_chunks = len(chunks)
    print(f"Total chunks to process: {len_chunks}")
    while chunk_processed < len_chunks:
        try:
            response = LLMClient.embeddings.create(
                model="gemini-embedding-001",
                input=[
                    chunk.page_content
                    for chunk in chunks[chunk_processed : chunk_processed + 100]
                ],
            )
            chunk_processed += 100
            print(f"Chunks processed: {chunk_processed}")

            vector_repo.upsert_vectors(
                chunks=chunks,
                tenant_id=tenant_id,
                asset_id=asset_id,
                response=response,
            )
            print(f"Vectors upserted for chunks")

        except Exception as e:
            raise AppException(message=e.body["message"], status_code=e.body["code"])

    # case_service.update_asset(
    #     asset_data=AssetUpdate(**{"status": "processed"}),
    #     asset_id=asset_id,
    #     session=session,
    # )

    return {"status": "success"}
