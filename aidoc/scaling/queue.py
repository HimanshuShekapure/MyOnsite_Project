import json
from typing import Any

try:
    from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
except Exception:  # optional dependency
    AIOKafkaProducer = None
    AIOKafkaConsumer = None


class KafkaQueue:
    def __init__(self, bootstrap_servers: str, topic: str) -> None:
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic

    async def send(self, key: str, value: Any) -> None:
        if AIOKafkaProducer is None:
            return
        producer = AIOKafkaProducer(bootstrap_servers=self.bootstrap_servers)
        await producer.start()
        try:
            await producer.send_and_wait(self.topic, json.dumps(value).encode("utf-8"), key=key.encode("utf-8"))
        finally:
            await producer.stop()


