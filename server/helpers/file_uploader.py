from core.s3 import s3
from core.exceptions import AppException


def upload_file_to_s3(key: str, content: bytes, content_type: str):
    try:
        s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": "casebot", "Key": key, "ContentType": content_type},
            ExpiresIn=60,
        )
    except Exception as e:
        raise AppException(message=f"Failed to upload file {e}")


def get_presigned_url_from_s3(key: str):
    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": "casebot", "Key": key},
            ExpiresIn=60,
        )
        return url
    except Exception as e:
        print(e)
        raise AppException(message=f"Failed to upload file {e}")


def get_file_from_s3(key: str):
    try:
        response = s3.get_object(Bucket="casebot", Key=key)
        file_content = response["Body"].read()
        content_type = response["ContentType"]
        return {"filename": key, "content_type": content_type, "content": file_content}
    except Exception as e:
        raise AppException(message=f"Failed to upload file {e}")
