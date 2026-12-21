
import pandas as pd

df = pd.read_csv("benchmark_results.csv")

print("\nTACHYONPULSE PERFORMANCE REPORT")
print("=" * 45)

for process_name in df["Process"].unique():

    data = df[df["Process"] == process_name]

    print(f"\n{process_name} Statistics")
    print("-" * 30)

    print(f"Average CPU: {data['CPU_Percent'].mean():.2f}%")
    print(f"Maximum CPU: {data['CPU_Percent'].max():.2f}%")
    print(f"Minimum CPU: {data['CPU_Percent'].min():.2f}%")

    print(f"Average Memory: {data['Memory_MB'].mean():.2f} MB")
    print(f"Maximum Memory: {data['Memory_MB'].max():.2f} MB")
    print(f"Minimum Memory: {data['Memory_MB'].min():.2f} MB")

print("\nOverall Statistics")
print("-" * 30)

print(
    "Total Average Memory:",
    f"{df.groupby('Process')['Memory_MB'].mean().sum():.2f} MB"
)

print("\nAnalysis completed!")
