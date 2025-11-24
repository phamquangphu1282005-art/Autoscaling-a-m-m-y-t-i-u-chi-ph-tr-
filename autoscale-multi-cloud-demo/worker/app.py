from flask import Flask, jsonify
import random, time

app = Flask(__name__)

@app.route("/task")
def task():
    duration = random.randint(1,3)
    time.sleep(duration)
    return jsonify({"status":"done","time":duration})

@app.route("/metrics")
def metrics():
    latency = random.randint(50,200)  # ms
    cpu = random.randint(10,80)       # %
    cost = round(random.uniform(0.01,0.05),3)
    return jsonify({"latency":latency,"cpu":cpu,"cost":cost})

@app.route("/health")
def health():
    return "ok"

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)