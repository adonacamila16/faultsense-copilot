import pathlib
from azure.storage.blob import BlobServiceClient
from app.config import settings as s

cc = BlobServiceClient.from_connection_string(s.storage_conn_str).get_container_client(s.storage_container)
for p in pathlib.Path("data/raw").rglob("*"):
    if p.is_file():
        cc.upload_blob(p.relative_to("data/raw").as_posix(), p.read_bytes(), overwrite=True)
        print("uploaded", p)