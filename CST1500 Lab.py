import threading
import time

def f():
    print('Thread running.\n')
    return

# start threads by passing function to Thread constructor
for i in range(3):
    t = threading.Thread(target=f)
    t.start()