FROM python:3.12-slim

RUN useradd -m -u 10001 agentuser
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=agentuser:agentuser . .
USER agentuser

CMD ["sh", "-c", "python generate_1000_agents.py && python run_swarm.py --limit 1000"]
