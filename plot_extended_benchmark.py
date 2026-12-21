
import pandas as pd
import matplotlib.pyplot as plt

# Load extended benchmark results
df = pd.read_csv("extended_benchmark_results.csv")

# Calculate average values for each test
summary = df.groupby("Test").mean(numeric_only=True)

labels = summary.index
x = range(len(labels))
width = 0.35

# 1. Average CPU Usage Graph
plt.figure(figsize=(9, 5))

plt.bar(
    [i - width / 2 for i in x],
    summary["Backend_CPU"],
    width,
    label="Backend CPU"
)

plt.bar(
    [i + width / 2 for i in x],
    summary["Workload_CPU"],
    width,
    label="Workload CPU"
)

plt.xlabel("Monitoring Mode")
plt.ylabel("Average CPU Usage (%)")
plt.title("TachyonPulse Extended CPU Benchmark")
plt.xticks(list(x), labels)
plt.legend()
plt.tight_layout()
plt.savefig("extended_cpu_comparison.png")
plt.show()

# 2. Average Memory Usage Graph
plt.figure(figsize=(9, 5))

plt.bar(
    [i - width / 2 for i in x],
    summary["Backend_Memory_MB"],
    width,
    label="Backend Memory"
)

plt.bar(
    [i + width / 2 for i in x],
    summary["Workload_Memory_MB"],
    width,
    label="Workload Memory"
)

plt.xlabel("Monitoring Mode")
plt.ylabel("Average Memory Usage (MB)")
plt.title("TachyonPulse Extended Memory Benchmark")
plt.xticks(list(x), labels)
plt.legend()
plt.tight_layout()
plt.savefig("extended_memory_comparison.png")
plt.show()

# 3. Print summary
print("\nEXTENDED BENCHMARK GRAPH REPORT")
print("=" * 45)

for metric in [
    "Backend_CPU",
    "Workload_CPU",
    "Backend_Memory_MB",
    "Workload_Memory_MB"
]:
    print(f"\n{metric}")
    print(summary[metric].round(2))

print("\nGraphs generated successfully!")
print("1. extended_cpu_comparison.png")
print("2. extended_memory_comparison.png")
