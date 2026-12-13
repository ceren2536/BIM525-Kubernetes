"""Tablo I için donanım/yazılım bilgisini env.json'a yazar."""
import json, platform, subprocess, sys
import psutil


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:
        return f"hata: {e}"


def main(out="results/env.json"):
    info = {
        "os": platform.platform(),
        "cpu_logical": psutil.cpu_count(logical=True),
        "cpu_physical": psutil.cpu_count(logical=False),
        "ram_gib": round(psutil.virtual_memory().total / 2**30, 1),
        "python": sys.version.split()[0],
        "minikube": run(["minikube", "version", "--short"]),
        "kubectl": run(["kubectl", "version", "--client", "-o", "json"]),
        "k8s_server": run(["kubectl", "version", "-o", "json"]),
        "docker": run(["docker", "version", "--format", "{{.Server.Version}}"]),
        "minikube_driver": run(["minikube", "profile", "list", "-o", "json"]),
        "locust": run([sys.executable, "-m", "locust", "--version"]),
        "node_resources": run(["kubectl", "get", "nodes", "-o",
                               "jsonpath={.items[0].status.capacity}"]),
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
    print(json.dumps(info, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
