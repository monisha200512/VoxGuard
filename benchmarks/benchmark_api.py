
import statistics
import tempfile
import time

from fastapi.testclient import TestClient

from src.voxguard.main import app
from src.voxguard.api import routes
from src.voxguard.storage.repository import AuditRepository


def create_payload(index):
    if isinstance(index, int):
        agent_number = index % 10
        agent_id = f"AGENT_{agent_number:02d}"
    else:
        agent_id = "AGENT_WARMUP"

    return {
        "call_id": f"API_BENCH_{index}",
        "agent_id": agent_id,
        "turns": [
            {
                "speaker": "user",
                "text": "I want information about my loan."
            },
            {
                "speaker": "agent",
                "text": "I can help you understand the loan process."
            }
        ]
    }


def run_api_benchmark(total_calls=2000):

    with tempfile.TemporaryDirectory() as temp_dir:

        # Use a separate database for benchmarking.
        routes.repository = AuditRepository(
            f"{temp_dir}/benchmark.db"
        )

        latencies = []

        with TestClient(app) as client:

            # Warm-up: allow initialisation overhead to settle.
            for index in range(100):
                response = client.post(
                    "/api/v1/evaluate",
                    json=create_payload(f"WARMUP_{index}")
                )
                assert response.status_code == 200

            start_time = time.perf_counter()

            for index in range(total_calls):

                payload = create_payload(index)

                request_start = time.perf_counter()

                response = client.post(
                    "/api/v1/evaluate",
                    json=payload
                )

                request_end = time.perf_counter()

                if response.status_code != 200:
                    raise RuntimeError(
                        f"Request failed: {response.status_code}, "
                        f"{response.text}"
                    )

                latencies.append(
                    (request_end - request_start) * 1000
                )

            end_time = time.perf_counter()

        total_duration = end_time - start_time

        throughput = total_calls / total_duration

        print("\n===== VOXGUARD API + SQLITE BENCHMARK =====")

        print(f"Total calls: {total_calls}")
        print(f"Successful calls: {len(latencies)}")
        print(f"Total duration: {total_duration:.4f} seconds")
        print(f"Throughput: {throughput:.2f} calls/second")

        print(
            f"Average latency: "
            f"{statistics.mean(latencies):.4f} ms"
        )

        print(
            f"Median latency: "
            f"{statistics.median(latencies):.4f} ms"
        )

        print(
            f"P95 latency: "
            f"{statistics.quantiles(latencies, n=100)[94]:.4f} ms"
        )

        print(
            f"P99 latency: "
            f"{statistics.quantiles(latencies, n=100)[98]:.4f} ms"
        )


if __name__ == "__main__":
    run_api_benchmark(2000)
