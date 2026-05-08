"""
Brute Force Simulator — Backend Module
=======================================
Provides hashing utilities and a threaded brute-force engine that
communicates results back to the caller via a queue.
"""

import hashlib
import itertools
import string
import threading
import time
import queue
from dataclasses import dataclass, field
from typing import Optional


# ─── Character-set helpers ────────────────────────────────────────────

CHARSETS: dict[str, str] = {
    "Lowercase (a-z)": string.ascii_lowercase,
    "Uppercase (A-Z)": string.ascii_uppercase,
    "Digits (0-9)": string.digits,
    "Special (!@#$%…)": "!@#$%^&*()-_=+[]{}|;:',.<>?/`~",
}


def build_charset(selected_names: list[str]) -> str:
    """Merge the chosen character pools into a single string."""
    return "".join(CHARSETS[name] for name in selected_names if name in CHARSETS)


def detect_required_charsets(password: str) -> list[str]:
    """Return the list of charset names required to cover every character in *password*."""
    needed: list[str] = []
    for name, chars in CHARSETS.items():
        if any(c in chars for c in password):
            needed.append(name)
    return needed


# ─── Hashing helpers ─────────────────────────────────────────────────

SUPPORTED_ALGORITHMS = ("MD5", "SHA-256")


def hash_password(password: str, algorithm: str = "SHA-256") -> str:
    """Return the hex-digest of *password* using the given algorithm."""
    algo = algorithm.upper().replace("-", "")
    if algo == "MD5":
        return hashlib.md5(password.encode()).hexdigest()
    elif algo in ("SHA256", "SHA-256"):
        return hashlib.sha256(password.encode()).hexdigest()
    raise ValueError(f"Unsupported algorithm: {algorithm}")


def total_combinations(charset_len: int, max_length: int) -> int:
    """Calculate total search-space size for lengths 1 … max_length."""
    return sum(charset_len ** length for length in range(1, max_length + 1))


# ─── Progress data ───────────────────────────────────────────────────

@dataclass
class BruteForceProgress:
    """Snapshot sent through the queue on every update tick."""
    attempts: int = 0
    current_attempt: str = ""
    speed: float = 0.0          # hashes / second
    elapsed: float = 0.0        # seconds
    found: bool = False
    result: Optional[str] = None
    total_space: int = 0
    finished: bool = False


# ─── Brute-force engine ──────────────────────────────────────────────

class BruteForceEngine:
    """
    Threaded brute-force engine.

    Usage
    -----
    >>> engine = BruteForceEngine(target_hash, charset, max_len, algorithm, q)
    >>> engine.start()          # non-blocking
    >>> engine.stop()           # request graceful stop
    """

    UPDATE_INTERVAL = 0.15  # seconds between queue updates

    def __init__(
        self,
        target_hash: str,
        charset: str,
        max_length: int,
        algorithm: str,
        progress_queue: queue.Queue,
    ):
        self.target_hash = target_hash.lower()
        self.charset = charset
        self.max_length = max_length
        self.algorithm = algorithm
        self.queue = progress_queue
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.total_space = total_combinations(len(charset), max_length)

    # ── public API ────────────────────────────────────────────────

    def start(self) -> None:
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    # ── internals ─────────────────────────────────────────────────

    def _run(self) -> None:
        attempts = 0
        start_time = time.perf_counter()
        last_update = start_time
        current = ""

        for length in range(1, self.max_length + 1):
            for combo in itertools.product(self.charset, repeat=length):
                if self._stop_event.is_set():
                    # User requested stop
                    self._send_progress(
                        attempts, current, start_time, finished=True
                    )
                    return

                candidate = "".join(combo)
                current = candidate
                attempts += 1

                candidate_hash = hash_password(candidate, self.algorithm)

                if candidate_hash == self.target_hash:
                    # ── match found ──
                    elapsed = time.perf_counter() - start_time
                    speed = attempts / elapsed if elapsed > 0 else 0
                    self.queue.put(
                        BruteForceProgress(
                            attempts=attempts,
                            current_attempt=candidate,
                            speed=speed,
                            elapsed=elapsed,
                            found=True,
                            result=candidate,
                            total_space=self.total_space,
                            finished=True,
                        )
                    )
                    return

                # periodic UI update
                now = time.perf_counter()
                if now - last_update >= self.UPDATE_INTERVAL:
                    self._send_progress(attempts, current, start_time)
                    last_update = now

        # Exhausted the entire search space without a match
        self._send_progress(attempts, current, start_time, finished=True)

    def _send_progress(
        self,
        attempts: int,
        current: str,
        start_time: float,
        *,
        finished: bool = False,
    ) -> None:
        elapsed = time.perf_counter() - start_time
        speed = attempts / elapsed if elapsed > 0 else 0
        self.queue.put(
            BruteForceProgress(
                attempts=attempts,
                current_attempt=current,
                speed=speed,
                elapsed=elapsed,
                found=False,
                result=None,
                total_space=self.total_space,
                finished=finished,
            )
        )
