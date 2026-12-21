import sys
from unittest.mock import MagicMock, patch

import pytest

from ui.rendering import (
    _delete_task,
    render_delete_button,
    render_loading_spinner,
    render_pagination,
    render_task,
    render_task_and_feedback,
    render_tasks,
)


def _passthrough_fragment(*args, **kwargs):
    def decorator(func):
        return func

    return decorator


@pytest.fixture
def rendering_module():
    """ui.rendering applies @st.fragment(...) at import time, so st.fragment
    must already be a passthrough decorator before the module is (re)imported."""
    with patch("streamlit.fragment", side_effect=_passthrough_fragment):
        sys.modules.pop("ui.rendering", None)
        import ui.rendering as module

        yield module
    sys.modules.pop("ui.rendering", None)


@pytest.fixture
def fake_session_state(monkeypatch):
    class SessionState(dict):
        def __getattr__(self, key):
            return self[key]

        def __setattr__(self, key, value):
            self[key] = value

    session = SessionState(
        {
            "settings": {
                "LANGUAGE": "English",
                "TIMEZONE": "Europe/Berlin",
                "PAGE_SIZE": 5,
                "MODEL": "test-model",
            },
            "feedback_filter": False,
            "page_number": 1,
            "running": False,
        }
    )
    monkeypatch.setattr("streamlit.session_state", session)
    return session


def test_render_tasks_shows_no_tasks_message(fake_session_state):
    fake_session_state["task_list"] = []
    container = MagicMock()

    with patch("ui.rendering.st") as mock_st:
        mock_st.session_state = fake_session_state
        render_tasks(container)

        mock_st.info.assert_called_once()


def test_render_tasks_renders_each_task(fake_session_state):
    fake_session_state["task_list"] = [
        {"id": 1, "text": "Task A", "time": "t1", "favorite": 0},
        {"id": 2, "text": "Task B", "time": "t2", "favorite": 0},
    ]
    container = MagicMock()

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.render_task_and_feedback"
    ) as mock_render:
        mock_st.session_state = fake_session_state
        mock_st.columns.return_value = [MagicMock(), MagicMock(), MagicMock()]
        render_tasks(container)

        assert mock_render.call_count == 2


def test_render_task_formats_timestamp_and_text():
    task = {"time": "2026-01-01T10:00:00Z", "text": "Do a thing"}

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.format_time", return_value="10:00:00"
    ):
        render_task(task, "Europe/Berlin")

        mock_st.code.assert_called_once_with(
            "10:00:00: Do a thing", language="log", wrap_lines=True
        )


def test_render_task_and_feedback_renders_controls_next_to_task(fake_session_state):
    task = {"id": 1, "text": "Task A", "time": "t1", "favorite": 0}
    cols = [MagicMock(), MagicMock(), MagicMock()]

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.render_task"
    ) as mock_task, patch("ui.rendering.render_feedback") as mock_feedback, patch(
        "ui.rendering.render_delete_button"
    ) as mock_delete:
        mock_st.session_state = fake_session_state
        render_task_and_feedback(cols, task, 0, "Europe/Berlin", is_even=True)

        mock_task.assert_called_once_with(task, "Europe/Berlin")
        mock_feedback.assert_called_once_with(0, task)
        mock_delete.assert_called_once_with(0, task)


def test_render_delete_button_wires_callback(fake_session_state):
    task = {"id": 7, "text": "Task A", "time": "t1", "favorite": 0}

    with patch("ui.rendering.st") as mock_st:
        mock_st.session_state = fake_session_state
        render_delete_button(2, task)

        kwargs = mock_st.button.call_args.kwargs
        assert kwargs["key"] == "delete_7_-2"
        assert kwargs["on_click"] is _delete_task
        assert kwargs["args"] == (task,)
        assert kwargs["disabled"] is False


def test_render_delete_button_disabled_while_running(fake_session_state):
    fake_session_state["running"] = True
    task = {"id": 7, "text": "Task A", "time": "t1", "favorite": 0}

    with patch("ui.rendering.st") as mock_st:
        mock_st.session_state = fake_session_state
        render_delete_button(0, task)

        assert mock_st.button.call_args.kwargs["disabled"] is True


def test_delete_task_callback_deletes_and_keeps_page(fake_session_state):
    task = {"id": 7}
    fake_session_state["task_list"] = [task, {"id": 8}]
    fake_session_state["page_number"] = 2

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.delete_task"
    ) as mock_delete:
        mock_st.session_state = fake_session_state
        _delete_task(task)

        mock_delete.assert_called_once_with(task)
        assert fake_session_state["page_number"] == 2


def test_delete_task_callback_steps_back_from_emptied_page(fake_session_state):
    task = {"id": 7}
    fake_session_state["task_list"] = [task]
    fake_session_state["page_number"] = 2

    with patch("ui.rendering.st") as mock_st, patch("ui.rendering.delete_task"):
        mock_st.session_state = fake_session_state
        _delete_task(task)

        assert fake_session_state["page_number"] == 1


def test_delete_task_callback_stays_on_first_page(fake_session_state):
    task = {"id": 7}
    fake_session_state["task_list"] = [task]

    with patch("ui.rendering.st") as mock_st, patch("ui.rendering.delete_task"):
        mock_st.session_state = fake_session_state
        _delete_task(task)

        assert fake_session_state["page_number"] == 1


def test_render_pagination_hidden_for_single_page(fake_session_state):
    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_task_count", return_value=3
    ):
        mock_st.session_state = fake_session_state
        render_pagination()

        mock_st.pills.assert_not_called()


def test_render_pagination_computes_ceiling_page_count(fake_session_state):
    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_task_count", return_value=12
    ):
        mock_st.session_state = fake_session_state
        mock_st.pills.return_value = "1"
        render_pagination()

        # 12 tasks / page_size 5 -> 3 pages (ceiling division)
        assert mock_st.pills.call_args.kwargs["options"] == ["1", "2", "3"]


def test_render_pagination_updates_page_and_reruns_on_change(fake_session_state):
    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_task_count", return_value=12
    ):
        mock_st.session_state = fake_session_state
        mock_st.pills.return_value = "2"
        render_pagination()

        assert fake_session_state["page_number"] == 2
        mock_st.rerun.assert_called_once()


def test_render_loading_spinner_generates_task_when_running(fake_session_state):
    fake_session_state["running"] = True
    fake_session_state["loading_spinner"] = MagicMock()

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.create_task"
    ) as mock_create_task:
        mock_st.session_state = fake_session_state
        render_loading_spinner()

        mock_create_task.assert_called_once()
        assert fake_session_state["running"] is False
        mock_st.rerun.assert_called_once()


def test_render_loading_spinner_noop_when_not_running(fake_session_state):
    fake_session_state["running"] = False

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.create_task"
    ) as mock_create_task:
        mock_st.session_state = fake_session_state
        render_loading_spinner()

        mock_create_task.assert_not_called()
        mock_st.empty.assert_called_once()


def test_render_model_download_progress_noop_when_ready(
    fake_session_state, rendering_module
):
    fake_session_state["model_ready"] = True

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_model_status"
    ) as mock_status:
        mock_st.session_state = fake_session_state
        rendering_module.render_model_download_progress()

        mock_status.assert_not_called()
        mock_st.progress.assert_not_called()


def test_render_model_download_progress_shows_bar_while_downloading(
    fake_session_state, rendering_module
):
    fake_session_state["model_ready"] = False

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_model_status",
        return_value={"status": "downloading", "completed": 5, "total": 10},
    ):
        mock_st.session_state = fake_session_state
        rendering_module.render_model_download_progress()

        mock_st.progress.assert_called_once()
        assert mock_st.progress.call_args[0][0] == 0.5
        mock_st.rerun.assert_not_called()
        assert fake_session_state["model_ready"] is False


def test_render_model_download_progress_shows_error(
    fake_session_state, rendering_module
):
    fake_session_state["model_ready"] = False

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_model_status", return_value={"status": "error"}
    ):
        mock_st.session_state = fake_session_state
        rendering_module.render_model_download_progress()

        mock_st.error.assert_called_once()
        mock_st.rerun.assert_not_called()


def test_render_model_download_progress_reruns_once_ready(
    fake_session_state, rendering_module
):
    fake_session_state["model_ready"] = False

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_model_status", return_value={"status": "ready"}
    ):
        mock_st.session_state = fake_session_state
        rendering_module.render_model_download_progress()

        assert fake_session_state["model_ready"] is True
        mock_st.rerun.assert_called_once()
        mock_st.progress.assert_not_called()


def test_render_model_download_progress_noop_when_backend_unreachable(
    fake_session_state, rendering_module
):
    fake_session_state["model_ready"] = False

    with patch("ui.rendering.st") as mock_st, patch(
        "ui.rendering.get_model_status", return_value=None
    ):
        mock_st.session_state = fake_session_state
        rendering_module.render_model_download_progress()

        mock_st.progress.assert_not_called()
        mock_st.rerun.assert_not_called()
