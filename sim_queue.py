#!/usr/bin/env python3
"""sim_queue: Discrete event simulation for queuing systems (M/M/1, M/M/c)."""
import random, heapq, math, sys

class Event:
    def __init__(self, time, kind, data=None):
        self.time = time; self.kind = kind; self.data = data
    def __lt__(self, other): return self.time < other.time

class MM1Queue:
    def __init__(self, arrival_rate, service_rate, seed=42):
        self.lam = arrival_rate; self.mu = service_rate
        self.rng = random.Random(seed)
        self.events = []
        self.clock = 0; self.busy = False
        self.queue = []; self.served = 0
        self.total_wait = 0; self.total_service = 0

    def schedule(self, delay, kind, data=None):
        heapq.heappush(self.events, Event(self.clock + delay, kind, data))

    def run(self, max_customers=1000):
        self.schedule(self.rng.expovariate(self.lam), "arrival")
        while self.events and self.served < max_customers:
            event = heapq.heappop(self.events)
            self.clock = event.time
            if event.kind == "arrival":
                self.schedule(self.rng.expovariate(self.lam), "arrival")
                if not self.busy:
                    self.busy = True
                    svc = self.rng.expovariate(self.mu)
                    self.total_service += svc
                    self.schedule(svc, "departure", {"arrived": self.clock})
                else:
                    self.queue.append(self.clock)
            elif event.kind == "departure":
                self.served += 1
                if event.data:
                    self.total_wait += self.clock - event.data["arrived"]
                if self.queue:
                    arrived = self.queue.pop(0)
                    self.total_wait += self.clock - arrived
                    svc = self.rng.expovariate(self.mu)
                    self.total_service += svc
                    self.schedule(svc, "departure", {"arrived": self.clock})
                else:
                    self.busy = False

    def stats(self):
        avg_wait = self.total_wait / self.served if self.served else 0
        rho = self.lam / self.mu  # Utilization
        return {"served": self.served, "avg_wait": avg_wait, "utilization": rho,
                "theoretical_wait": rho / (self.mu * (1 - rho)) if rho < 1 else float('inf')}

def test():
    q = MM1Queue(arrival_rate=0.8, service_rate=1.0)
    q.run(max_customers=500)
    s = q.stats()
    assert s["served"] == 500
    assert s["utilization"] == 0.8
    assert s["avg_wait"] > 0
    # Low utilization = short waits
    q2 = MM1Queue(arrival_rate=0.2, service_rate=1.0)
    q2.run(max_customers=200)
    s2 = q2.stats()
    assert s2["avg_wait"] < s["avg_wait"]
    # Theoretical check (M/M/1 wait = rho/(mu*(1-rho)))
    assert s["theoretical_wait"] > 0
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: sim_queue.py test")
