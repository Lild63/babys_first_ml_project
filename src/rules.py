from durable.lang import *
from queue import Queue

action_queue = Queue()

with ruleset('faithfulness'):

    @when_all(m.confidence >= 0.85)
    def decide_accept(c):
        post('actions', {'action': 'accept'})
    
    @when_all((m.confidence >= 0.7) & (m.confidence < 0.85))
    def decide_retry(c):
        post('actions', {"action": "retry", "reason": "confidence not high"})
    
    @when_all(m.confidence < 0.7)
    def escalate(c):
        post('actions', {"action": "escalate", "reason": "confidence too low"})



with ruleset('actions'):
    @when_all(m.action=='accept')   
    def on_accept(c):
        action_queue.put(c.m)

    @when_all(m.action == 'retry')
    def on_retry(c):
        action_queue.put(c.m)

    @when_all(m.action == 'escalate')
    def on_escalate(c):
        action_queue.put(c.m)






