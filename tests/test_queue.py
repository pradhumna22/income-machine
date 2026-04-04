# tests/test_queue.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from db.queue import TaskQueue

@pytest.fixture
def q(tmp_path):
    return TaskQueue(db_path=str(tmp_path / "test.db"))

def test_enqueue_and_dequeue(q):
    q.enqueue("trend_agent", {"date": "2026-04-04"})
    task = q.dequeue("trend_agent")
    assert task["agent"] == "trend_agent"
    assert task["payload"]["date"] == "2026-04-04"

def test_complete_task(q):
    q.enqueue("blog_agent", {"slug": "test-post"})
    task = q.dequeue("blog_agent")
    q.complete(task["id"])
    assert q.dequeue("blog_agent") is None

def test_retry_increments(q):
    q.enqueue("youtube_agent", {})
    task = q.dequeue("youtube_agent")
    q.retry(task["id"])
    task2 = q.dequeue("youtube_agent")
    assert task2["retries"] == 1

def test_max_retries_drops_task(q):
    q.enqueue("design_agent", {})
    for _ in range(3):
        task = q.dequeue("design_agent")
        q.retry(task["id"])
    assert q.dequeue("design_agent") is None
