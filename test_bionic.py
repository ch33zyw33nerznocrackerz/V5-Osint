import json
import urllib.request
from config.settings import settings

payload = {
    "model": settings.model_name,
    "temperature": 0,
    "messages": [
        {
            "role": "user",
            "content": "Reply only with READY"
        }
    ]
}

request = urllib.request.Request(
    f"{settings.lm_studio_endpoint.rstrip('/')}/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json"
    },
    method="POST"
)

with urllib.request.urlopen(
    request,
    timeout=settings.lm_studio_timeout_seconds
) as response:

    result = json.loads(
        response.read().decode("utf-8")
    )

print(result)
print()
print(
    result["choices"][0]["message"]["content"]
)