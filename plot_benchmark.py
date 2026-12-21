import pandas as pd
import matplotlib.pyplot as plt

# Load benchmark results
df = pd.read_csv("overhead_results.csv")

labels = df["Test"]
x = range(len(labels))
width = 0.35

# CPU Usage Comparison
plt.figure(figsize=(8, 5))

plt.bar(
    [i - width / 2 for i in x],
    df["Backend_CPU"],
    width,
    label="Backend CPU"
)

plt.bar(
    [i + width / 2 for i in x],
    df["Workload_CPU"],
    width,
    label="Workload CPU"
)

plt.xlabel("Monitoring Mode")
plt.ylabel("CPU Usage (%)")
plt.title("TachyonPulse CPU Usage Comparison")
plt.xticks(list(x), labels)
plt.legend()
plt.tight_layout()
plt.savefig("benchmark_cpu_comparison.png")
plt.show()

# Memory Usage Comparison
plt.figure(figsize=(8, 5))

plt.bar(
    [i - width / 2 for i in x],
    df["Backend_Memory_MB"],
    width,
    label="Backend Memory"
)

plt.bar(
    [i + width / 2 for i in x],
    df["Workload_Memory_MB"],
    width,
    label="Workload Memory"
)

plt.xlabel("Monitoring Mode")
plt.ylabel("Memory Usage (MB)")
plt.title("TachyonPulse Memory Usage Comparison")
plt.xticks(list(x), labels)
plt.legend()
plt.tight_layout()
plt.savefig("benchmark_memory_comparison.png")
plt.show()

print("Benchmark graphs generated successfully!")
print("1. benchmark_cpu_comparison.png")
print("2. benchmark_memory_comparison.png")