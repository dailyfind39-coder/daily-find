import json
import os
import time
import uuid
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.files.storage import Storage


class VercelBlobStorage(Storage):
    api_url = "https://vercel.com/api/blob"

    def __init__(self):
        self.token = os.environ.get("BLOB_READ_WRITE_TOKEN", "")
        self.store_id = os.environ.get("BLOB_STORE_ID", "").removeprefix("store_")
        if not self.token or not self.store_id:
            raise RuntimeError(
                "Set BLOB_READ_WRITE_TOKEN and BLOB_STORE_ID to use Vercel Blob storage."
            )

    def _api_headers(self):
        return {
            "Authorization": f"Bearer {self.token}",
            "x-api-version": "13",
            "x-vercel-blob-store-id": self.store_id,
        }

    def _blob_url(self, name):
        encoded_name = quote(name, safe="/")
        return f"https://{self.store_id}.public.blob.vercel-storage.com/{encoded_name}"

    def _open(self, name, mode="rb"):
        request = Request(self._blob_url(name), method="GET")
        with urlopen(request, timeout=30) as response:
            return ContentFile(response.read(), name=name)

    def _save(self, name, content):
        body = b"".join(content.chunks())
        query = urlencode({"pathname": name})
        request = Request(
            f"{self.api_url}/?{query}",
            data=body,
            method="PUT",
            headers={
                **self._api_headers(),
                "x-api-blob-request-id": f"{self.store_id}:{time.time_ns()}:{uuid.uuid4().hex}",
                "x-api-blob-request-attempt": "0",
                "x-vercel-blob-access": "public",
                "x-add-random-suffix": "1",
                "x-content-type": getattr(content, "content_type", None)
                or "application/octet-stream",
            },
        )
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read())
        return result["pathname"]

    def delete(self, name):
        request = Request(
            f"{self.api_url}/delete",
            data=json.dumps({"urls": [self._blob_url(name)]}).encode("utf-8"),
            method="POST",
            headers={
                **self._api_headers(),
                "content-type": "application/json",
            },
        )
        with urlopen(request, timeout=30):
            pass

    def exists(self, name):
        request = Request(self._blob_url(name), method="HEAD")
        try:
            with urlopen(request, timeout=30):
                return True
        except HTTPError as error:
            if error.code == 404:
                return False
            raise

    def size(self, name):
        request = Request(self._blob_url(name), method="HEAD")
        with urlopen(request, timeout=30) as response:
            return int(response.headers["Content-Length"])

    def url(self, name):
        return self._blob_url(name)
