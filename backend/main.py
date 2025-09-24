from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from azure.storage.blob import BlobServiceClient
from pymongo import MongoClient
from dotenv import load_dotenv
from typing import Union

import os
load_dotenv()

app = FastAPI()

azure_connection_string = os.getenv("AZURE_CONNECTION_STRING")
azure_container_name = os.getenv("AZURE_CONTAINER_NAME")
blob_service_client = BlobServiceClient.from_connection_string(azure_connection_string)
container_client = blob_service_client.get_container_client(azure_container_name)

# MongoDB setup
'''
mongo_db_uri = os.getenv("MONGO_CONNECTION_URL") 
mongo_client = MongoClient(mongo_db_uri)
db = mongo_client["your_db_name"]
beers_collection = db["beers"]
'''
@app.post("/upload/")
async def upload_file(container: str = Form(...),file: UploadFile = File(...)):
    try:
        # Upload file to Azure Blob Storage
        blob_client = container_client.get_blob_client(file.filename)
        file_content = await file.read()
        blob_client.upload_blob(file_content, overwrite=True)
        file_url = f"https://{blob_service_client.account_name}.blob.core.windows.net/{azure_container_name}/{file.filename}"

        # Save URL in MongoDB
        #beers_collection.insert_one({"file_url": file_url})

        return {"file_url": file_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}