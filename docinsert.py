# import basics
import os
import time
from dotenv import load_dotenv

load_dotenv()
# import pinecone
from pinecone import Pinecone, ServerlessSpec

# import langchain
from langchain_pinecone import PineconeVectorStore
from langchain_openai import OpenAIEmbeddings

#documents
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

pc = Pinecone(api_key=os.environ.get('PINECONE_API_KEY'))

index_name = 'test-index'

exisiting_indexes = [index_info["name"] for index_info in pc.list_indexes()]

print(exisiting_indexes)

if index_name not in exisiting_indexes:
    pc.create_index(
        name=index_name,
        dimension=3072,
        metric="cosine",
        spec=ServerlessSpec(cloud='aws',region="us-east-1")
    )
    while not pc.describe_index(index_name).status["ready"]:
        time.sleep(1)

index =pc.Index(index_name)

embeddings = OpenAIEmbeddings(
    model='text-embedding-3-large',
    api_key=os.environ.get('OPENAI_API_KEY')
)

vector_store = PineconeVectorStore(index=index,embedding=embeddings)


loader =PyPDFDirectoryLoader("documents/")

raw_documents =loader.load()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size =800,
    chunk_overlap=400,
    length_function=len,
    is_separator_regex=False
)

documents = text_splitter.split_documents(raw_documents)
# print(documents)

i=0
uuids =[]
while i<len(documents):
    i+=1
    uuids.append(f"id{i}")

vector_store.add_documents(documents=documents,ids =uuids)