# Text Analysis Astrology
When you take this project from GitHub on another system, follow these steps.

git clone https://github.com/adithkiran30/astrotalk-analysis.git
cd astrotalk-analysis

Create backend virtual environment:

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

Run backend:

uvicorn app:app --reload

For frontend:

cd frontend
npm install
npm run dev

Important: GitHub does not contain:

venv/
node_modules/
model/
.env

So every time you clone fresh:

install Python libraries using pip install -r requirements.txt
install frontend packages using npm install
if your project needs trained model files, you must train again or manually copy/download the model/ folder
create .env again if API keys are needed






































## Setup Instructions

1. Clone the repository
2. Create virtual environment

## Tools Used
- Python 3.11
- Qwen CLI

## Qwen CLI Setup

qwen auth  
Select qwen-oauth and login

Run:
qwen


