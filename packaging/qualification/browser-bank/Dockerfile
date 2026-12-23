FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium firefox-esr python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 cab-browser
COPY --chmod=0644 packaging/qualification/browser-bank/browser_bank.py /usr/local/bin/browser_bank.py
USER 1000:1000
ENTRYPOINT ["/usr/bin/python3", "/usr/local/bin/browser_bank.py"]
