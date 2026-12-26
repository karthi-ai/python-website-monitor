\# Python Website Uptime Monitor



A beginner-friendly Python automation project that monitors multiple websites and reports their availability, HTTP status codes, and response times.



\## Features



\- Monitors multiple websites from a configuration file.

\- Measures HTTP response time in milliseconds.

\- Identifies websites as UP or DOWN.

\- Handles connection errors and request timeouts.

\- Returns exit code `0` when all websites are UP.

\- Returns exit code `1` when any website is DOWN.



\## Project Structure



```text

python-website-monitor/

├── check.py

├── sites.txt

├── requirements.txt

├── README.md

└── .gitignore

```



\## Requirements



\- Python 3

\- pip

\- Git



\## Installation



Clone the repository:



```bash

git clone https://github.com/karthi-ai/python-website-monitor.git

cd python-website-monitor

```



Install dependencies:



```bash

python -m pip install -r requirements.txt

```



\## Configuration



Add website URLs to `sites.txt`, one URL per line.



Example:



```text

https://www.google.com

https://www.github.com

https://www.python.org

```



\## Run the Monitor



```bash

python check.py

```



\## Example Output



```text

WEBSITE                  STATUS    CODE    TIME (ms)

https://www.google.com   UP        200     1256.19

https://www.github.com   UP        200     1619.14

https://www.python.org   UP        200     721.11

```



\## Exit Codes



| Exit Code | Meaning |

|---|---|

| 0 | All websites are UP |

| 1 | At least one website is DOWN |



In PowerShell, check the exit code using:



```powershell

$LASTEXITCODE

```



\## Technologies Used



\- Python

\- Requests

\- Git

\- GitHub

\- HTTP



\## Author



Karthick Raja



\## Project Purpose



This project demonstrates Python scripting, HTTP monitoring, exception handling, configuration management, and Git version control as foundational DevOps skills.



