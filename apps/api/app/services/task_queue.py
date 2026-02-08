from queue import Queue
from threading import Thread, Event
from typing import Callable, Any


class TaskQueue:
    def __init__(self) -> None:
        self.queue: Queue[Callable[[], Any]] = Queue()
        self.worker = Thread(target=self._run, daemon=True)
        self.worker.start()

    def _run(self):
        while True:
            task = self.queue.get()
            try:
                task()
            finally:
                self.queue.task_done()

    def enqueue(self, fn: Callable[[], Any]) -> None:
        self.queue.put(fn)

    def run_sync(self, fn: Callable[[], Any]) -> None:
        done = Event()

        def wrapped():
            try:
                fn()
            finally:
                done.set()

        self.enqueue(wrapped)
        done.wait()


queue = TaskQueue()
