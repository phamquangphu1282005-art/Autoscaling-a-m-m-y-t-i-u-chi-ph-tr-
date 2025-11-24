import requests, time, subprocess, json

CLOUDS = {
    "cloud-a": "worker-a:5000",
    "cloud-b": "worker-b:5000",
    "cloud-c": "worker-c:5000"
}

KUBE_CONTEXT = {
    "cloud-a": "kind-cloud-a",
    "cloud-b": "kind-cloud-b",
    "cloud-c": "kind-cloud-c"
}

w_latency = 0.7
w_cost = 0.3

def get_metrics(url):
    try:
        r = requests.get(f"http://{url}/metrics", timeout=1)
        if r.status_code == 200:
            return r.json()
    except:
        pass
    return {"latency": 200, "cpu": 0, "cost": 0.05}

def choose_cloud(metrics):
    scores = {}
    for c, m in metrics.items():
        scores[c] = w_latency * (1 / m["latency"]) + w_cost * (1 / m["cost"])
    return max(scores, key=scores.get)

def scale_worker(cloud, replicas):
    kube_ctx = KUBE_CONTEXT[cloud]
    print(f"Scaling {cloud} (context={kube_ctx}) to {replicas} workers")
    subprocess.run([
        "kubectl", "--context", kube_ctx,
        "scale", "deployment/worker-deployment",
        f"--replicas={replicas}"
    ])

def save_status(replicas):
    with open("../dashboard/status.json", "w") as f:
        json.dump(replicas, f)

if __name__ == "__main__":
    while True:
        metrics = {c: get_metrics(url) for c, url in CLOUDS.items()}
        best_cloud = choose_cloud(metrics)

        print("Metrics:", metrics)
        print("Best cloud to scale:", best_cloud)

        scale_worker(best_cloud, 3)

        replicas = {
            "cloud-a": 0,
            "cloud-b": 0,
            "cloud-c": 0
        }
        replicas[best_cloud] = 3  # cloud được chọn = 3 worker

        save_status(replicas)

        time.sleep(10)