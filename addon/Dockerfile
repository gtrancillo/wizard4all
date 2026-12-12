FROM ghcr.io/gtrancillo/wizard4all:0.3.0
COPY seed-config.yaml /seed/config.yaml
COPY run.py /run.py
# Data in the add-on's own config folder; editor/history only for Home Assistant administrators (Supervisor's ingress
# sends the user's groups); only the ingress proxy (and the container itself) may connect.
ENV WIZARD4ALL_DATA=/config \
    WIZARD4ALL_SEED=/seed \
    WIZARD4ALL_ADMIN_GROUP=system-admin \
    WIZARD4ALL_ALLOW_FROM=172.30.32.2,127.0.0.1
CMD ["python", "/run.py"]
