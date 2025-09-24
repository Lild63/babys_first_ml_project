from durable.lang import *
from queue import Queue

def agent():
    post('faithfulness', {'confidence': 0.66})
    action_message = action_queue.get(timeout=6)

    action_type = action_message['action']
    action_reason = action_message['reason']

    print(action_type)
    print(action_reason)