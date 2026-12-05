
import pytest

from task import Task
from runner import TaskRunner
from decorators import timer
from TaskLogger import TaskLogger


# ==========================================
# FIXTURES
# ==========================================

@pytest.fixture
def runner():
    return TaskRunner()


# ==========================================
# 1. TASK REGISTRATION
# ==========================================

def test_add_task(runner):
    task = Task("Email", lambda: "Sent")

    runner.add_task(task)

    assert len(runner.tasks) == 1
    assert runner.tasks[0] is task


def test_add_multiple_tasks(runner):
    tasks = [
        Task("Task 1", lambda: 1),
        Task("Task 2", lambda: 2),
        Task("Task 3", lambda: 3),
    ]

    for task in tasks:
        runner.add_task(task)

    assert len(runner.tasks) == 3
    assert list(runner.tasks) == tasks


# ==========================================
# 2. SUCCESSFUL EXECUTION
# ==========================================

def test_successful_task_execution(runner):
    @timer
    def sample_task():
        return "Completed"

    task = Task("Success", sample_task)
    runner.add_task(task)

    runner.run()

    assert task.status == "SUCCESS"
    assert task.result == "Completed"
    assert task.error is None
    assert task.execution_time >= 0


# ==========================================
# 3. FAILED EXECUTION
# ==========================================

def test_failed_task_execution(runner):
    @timer
    def failing_task():
        raise ValueError("Something went wrong")

    task = Task("Failure", failing_task)
    runner.add_task(task)

    runner.run()

    assert task.status == "FAILED"
    assert task.result is None
    assert isinstance(task.error, ValueError)
    assert str(task.error) == "Something went wrong"
    assert task.execution_time >= 0


# ==========================================
# 4. TIMER DECORATOR
# ==========================================

def test_timer_returns_result_and_time():
    @timer
    def sample():
        return 100

    result, execution_time = sample()

    assert result == 100
    assert execution_time >= 0


def test_timer_supports_arguments():
    @timer
    def add(a, b, multiplier=1):
        return (a + b) * multiplier

    result, execution_time = add(10, 20, multiplier=2)

    assert result == 60
    assert execution_time >= 0


def test_timer_records_time_on_exception():
    @timer
    def failing():
        raise RuntimeError("Failed")

    with pytest.raises(RuntimeError) as exc_info:
        failing()

    assert exc_info.value.execution_time >= 0


def test_timer_preserves_function_metadata():
    @timer
    def sample():
        """Sample function."""
        return True

    assert sample.__name__ == "sample"
    assert sample.__doc__ == "Sample function."


# ==========================================
# 5. MIXED EXECUTION
# ==========================================

def test_mixed_execution(runner):
    @timer
    def success():
        return "Done"

    @timer
    def failure():
        raise ValueError("Failed")

    task1 = Task("Success", success)
    task2 = Task("Failure", failure)
    task3 = Task("Success 2", success)

    runner.add_task(task1)
    runner.add_task(task2)
    runner.add_task(task3)

    runner.run()

    assert task1.status == "SUCCESS"
    assert task2.status == "FAILED"
    assert task3.status == "SUCCESS"


# ==========================================
# 6. GENERATOR TESTS
# ==========================================

def test_get_tasks_returns_generator(runner):
    runner.add_task(Task("One", lambda: 1))

    generator = runner.get_tasks()

    assert iter(generator) is generator


def test_generator_yields_all_tasks(runner):
    runner.add_task(Task("One", lambda: 1))
    runner.add_task(Task("Two", lambda: 2))

    generator = runner.get_tasks()

    assert next(generator).name == "One"
    assert next(generator).name == "Two"

    with pytest.raises(StopIteration):
        next(generator)


def test_generators_have_independent_states(runner):
    runner.add_task(Task("One", lambda: 1))
    runner.add_task(Task("Two", lambda: 2))

    g1 = runner.get_tasks()
    g2 = runner.get_tasks()

    assert next(g1).name == "One"
    assert next(g1).name == "Two"

    assert next(g2).name == "One"


# ==========================================
# 7. TASK LOGGER
# ==========================================

def test_logger_opens_and_closes_file(tmp_path):
    log_path = tmp_path / "tasks.log"

    logger = TaskLogger()
    logger.file_name = str(log_path)

    with logger as file:
        assert not file.closed
        file.write("Test entry\n")

    assert file.closed
    assert logger.file is None


def test_logger_appends_content(tmp_path):
    log_path = tmp_path / "tasks.log"

    logger = TaskLogger()
    logger.file_name = str(log_path)

    with logger as file:
        file.write("First entry\n")

    with logger as file:
        file.write("Second entry\n")

    content = log_path.read_text()

    assert "First entry" in content
    assert "Second entry" in content


def test_logger_closes_file_on_exception(tmp_path):
    log_path = tmp_path / "tasks.log"

    logger = TaskLogger()
    logger.file_name = str(log_path)

    with pytest.raises(ValueError):
        with logger as file:
            file.write("Before failure\n")
            raise ValueError("Intentional error")

    assert logger.file is None


def test_logger_does_not_suppress_exception(tmp_path):
    logger = TaskLogger()
    logger.file_name = str(tmp_path / "tasks.log")

    with pytest.raises(ValueError):
        with logger:
            raise ValueError("Must propagate")


# ==========================================
# 8. REPEATED EXECUTION
# ==========================================

def test_runner_can_execute_twice(runner):
    calls = []

    @timer
    def sample():
        calls.append(1)
        return "Done"

    task = Task("Repeated", sample)
    runner.add_task(task)

    runner.run()
    runner.run()

    assert len(calls) == 2
    assert task.status == "SUCCESS"
    assert task.result == "Done"


def test_runner_resets_previous_task_state(runner):
    @timer
    def sample():
        return "New result"

    task = Task("Reset", sample)

    task.status = "FAILED"
    task.error = ValueError("Old error")
    task.result = "Old result"

    runner.add_task(task)
    runner.run()

    assert task.status == "SUCCESS"
    assert task.error is None
    assert task.result == "New result"


# ==========================================
# 9. LOGGING INTEGRATION
# ==========================================

def test_runner_writes_task_logs(runner, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    @timer
    def success():
        return "Done"

    @timer
    def failure():
        raise ValueError("Failed")

    runner.add_task(Task("Success", success))
    runner.add_task(Task("Failure", failure))

    runner.run()

    log_content = (tmp_path / "tasks.log").read_text()

    assert "Success" in log_content
    assert "Failure" in log_content
    assert "SUCCESS" in log_content
    assert "FAILED" in log_content


def test_runner_appends_logs_on_repeated_runs(
    runner, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    calls = []

    @timer
    def sample():
        calls.append(1)
        return "Done"

    runner.add_task(Task("Repeated", sample))

    runner.run()
    runner.run()

    log_content = (tmp_path / "tasks.log").read_text()

    assert len(calls) == 2
    assert log_content.count("Repeated") == 2


# ==========================================
# 10. EXECUTION REPORT
# ==========================================

def test_report_displays_task_information(runner, capsys):
    @timer
    def success():
        return "Completed"

    @timer
    def failure():
        raise ValueError("Failed")

    runner.add_task(Task("Success", success))
    runner.add_task(Task("Failure", failure))

    runner.run()
    runner.report()

    output = capsys.readouterr().out

    assert "Task Runner report" in output
    assert "SUCCESS" in output
    assert "FAILED" in output
    assert "Completed" in output
    assert "Total tasks: 2" in output
    assert "Successful tasks: 1" in output
    assert "Failed tasks: 1" in output
