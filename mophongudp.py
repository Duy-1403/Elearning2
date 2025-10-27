import random
import time
import matplotlib.pyplot as plt


class UDPSimulator:#lop mo phong UDP
    def __init__(self, loss_rate=0.05, delay=0.01):#khoi tao ham init voi cac tham so
        self.loss_rate = loss_rate #xac xuat mat goi tin
        self.delay = delay #do tre trung binh cua goi tin

    def send_packet(self):
        """Giả lập việc gửi gói tin, có thể bị mất với xác suất loss_rate"""
        time.sleep(self.delay) #mo phong do tre mang
        return random.random() > self.loss_rate  #random.random tra ve so tu 0 --> 1, neu lon hon loss rate thi goi thanh cong

def baseline_udp(sim, num_packets=200):
    delivered = sum(sim.send_packet() for _ in range(num_packets))
    return {"sent": num_packets, "delivered": delivered, "retrans": 0}

def stop_and_wait_udp(sim, num_packets=200): #gui lan luot, cho xac nhan
    delivered = 0
    retrans = 0
    for _ in range(num_packets): #vong lap gui tung goi cho den khi thanh cong
        while True:
            if sim.send_packet():
                delivered += 1
                break #goi da toi, gui tiep
            retrans += 1 # goi bi mat, tang so lan gui
    return {"sent": num_packets, "delivered": delivered, "retrans": retrans}


def sliding_window_udp(sim, num_packets=200, window_size=5): #gui theo cua so
    delivered = 0
    retrans = 0
    i = 0
    while i < num_packets: #gui 1 nhom goi toi cua so truot
        window = min(window_size, num_packets - i)
        results = [sim.send_packet() for _ in range(window)]
        if all(results): #neu tat ca thanh cong
            delivered += window  
            i += window   # truot cua so sang nhom moi
        else:
            retrans += window   #neu mat gui lai tat ca
    return {"sent": num_packets, "delivered": delivered, "retrans": retrans}


def fec_udp(sim, num_packets=200, redundancy=0.2): #ma sua loi
    total_packets = int(num_packets * (1 + redundancy)) # gui goi du phong
    delivered = sum(sim.send_packet() for _ in range(total_packets))
    recoverable = min(delivered, num_packets) #neu so goi nhan duoc lon hon so goi goc, coi nhu phuc hoi du
    return {"sent": total_packets, "delivered": recoverable, "retrans": 0}

def batching_udp(sim, num_packets=200, batch_size=10): #gom goi nhom
    delivered = 0
    for _ in range(0, num_packets, batch_size):
        if sim.send_packet():  # Gửi 1 gói chứa batch_size gói dữ liệu
            delivered += min(batch_size, num_packets - delivered)
    return {"sent": num_packets, "delivered": delivered, "retrans": 0}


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
#ham ve bieu do ket qua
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

if __name__ == "__main__": #chuong trinh chinh
    random.seed(42) # co dinh ket qua ngau nhien
    results = run_all()  # chay mo phong tat ca cac ky thuat

    # Hiển thị kết quả
    for loss_rate, data in results.items():
        print(f"\n=== Packet Loss Rate = {loss_rate*100:.0f}% ===")
        for name, stats in data.items():
            print(f"{name:15s} -> Delivery={stats['delivery_rate']:.3f}, "
                  f"Retrans={stats['retrans']}, Time={stats['time']:.3f}s")

    plot_results(results)#ve bieu do ket qua
