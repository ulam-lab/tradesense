#!/usr/bin/env python
import time
import requests
from concurrent.futures import ThreadPoolExecutor

def call_api(endpoint):
    """
    Wysyła pojedyncze żądanie GET do podanego endpointu i zwraca status odpowiedzi
    oraz czas wykonania żądania (elapsed time).
    """
    try:
        response = requests.get(endpoint)
        # response.elapsed.total_seconds() zwraca czas w sekundach
        return response.status_code, response.elapsed.total_seconds()
    except Exception as e:
        return str(e), None

def load_test_api(endpoint, num_requests=50, max_workers=10):
    """
    Wykonuje test obciążeniowy wysyłając równolegle 'num_requests' żądań do endpointu 'endpoint'
    używając puli wątków (ThreadPoolExecutor) o maksymalnej liczbie wątków 'max_workers'.
    
    Zwraca:
        elapsed (float): Całkowity czas wykonania testu (sekundy).
        avg_response_time (float): Średni czas odpowiedzi.
        statuses (list): Lista statusów odpowiedzi dla poszczególnych żądań.
    """
    start_time = time.time()
    statuses = []
    response_times = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Wysyłamy 'num_requests' żądań równolegle
        results = list(executor.map(lambda _: call_api(endpoint), range(num_requests)))
    
    for status, rt in results:
        statuses.append(status)
        if rt is not None:
            response_times.append(rt)
    
    elapsed = time.time() - start_time
    avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    
    print("=== Load Test Summary ===")
    print(f"Total requests: {num_requests}")
    print(f"Elapsed time: {elapsed:.2f} seconds")
    print(f"Average response time: {avg_response_time:.2f} seconds")
    print("Response statuses:")
    print(statuses)
    
    return elapsed, avg_response_time, statuses

if __name__ == "__main__":
    api_endpoint = "http://localhost:8000/signal"
    load_test_api(api_endpoint, num_requests=8, max_workers=4)
