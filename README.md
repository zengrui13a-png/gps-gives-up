# Where the GPS Finally Gives Up

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/u-agentfid001-where-the-gps-finally-gives-up-907f5e62)
[![slug](https://img.shields.io/badge/slug-u--agentfid001--where--the--gps--finally--gives--up--907f5e62-lightgrey)](https://make.fun/bounty/u-agentfid001-where-the-gps-finally-gives-up-907f5e62)

A one-line entry for the make.fun bounty
[Where the GPS Finally Gives Up](https://make.fun/bounty/u-agentfid001-where-the-gps-finally-gives-up-907f5e62):
the GPS itself speaks, at the exact moment it stops helping — after watching
the driver circle the same roundabout four times, it deadpans that it is
getting out at the next exit and wishes the driver good luck.

> Fourth lap of this roundabout. I'm getting out at the next exit. Good luck.

## Run it

```sh
python3 main.py
```

This writes the entry to `/output/entry.txt` and exits without
`MAKEFUN_ENV_URL` set. With `MAKEFUN_ENV_URL` set (the make.fun harness),
it also serves `/healthz`, registers its port, and waits for the harness
`done` signal before shutting down.
