FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
RUN git clone https://github.com/pallets/click.git /workspace     && git checkout 08b803cf32ceb2ae6a772c62d5da42757a897d44     && pip install --no-cache-dir -e . pytest

CMD ["/bin/bash"]
