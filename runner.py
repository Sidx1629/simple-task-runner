from collections import deque
from task import Task
from TaskLogger import TaskLogger

class TaskRunner:
    def __init__(self):
        self.tasks:deque[Task] = deque()

    def add_task(self,task):
        self.tasks.append(task)

    def get_tasks(self):
        for task in self.tasks:
            yield task

    def run(self):
        with TaskLogger() as logger:
            for task in self.get_tasks():
                task.error = None
                task.result = None
                task.status = "PENDING"
                task.execution_time = None
                try:
                    res,t = task.function()
                    task.status = "SUCCESS"
                    task.result = res
                    task.execution_time = t
                except Exception as e:
                    task.error = e
                    task.status = "FAILED"
                    task.execution_time = getattr(e,"execution_time",None)
                logger.write(f"{task.name} {task.status} {task.execution_time}\n")

    def _format(self,message):
        width = 60
        print(f"{message}".center(width,"="))

    def report(self):
        successful = sum(1 for task in self.tasks if task.status=="SUCCESS")
        total = len(self.tasks)
        failed = sum(1 for task in self.tasks if task.status=="FAILED")
        self._format("Task Runner report")
        for task in self.tasks:
            print()
            print(f"{task.name}")
            print(f"Status: {task.status}")
            if task.status == "SUCCESS":
                print(f"Result: {task.result}")
                print(f"Execution Time: {task.execution_time}")
            elif task.status=="FAILED":
                print(f"Error: {task.error}")
                print(f"Execution Time: {task.execution_time}")
        print()
        self._format("")
        print(f"Total tasks: {total}")
        print(f"Successful tasks: {successful}")
        print(f"Failed tasks: {failed}")
        self._format("")
