from typing import List

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from helpers.csv_parser import parse_csv
from fastapi import UploadFile


async def text_splitter(file: UploadFile) -> List[str]:

    # Parsing documents to get content according to pages and source
    parsed_documents = await parse_csv(file=file)
    langchain_docs = []

    # print(parsed_documents)
    for doc in parsed_documents:
        langchain_docs.append(
            Document(
                page_content=str(doc),
            )
        )

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(langchain_docs)
    return chunks
