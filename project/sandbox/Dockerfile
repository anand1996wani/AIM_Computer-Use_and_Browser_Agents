# Isolated container configuration for Module 3 (Computer-Use UIs)
# Run browser/computer-use automation as a non-root user with minimal privileges.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN groupadd --gid 1001 agent && \
    useradd --uid 1001 --gid 1001 --create-home --shell /usr/sbin/nologin agent

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt && \
    playwright install --with-deps chromium && \
    chown -R agent:agent /ms-playwright

COPY --chown=agent:agent browser_agent /app/browser_agent
COPY --chown=agent:agent portal /app/portal
COPY --chown=agent:agent data /app/data

# Writable directory is mounted at /runs; code and data stay read-only at runtime.
RUN mkdir -p /runs && chown agent:agent /runs

USER agent:agent
CMD ["python", "-m", "browser_agent.capstone", "--runs", "1", "--out", "/runs/sandbox-check"]
