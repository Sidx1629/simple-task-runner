# Python Task Runner

A lightweight Python task execution system that supports sequential execution, execution timing, error handling, generator-based iteration, and file logging.

## Features

- Register and execute tasks sequentially
- Track task status (`PENDING`, `SUCCESS`, `FAILED`)
- Capture task results and exceptions
- Measure execution time using decorators
- Capture execution time for failed tasks
- Iterate through tasks using generators
- Manage log files using context managers
- Generate execution reports
- Automated tests using pytest

## Project Structure

```text
python-task-runner/
├── tests/
│   └── test_runner.py
├── task.py
├── runner.py
├── decorators.py
├── TaskLogger.py
├── main.py
├── tasks.log
├── pyproject.toml
├── uv.lock
└── .gitignore
```

## Requirements

- Python 3.10+
- uv

## Setup

Clone the repository:

```bash
git clone <repository-url>
cd python-task-runner
```

Create a virtual environment:

```bash
uv venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
uv sync
```

## Run the Project

```bash
uv run python main.py
```

## Run Tests

Run all tests:

```bash
uv run pytest
```

Run with detailed output:

```bash
uv run pytest -v
```

Stop execution on the first failure:

```bash
uv run pytest -x
```

Run tests with coverage:

```bash
uv add --dev pytest-cov
uv run pytest --cov=task --cov=runner --cov=decorators --cov-report=term-missing
```

## Logs

Task execution logs are stored in:

```text
tasks.log
```

Logs are appended to the file on subsequent executions.

## Development

Add new tasks in `main.py`:

```python
from task import Task
from runner import TaskRunner
from decorators import timer

@timer
def sample_task():
    return "Task completed"

runner = TaskRunner()
runner.add_task(Task("Sample Task", sample_task))

runner.run()
runner.report()
```

Run the test suite after making changes:

```bash
uv run pytest -v
```

## Dependencies

| Package | Purpose |
|---|---|
| pytest | Automated testing |
| pytest-cov | Test coverage |

Runtime dependencies: None.

## License

MIT