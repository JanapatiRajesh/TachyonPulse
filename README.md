# \# TachyonPulse

# 

# \### Zero-Overhead Production Async \& Thread Profiler

# 

# \*\*TachyonPulse\*\* is a Python-based process monitoring and profiling system designed to monitor process health, detect event-loop blocking, analyze threads and asynchronous tasks, and identify potentially hung processes through heartbeat-based predictive risk analysis.

# 

# It provides a React dashboard for real-time monitoring, historical analytics, performance insights, and predictive risk notifications.

# 

# > \*\*Note:\*\* Zero-overhead is the project goal. Current benchmarks indicate low measured overhead under the tested local conditions, not literally zero overhead.

# 

# \---

# 

# \## Features

# 

# \### 1. Process Monitoring

# \- Monitor process CPU and memory usage.

# \- Capture process snapshots.

# \- Display real-time monitoring information.

# 

# \### 2. Event-Loop Blocker Detection

# \- Identify potentially blocking operations.

# \- Detect event-loop delays.

# \- Display blocker alerts.

# 

# \### 3. Thread Profiling

# \- Capture thread dumps.

# \- Analyze thread activity.

# \- Help identify potential thread-related issues.

# 

# \### 4. Async Task Analysis

# \- Analyze asynchronous tasks.

# \- Inspect task states.

# \- Support debugging of async applications.

# 

# \### 5. Differential Profiling

# \- Compare baseline and active profiling results.

# \- Generate performance reports.

# \- Analyze CPU and memory differences.

# 

# \### 6. Hung Process Detection

# \- Monitor process heartbeats.

# \- Detect delayed or missing heartbeats.

# \- Identify potentially unresponsive processes.

# 

# \### 7. Predictive Risk Analysis

# \- Calculate heartbeat-based risk scores.

# \- Classify process risk as Low, Medium, or High.

# \- Analyze heartbeat intervals and variability.

# \- Detect increasing heartbeat delays.

# 

# \### 8. Real-Time Risk Notifications

# \- WebSocket-based notifications.

# \- PID-specific subscriptions.

# \- Notify dashboard clients when risk levels change.

# 

# \### 9. Historical Analytics

# \- SQLite-based event persistence.

# \- Incident and recovery history.

# \- Recovery trend analysis.

# \- Predictive risk alert history.

# 

# \### 10. Performance Testing

# \- Stress testing.

# \- Concurrent high-load testing.

# \- CPU and memory overhead benchmarking.

# \- Performance comparison graphs.

# 

# \---

# 

# \## Technology Stack

# 

# | Component | Technology |

# |---|---|

# | Backend | Python |

# | API Framework | FastAPI |

# | Frontend | React |

# | Build Tool | Vite |

# | Database | SQLite |

# | Process Monitoring | psutil |

# | Communication | WebSockets |

# | Data Analysis | Pandas, NumPy |

# | Visualization | Matplotlib |

# 

# \---

# 

# \## Project Architecture

# 

# ```text

# TachyonPulse/

# │

# ├── backend/

# │   ├── analyzer/

# │   ├── monitoring/

# │   │   ├── process\_monitor.py

# │   │   ├── blocker\_detector.py

# │   │   ├── thread\_dump.py

# │   │   ├── async\_task\_analyzer.py

# │   │   └── hung\_process\_detector.py

# │   │

# │   ├── profiler/

# │   │   └── differential\_profiler.py

# │   │

# │   └── main.py

# │

# ├── frontend/

# │   ├── public/

# │   ├── src/

# │   │   ├── assets/

# │   │   ├── App.jsx

# │   │   ├── App.css

# │   │   ├── HungProcessDetector.jsx

# │   │   ├── index.css

# │   │   └── main.jsx

# │   ├── package.json

# │   └── vite.config.js

# │

# ├── simulator/

# │   └── app.py

# │

# ├── workload\_test.py

# ├── benchmark.py

# ├── benchmark\_overhead.py

# ├── extended\_benchmark.py

# ├── stress\_test.py

# ├── high\_load\_test.py

# ├── analyze\_benchmark.py

# ├── plot\_benchmark.py

# ├── plot\_extended\_benchmark.py

# │

# ├── requirements.txt

# ├── benchmark\_report.txt

# ├── stress\_test\_report.txt

# ├── performance\_testing\_summary.txt

# └── README.md

# ```

# 

# \*This architecture highlights the main project files and may not list every file in the repository.\*

# 

# \---

# 

# \## Installation and Setup

# 

# \### Prerequisites

# 

# \- Python 3.15.3

# \- Node.js and npm

# \- Git

# \- Windows or another supported Python environment

# 

# \### 1. Clone the Repository

# 

# ```bash

# git clone https://github.com/JanapatiRajesh/TachyonPulse.git

# cd TachyonPulse

# ```

# 

# \### 2. Create Python Virtual Environment

# 

# ```bash

# python -m venv .venv

# ```

# 

# Activate it on Windows PowerShell:

# 

# ```powershell

# .\\.venv\\Scripts\\Activate.ps1

# ```

# 

# \### 3. Install Backend Dependencies

# 

# ```bash

# pip install -r requirements.txt

# ```

# 

# \### 4. Start the Backend Server

# 

# ```bash

# python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# ```

# 

# Backend API:

# 

# ```text

# http://127.0.0.1:8000

# ```

# 

# \### 5. Start the Workload Server

# 

# Open another terminal:

# 

# ```powershell

# cd TachyonPulse

# ```

# 

# Then run:

# 

# ```bash

# python -m uvicorn workload\_test:app --host 127.0.0.1 --port 8001

# ```

# 

# \### 6. Install Frontend Dependencies

# 

# Open another terminal:

# 

# ```bash

# cd TachyonPulse/frontend

# npm install

# ```

# 

# \### 7. Start the React Dashboard

# 

# ```bash

# npm run dev

# ```

# 

# Open the dashboard:

# 

# ```text

# http://localhost:5173/

# ```

# 

# \---

# 

# \## API Endpoints

# 

# | Endpoint | Description |

# |---|---|

# | `/hung-process-prediction/{pid}` | Predictive heartbeat risk analysis |

# | `/risk-alerts/{pid}` | Retrieve predictive risk alert history |

# | `/hung-process-recovery-trends/{pid}` | Retrieve recovery trend analytics |

# | `/ws/risk-alerts/{pid}` | Real-time risk notifications |

# 

# Additional monitoring and profiling endpoints are available in the backend.

# 

# \---

# 

# \## Performance Testing Results

# 

# \### 1. Stress Test – 100 Requests

# 

# | Metric | Result |

# |---|---:|

# | Total Requests | 100 |

# | Concurrent Workers | 10 |

# | Successful Requests | 100 |

# | Failed Requests | 0 |

# | Success Rate | 100% |

# | Average Response Time | 100.23 ms |

# | Maximum Response Time | 381.54 ms |

# | Throughput | 95.35 requests/second |

# 

# \### 2. High-Load Test – 500 Requests

# 

# | Metric | Result |

# |---|---:|

# | Total Requests | 500 |

# | Concurrent Workers | 50 |

# | Successful Requests | 500 |

# | Failed Requests | 0 |

# | Success Rate | 100% |

# | Average Response Time | 382.71 ms |

# | Maximum Response Time | 840.32 ms |

# | Total Duration | 4.04 seconds |

# | Throughput | 123.77 requests/second |

# 

# \### 3. Extended Overhead Benchmark

# 

# | Metric | Baseline | Active Monitoring |

# |---|---:|---:|

# | Backend CPU | 0.05% | 0.22% |

# | Workload CPU | 1.41% | 1.20% |

# | Backend Memory | 25.62 MB | 25.62 MB |

# | Workload Memory | 26.60 MB | 26.65 MB |

# 

# \### 4. Post-Test Stability Verification

# 

# | Metric | Result |

# |---|---:|

# | Monitored Process PID | 5408 |

# | Predictive Risk Score | 20 |

# | Risk Level | Low |

# | Heartbeat Samples | 10 |

# | Average Heartbeat Interval | 2.029 seconds |

# | Heartbeat Delay | 1.7 seconds |

# | Timeout | 5 seconds |

# | Trend Detected | False |

# 

# \*\*Performance Conclusion:\*\*

# 

# TachyonPulse successfully handled the tested 100-request and 500-request workloads with no failed API requests. The extended benchmark showed low measured resource usage, and post-test verification reported a stable heartbeat.

# 

# These results apply to the tested local development environment. They do not establish zero overhead or production-scale performance.

# 

# \---

# 

# \## Database

# 

# TachyonPulse uses SQLite for persistent storage of:

# 

# \- Heartbeat history.

# \- Hung process incidents.

# \- Recovery information.

# \- Predictive risk alerts.

# 

# \---

# 

# \## Future Improvements

# 

# \- Machine-learning-based process failure prediction.

# \- Support for monitoring multiple processes simultaneously.

# \- Advanced profiling visualizations.

# \- Configurable alert thresholds.

# \- Long-duration performance benchmarking.

# \- Deployment and production environment testing.

# 

# \---

# 

# \## Project Goal

# 

# The goal of TachyonPulse is to provide an integrated process monitoring and profiling platform that helps developers identify performance bottlenecks, investigate thread and async issues, detect unresponsive processes, and understand system health through real-time analytics.

# 

# \---

# 

# \*\*GitHub Repository:\*\* https://github.com/JanapatiRajesh/TachyonPulse

# 

# \*\*TachyonPulse – Intelligent Process Monitoring and Predictive Profiling.\*\*

