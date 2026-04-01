import pandas as pd
from io import BytesIO
from fastapi import UploadFile


async def parse_csv(file: UploadFile):
    await file.seek(0)
    file_content = await file.read()
    df = pd.read_csv(BytesIO(file_content))
    print(df.to_dict(orient="list"))
    return df.to_dict(orient="list")
