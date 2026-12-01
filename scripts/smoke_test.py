from openai import AzureOpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.storage.blob import BlobServiceClient
from app.config import settings as s

c = AzureOpenAI(azure_endpoint=s.aoai_endpoint, api_key=s.aoai_key, api_version=s.aoai_api_version)

r = c.chat.completions.create(model=s.chat_deployment,
    messages=[{"role": "user", "content": "Say OK"}], max_tokens=5)
print("chat:", r.choices[0].message.content)

r = c.chat.completions.create(model=s.judge_deployment,
    messages=[{"role": "user", "content": "Say OK"}], max_completion_tokens=50)
print("judge:", r.choices[0].message.content)

e = c.embeddings.create(model=s.embed_deployment, input="test")
print("embed dim:", len(e.data[0].embedding))

idx = SearchIndexClient(s.search_endpoint, AzureKeyCredential(s.search_key))
print("search indexes:", [i.name for i in idx.list_indexes()])

b = BlobServiceClient.from_connection_string(s.storage_conn_str)
print("blob:", b.get_container_client(s.storage_container).exists())