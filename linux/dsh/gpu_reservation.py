"""Check ownership before an internal router hands over the GPUs."""
import json
import os
from pathlib import Path


def check_reservation(lock=Path(__file__).resolve().parents[1] / 'hardware/generated/GPU-LOCK'):
    try:
        owner = json.loads(lock.read_text()).get('owner')
    except FileNotFoundError:
        return
    except (OSError, ValueError, AttributeError):
        owner = None
    if not owner or owner != os.environ.get('LOCAL_LLM_TASK_OWNER'):
        raise RuntimeError('GPUs are reserved by another task or fault hold')
