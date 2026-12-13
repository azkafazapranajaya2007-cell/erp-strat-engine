FROM python:3.12-slim

WORKDIR /app
COPY . .

ENV STRAT_PORT=8080
EXPOSE 8080

RUN ./scripts/ops_doctor.sh

CMD ["python3", "app/server.py"]
