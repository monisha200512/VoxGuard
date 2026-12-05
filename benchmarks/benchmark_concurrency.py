
import asyncio
import statistics
import tempfile
import time

import httpx

from src.voxguard.main import app
from src.voxguard.api import routes
from src.voxguard.storage.repository import AuditRepository


def create_payload(index):
    return {
        "call_id": f"CONCURRENT_BENCH_{index}",
        "agent_id": f"AGENT_{index % 10:02d}",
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


async def run_concurrent_benchmark(
    total_calls=500,
    concurrency=10,
):
    original_repository = routes.repository

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            routes.repository = AuditRepository(
                f"{temp_dir}/concurrent_benchmark.db"
            )

            transport = httpx.ASGITransport(app=app)

            async with httpx.AsyncClient(
                transport=transport,
                base_url="http://voxguard.local",
                timeout=30.0,
            ) as client:

                semaphore = asyncio.Semaphore(concurrency)
                latencies = []
                failures = []

                async def send_request(index):
                    async with semaphore:

                        payload = create_payload(index)

                        start = time.perf_counter()

                        try:
                            response = await client.post(
                                "/api/v1/evaluate",
                                json=payload,
                            )

                            elapsed = (
                                time.perf_counter() - start
                            ) * 1000

                            if response.status_code == 200:
                                latencies.append(elapsed)
                            else:
                                failures.append(
                                    {
                                        "call_id": payload["call_id"],
                                        "status": response.status_code,
                                        "response": response.text,
                                    }
                                )

                        except Exception as error:
                            failures.append(
                                {
                                    "call_id": payload["call_id"],
                                    "error": str(error),
                                }
                            )

                print("\nStarting concurrent benchmark...")
                print(f"Total calls: {total_calls}")
                print(f"Concurrency: {concurrency}")

                start_time = time.perf_counter()

                await asyncio.gather(
                    *[
                        send_request(index)
                        for index in range(total_calls)
                    ]
                )

                total_duration = (
                    time.perf_counter() - start_time
                )

                successful_calls = len(latencies)

                throughput = (
                    successful_calls / total_duration
                    if total_duration > 0
                    else 0
                )

                print("\n===== VOXGUARD CONCURRENT BENCHMARK =====")

                print(f"Total calls: {total_calls}")
                print(f"Successful calls: {successful_calls}")
                print(f"Failed calls: {len(failures)}")
                print(f"Concurrency: {concurrency}")
                print(f"Duration: {total_duration:.4f} seconds")
                print(f"Throughput: {throughput:.2f} calls/second")

                if latencies:
                    print(
                        f"Average latency: "
                        f"{statistics.mean(latencies):.4f} ms"
                    )

                    print(
                        f"Median latency: "
                        f"{statistics.median(latencies):.4f} ms"
                    )

                    if len(latencies) >= 2:
                        percentiles = statistics.quantiles(
                            latencies,
                            n=100,
                        )

                        print(
                            f"P95 latency: "
                            f"{percentiles[94]:.4f} ms"
                        )

                        print(
                            f"P99 latency: "
                            f"{percentiles[98]:.4f} ms"
                        )

                if failures:
                    print("\nFirst five failures:")

                    for failure in failures[:5]:
                        print(failure)

                # Verify that all successful requests were persisted.
                summary = routes.repository.get_summary()

                print(
                    "\nPersisted audit records:",
                    summary["total_calls"],
                )

    finally:
        routes.repository = original_repository

if __name__ == "__main__":
    async def main():
        for run in range(1, 4):
            print(f"\n========== RUN {run} ==========")

            await run_concurrent_benchmark(
                total_calls=1000,
                concurrency=10,
            )

    asyncio.run(main())