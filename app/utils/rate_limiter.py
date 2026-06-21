from slowapi import Limiter
from slowapi.util import get_remote_address
import os

os.makedirs("data", exist_ok=True)

limiter = Limiter(key_func=get_remote_address)
