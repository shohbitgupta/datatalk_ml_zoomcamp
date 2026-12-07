import json
import os
from urllib import request

PORT = os.getenv("PORT", "8081")
URL = f"http://localhost:{PORT}/2015-03-31/functions/function/invocations"
IMAGE_URL = "https://habrastorage.org/webt/yf/_d/ok/yf_dokzqy3vcritme8ggnzqlvwa.jpeg"

payload = json.dumps({"url": IMAGE_URL}).encode()
req = request.Request(URL, data=payload, headers={"Content-Type": "application/json"})
with request.urlopen(req, timeout=60) as resp:
    print(json.loads(resp.read()))
