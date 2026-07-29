import matplotlib.pyplot as plt
from collections import deque
import copy

# -------- FCFS --------
def fcfs(processes):
    processes = sorted(processes, key=lambda x: x["arrival"])
    time = 0
    result = []

    for p in processes:
        if time < p["arrival"]:
            time = p["arrival"]

        start = time
        finish = start + p["burst"]
        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]

        result.append({"id": p["id"], "start": start, "finish": finish,
                       "waiting": waiting, "turnaround": turnaround})
        time = finish

    return result


# -------- SJF --------
def sjf(processes):
    processes = sorted(processes, key=lambda x: x["arrival"])
    time = 0
    ready = []
    result = []

    while processes or ready:
        while processes and processes[0]["arrival"] <= time:
            ready.append(processes.pop(0))

        if not ready:
            time = processes[0]["arrival"]
            continue

        ready.sort(key=lambda x: x["burst"])
        p = ready.pop(0)

        start = time
        finish = start + p["burst"]
        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]

        result.append({"id": p["id"], "start": start, "finish": finish,
                       "waiting": waiting, "turnaround": turnaround})
        time = finish

    return result


# -------- Round Robin --------
def round_robin(processes, quantum):
    queue = deque()
    time = 0
    processes = sorted(processes, key=lambda x: x["arrival"])
    remaining = {p["id"]: p["burst"] for p in processes}
    result = []
    i = 0

    while i < len(processes) or queue:
        while i < len(processes) and processes[i]["arrival"] <= time:
            queue.append(processes[i])
            i += 1

        if not queue:
            time = processes[i]["arrival"]
            continue

        p = queue.popleft()
        exec_time = min(quantum, remaining[p["id"]])

        start = time
        time += exec_time
        remaining[p["id"]] -= exec_time

        result.append({"id": p["id"], "start": start, "finish": time})

        while i < len(processes) and processes[i]["arrival"] <= time:
            queue.append(processes[i])
            i += 1

        if remaining[p["id"]] > 0:
            queue.append(p)
        else:
            turnaround = time - p["arrival"]
            waiting = turnaround - p["burst"]
            for r in result:
                if r["id"] == p["id"]:
                    r["waiting"] = waiting
                    r["turnaround"] = turnaround

    return result


# -------- حساب المتوسط --------
def get_avg(results):
    seen = set()
    total_w = total_t = count = 0

    for r in results:
        if r["id"] not in seen and "waiting" in r:
            total_w += r["waiting"]
            total_t += r["turnaround"]
            count += 1
            seen.add(r["id"])

    return total_w / count, total_t / count


# -------- Gantt --------
def draw_gantt(results, title):
    fig, ax = plt.subplots()
    for r in results:
        ax.barh(r["id"], r["finish"] - r["start"], left=r["start"])
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Process")
    plt.show()


# -------- Graph Comparison --------
def compare_graph(fcfs_avg, sjf_avg, rr_avg):
    labels = ["FCFS", "SJF", "RR"]
    waiting = [fcfs_avg[0], sjf_avg[0], rr_avg[0]]
    turnaround = [fcfs_avg[1], sjf_avg[1], rr_avg[1]]

    x = range(len(labels))

    plt.bar(x, waiting)
    plt.xticks(x, labels)
    plt.title("Average Waiting Time")
    plt.show()

    plt.bar(x, turnaround)
    plt.xticks(x, labels)
    plt.title("Average Turnaround Time")
    plt.show()


# -------- إدخال --------
processes = []
n = int(input("Enter number of processes: "))

for i in range(n):
    pid = f"P{i+1}"
    arrival = int(input(f"Arrival time for {pid}: "))
    burst = int(input(f"Burst time for {pid}: "))
    processes.append({"id": pid, "arrival": arrival, "burst": burst})

quantum = int(input("Enter Quantum for Round Robin: "))

# -------- تشغيل كله --------
fcfs_res = fcfs(copy.deepcopy(processes))
sjf_res = sjf(copy.deepcopy(processes))
rr_res = round_robin(copy.deepcopy(processes), quantum)

fcfs_avg = get_avg(fcfs_res)
sjf_avg = get_avg(sjf_res)
rr_avg = get_avg(rr_res)

print("\nFCFS Avg:", fcfs_avg)
print("SJF Avg:", sjf_avg)
print("RR Avg:", rr_avg)

# -------- رسومات --------
draw_gantt(fcfs_res, "FCFS")
draw_gantt(sjf_res, "SJF")
draw_gantt(rr_res, "Round Robin")

compare_graph(fcfs_avg, sjf_avg, rr_avg)