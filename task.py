class Task:
    def __init__(self,name,function):
        self.name = name
        self.function = function
        self.status = "PENDING"
        self.result = None
        self.error = None
        self.execution_time = None