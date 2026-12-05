from decorators import timer
from runner import TaskRunner
from task import Task

@timer
def task1():
    return "Email sent"

@timer
def task2():
    raise ValueError("Something went wrong")

@timer
def task3():
    return "Report generated"


if __name__ == "__main__":
    r = TaskRunner()
    r.add_task(Task("1",task1))
    r.add_task(Task("2",task2))
    r.add_task(Task("3",task3))
    r.run()
    r.report()
    g1 = r.get_tasks()
    g2 = r.get_tasks()