"""Optional streaming adapter. At-least-once delivery; no control output."""
import os,json
from urllib.request import Request,urlopen
from confluent_kafka import Consumer

def main():
    token=os.environ["AXIOMYN_API_KEY"]
    url=os.environ.get("AXIOMYN_URL","http://localhost:8000")+"/api/events"
    consumer=Consumer({"bootstrap.servers":os.environ["KAFKA_BROKERS"],"group.id":"axiomyn-shadow","enable.auto.commit":False,"auto.offset.reset":"earliest"})
    consumer.subscribe([os.environ.get("KAFKA_TOPIC","industrial.telemetry")])
    try:
        while True:
            msg=consumer.poll(1)
            if msg is None: continue
            if msg.error(): raise RuntimeError(str(msg.error()))
            payload=json.loads(msg.value())
            request=Request(url,data=json.dumps(payload,allow_nan=False).encode(),headers={"Content-Type":"application/json","X-API-Key":token},method="POST")
            with urlopen(request,timeout=15) as response:
                if response.status!=201: raise RuntimeError("Ingestion failed")
            consumer.commit(message=msg,asynchronous=False)
    finally: consumer.close()
if __name__=="__main__": main()
