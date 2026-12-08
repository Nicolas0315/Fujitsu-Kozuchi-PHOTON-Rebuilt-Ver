"""Compile and render one untrusted chat template in a supervised process."""
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys
import time

MAX_PATTERN = 256 * 1024
MAX_OUTPUT = 4 * 1024 * 1024
MAX_MEMORY = 256 * 1024 * 1024
MAX_DIAGNOSTIC = 512
TIMEOUT = 5.0


def render_bounded(pattern, extra, history, *, max_output=MAX_OUTPUT, max_memory=MAX_MEMORY,
                   timeout=TIMEOUT):
    try:
        import psutil
    except ImportError as exc:
        raise RuntimeError("chat template rendering requires psutil for memory supervision") from exc

    # Limit parent-side serialization separately from child-side evaluation.
    if len(history) > 512 or sum(len(message["content"]) for message in history) > MAX_OUTPUT:
        raise ValueError("chat history exceeds the template input budget")
    payload = json.dumps([pattern, extra, history], ensure_ascii=False).encode("utf-8")
    deadline = time.monotonic() + timeout
    # Use -E -P rather than -I so user site-packages remain importable without trusting CWD/PYTHONPATH.
    command = [sys.executable, "-E", "-P", str(Path(__file__).resolve()), str(max_output), str(max_memory)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as child:
        with ThreadPoolExecutor(max_workers=1) as pool:
            # Supervise while stdin is written, including on Windows where pipe writes may block.
            io = pool.submit(child.communicate, payload)
            try:
                process = psutil.Process(child.pid)
                while not io.done():
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise ValueError("chat template exceeded its time budget")
                    if process.memory_info().rss > max_memory:
                        raise ValueError("chat template exceeded its memory budget")
                    wait([io], timeout=min(remaining, 0.01))
            except psutil.NoSuchProcess:
                pass  # A fast renderer may already have exited.
            except psutil.Error as exc:
                raise ValueError("cannot supervise chat template memory") from exc
            finally:
                if not io.done() and child.poll() is None:
                    child.kill()
            output, err = io.result()
            if time.monotonic() > deadline:
                raise ValueError("chat template exceeded its time budget")
    if child.returncode == 2:
        raise ValueError("chat template exceeded its output budget")
    if child.returncode == 3:
        raise ValueError("chat template exceeded its memory budget")
    if child.returncode or len(output) > max_output:
        detail = err[:MAX_DIAGNOSTIC].decode("utf-8", "replace").strip() if err else ""
        if detail:
            raise ValueError(f"chat template rendering failed: {detail}")
        raise ValueError("chat template rendering failed")
    return output.decode("utf-8")


def worker(max_output, max_memory):
    if sys.platform.startswith("linux"):
        import resource
        _, hard = resource.getrlimit(resource.RLIMIT_AS)
        limit = max_memory if hard == resource.RLIM_INFINITY else min(max_memory, hard)
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))

    from jinja2.sandbox import ImmutableSandboxedEnvironment

    def raise_exception(message):
        raise ValueError(message)

    pattern, extra, history = json.load(sys.stdin.buffer)
    environment = ImmutableSandboxedEnvironment()
    environment.globals.update(raise_exception=raise_exception,
                               strftime_now=lambda fmt: datetime.now().strftime(fmt))
    pattern = re.sub(r"\{%-?\s*(?:end)?generation\s*-?%\}", "", pattern)
    template = environment.from_string(pattern)
    rendered = bytearray()
    for piece in template.generate(messages=history, tools=[], documents=[], add_generation_prompt=True,
                                   enable_thinking=False, **extra):
        remaining = max_output - len(rendered)
        if len(piece) > remaining:
            return 2
        encoded = piece.encode("utf-8")
        if len(encoded) > remaining:
            return 2
        rendered.extend(encoded)
    if extra.get("reasoning_effort") == "none" and rendered.endswith(b"<|end_message|>"):
        rendered.extend(b"<|message_model|><|content_text|>")
    if len(rendered) > max_output:
        return 2
    sys.stdout.buffer.write(rendered)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(worker(int(sys.argv[1]), int(sys.argv[2])))
    except MemoryError:
        sys.exit(3)
    except Exception as exc:
        message = f"{type(exc).__name__}: {exc}".encode("utf-8", "replace")[:MAX_DIAGNOSTIC]
        sys.stderr.buffer.write(message)
        sys.exit(1)
