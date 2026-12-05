class TaskLogger:
    def __init__(self):
        self.file_name = "tasks.log"
    def __enter__(self):
        self.file = open(self.file_name,"a")
        return self.file

    def __exit__(self, exc_type, exc, tb):
        self.file.close()
        self.file = None