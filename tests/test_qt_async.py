"""
Notolog Editor
An open-source Markdown editor built with Python.

File Details:
- Purpose: Contains unit and integration tests for the related functionality.

Repository: https://github.com/notolog/notolog
Website: https://notolog.app
PyPI: https://pypi.org/project/notolog

Author: Vadim Bakhrenkov
Copyright: 2024-2026 Vadim Bakhrenkov
License: MIT License

For detailed instructions and project information, please see the repository's README.md.
"""

import asyncio

from notolog.async_highlighter import AsyncHighlighter

import pytest
import pytest_asyncio


class TestQtAsync:

    @pytest_asyncio.fixture
    async def async_highlighter_obj(self):
        return AsyncHighlighter(callback=lambda check: check)

    @pytest_asyncio.fixture
    async def cleanup_tasks(self):
        yield
        # Cancel and clean up all pending asyncio tasks
        for task in asyncio.all_tasks():
            if task is not asyncio.current_task():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

    @pytest.mark.asyncio
    async def test_rehighlight_slot_caps_pending_work(self, mocker, async_highlighter_obj, cleanup_tasks):
        mock_rehighlight = mocker.patch.object(async_highlighter_obj, 'rehighlight_task_callback')
        assert not async_highlighter_obj.rehighlight_tasks

        # The Qt slot schedules work. Observe the queue after its callbacks run.
        for _ in range(8):
            async_highlighter_obj.rehighlight_in_queue()
        await asyncio.sleep(0)

        tasks = async_highlighter_obj.rehighlight_tasks.copy()
        assert len(tasks) == 3
        await asyncio.wait_for(asyncio.gather(*tasks), timeout=2)
        assert mock_rehighlight.call_count == 3
        mock_rehighlight.assert_has_calls([mocker.call(task) for task in tasks], any_order=True)
