import random
import time
import matplotlib.pyplot as plt

# ===============================
# UDP Optimization Simulation
# ===============================

class UDPSimulator:
    def __init__(self, loss_rate=0.05, delay=0.01):
        self.loss_rate = loss_rate
        self.delay = delay

    def send_packet(self):
        """Giả lập việc gửi gói tin, có thể bị mất với xác suất loss_rate"""
        time.sleep(self.delay)
        return random.random() > self.loss_rate


# ===============================
# 1️⃣ Baseline: Gửi thẳng, không đảm bảo
# ===============================
def baseline_udp(sim, num_packets=200):
    delivered = sum(sim.send_packet() for _ in range(num_packets))
    return {"sent": num_packets, "delivered": delivered, "retrans": 0}


# ===============================
# 2️⃣ Stop-and-Wait ARQ
# ===============================
def stop_and_wait_udp(sim, num_packets=200):
    delivered = 0
    retrans = 0
    for _ in range(num_packets):
        while True:
            if sim.send_packet():
                delivered += 1
                break
            retrans += 1
    return {"sent": num_packets, "delivered": delivered, "retrans": retrans}


# ===============================
# 3️⃣ Sliding Window (Go-Back-N)
# ===============================
def sliding_window_udp(sim, num_packets=200, window_size=5):
    delivered = 0
    retrans = 0
    i = 0
    while i < num_packets:
        window = min(window_size, num_packets - i)
        results = [sim.send_packet() for _ in range(window)]
        if all(results):
            delivered += window
            i += window
        else:
            retrans += window
    return {"sent": num_packets, "delivered": delivered, "retrans": retrans}


# ===============================
# 4️⃣ Forward Error Correction (FEC)
# ===============================
def fec_udp(sim, num_packets=200, redundancy=0.2):
    total_packets = int(num_packets * (1 + redundancy))
    delivered = sum(sim.send_packet() for _ in range(total_packets))
    recoverable = min(delivered, num_packets)
    return {"sent": total_packets, "delivered": recoverable, "retrans": 0}


# ===============================
# 5️⃣ Batching (gộp gói tin)
# ===============================
def batching_udp(sim, num_packets=200, batch_size=10):
    delivered = 0
    for _ in range(0, num_packets, batch_size):
        if sim.send_packet():  # Gửi 1 gói chứa batch_size gói dữ liệu
            delivered += min(batch_size, num_packets - delivered)
    return {"sent": num_packets, "delivered": delivered, "retrans": 0}


# ===============================
# Run all simulations
# ===============================
def run_all(loss_rates=[0.01, 0.05, 0.15]):
    results = {}
    for loss in loss_rates:
        sim = UDPSimulator(loss_rate=loss)
        methods = {
            "baseline": baseline_udp,
            "stop_and_wait": stop_and_wait_udp,
            "sliding_window": sliding_window_udp,
            "fec": fec_udp,
            "batching": batching_udp
        }
        results[loss] = {}
        for name, func in methods.items():
            start = time.time()
            stats = func(sim)
            stats["time"] = time.time() - start
            stats["delivery_rate"] = stats["delivered"] / stats["sent"]
            results[loss][name] = stats
    return results


# ===============================
# Plot results
# ===============================
def plot_results(results):
    for loss_rate, data in results.items():
        plt.figure(figsize=(8,5))
        labels = list(data.keys())
        delivery = [d["delivery_rate"] for d in data.values()]
        plt.bar(labels, delivery)
        plt.title(f"UDP Optimization Comparison (Loss={loss_rate*100:.0f}%)")
        plt.ylabel("Delivery Rate")
        plt.ylim(0, 1.1)
        plt.show()


# ===============================
# Main execution
# ===============================
if __name__ == "__main__":
    random.seed(42)
    results = run_all()

    # Hiển thị kết quả
    for loss_rate, data in results.items():
        print(f"\n=== Packet Loss Rate = {loss_rate*100:.0f}% ===")
        for name, stats in data.items():
            print(f"{name:15s} -> Delivery={stats['delivery_rate']:.3f}, "
                  f"Retrans={stats['retrans']}, Time={stats['time']:.3f}s")

    plot_results(results)
