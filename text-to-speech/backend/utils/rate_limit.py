import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request
from config import RATE_LIMIT

hits = defaultdict(deque)

def rate_limit(request: Request):
    now = time.time()
    q = hits[request.client.host]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(429, "Too many requests. Wait a minute and try again.")
    q.append(now)
