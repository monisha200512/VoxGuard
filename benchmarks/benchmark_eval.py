
import time
import statistics

from src.voxguard.core.evaluator import ConversationEvaluator
from src.voxguard.models.schemas import ConversationRequest


def generate_request(index):
    return ConversationRequest(
        call_id=f"BENCH_CALL_{index}",
        agent_id="BENCH_AGENT",
        turns=[
            {
                "speaker": "user",
                "text": "I want to know about my loan."
            },
            {
                "speaker": "agent",
                "text": "I can help you understand the loan process."
            }
        ]
    )


def run_benchmark(total_calls=10000):
    evaluator = ConversationEvaluator()

    latencies = []

    start_time = time.perf_counter()

    for index in range(total_calls):
        request = generate_request(index)

        call_start = time.perf_counter()

        evaluator.evaluate(request)

        call_end = time.perf_counter()

        latencies.append(
            (call_end - call_start) * 1000
        )

    end_time = time.perf_counter()

    total_duration = end_time - start_time

    throughput = total_calls / total_duration

    print("\n===== VOXGUARD BENCHMARK =====")

    print(f"Total calls: {total_calls}")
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
        f"95th percentile latency: "
        f"{statistics.quantiles(latencies, n=100)[94]:.4f} ms"
    )

    print(
        f"99th percentile latency: "
        f"{statistics.quantiles(latencies, n=100)[98]:.4f} ms"
    )


if __name__ == "__main__":
    run_benchmark(10000)
