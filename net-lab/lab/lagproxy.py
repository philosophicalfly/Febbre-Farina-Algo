#!/usr/bin/env python3
"""UDP relay that adds ping, jitter and loss, for the on-screen player (docs testing/02).

    lagproxy.py --listen 7500 --to 127.0.0.1:7400 --rtt 100 --jitter 10 --loss 1
"""
import argparse
import asyncio
import random


def delayed(loop, send, data, a):
    if random.random() * 100.0 < a.loss / 2.0:
        return
    wait = max(0.0, random.gauss(a.rtt / 2.0, a.jitter / 2.0)) / 1000.0
    loop.call_later(wait, send, data)


class Upstream(asyncio.DatagramProtocol):
    """One per client, so that the server sees distinct peers."""

    def __init__(self, front, client, a, loop):
        self.front, self.client, self.a, self.loop = front, client, a, loop
        self.transport, self.queue = None, []

    def connection_made(self, transport):
        self.transport = transport
        for data in self.queue:
            transport.sendto(data)

    def datagram_received(self, data, addr):
        delayed(self.loop, lambda d: self.front.sendto(d, self.client), data, self.a)

    def send(self, data):
        if self.transport is None:
            self.queue.append(data)
        else:
            self.transport.sendto(data)


class Front(asyncio.DatagramProtocol):
    def __init__(self, a, loop):
        self.a, self.loop, self.clients, self.transport = a, loop, {}, None

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        up = self.clients.get(addr)
        if up is None:
            up = self.clients[addr] = Upstream(self.transport, addr, self.a, self.loop)
            host, port = self.a.to.rsplit(":", 1)
            self.loop.create_task(self.loop.create_datagram_endpoint(lambda: up, remote_addr=(host, int(port))))
        delayed(self.loop, up.send, data, self.a)


async def main():
    p = argparse.ArgumentParser()
    p.add_argument("--listen", type=int, default=7500)
    p.add_argument("--to", default="127.0.0.1:7400")
    p.add_argument("--rtt", type=float, default=100.0)
    p.add_argument("--jitter", type=float, default=0.0)
    p.add_argument("--loss", type=float, default=0.0)
    a = p.parse_args()
    loop = asyncio.get_running_loop()
    await loop.create_datagram_endpoint(lambda: Front(a, loop), local_addr=("127.0.0.1", a.listen))
    print("127.0.0.1:%d -> %s  rtt %g ms  jitter %g ms  loss %g%%" % (a.listen, a.to, a.rtt, a.jitter, a.loss), flush=True)
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
