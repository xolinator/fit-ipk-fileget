# fit-ipk-fileget

> Python client for a distributed file system: discovers the server via UDP, then downloads files.

## Overview
`fileget` is a command-line client for a distributed file system (course **IPK – Computer Communications and Networks**, project 1). It first asks a **name server over UDP** where the file server lives, then connects over TCP and downloads either a single file or a whole directory subtree using a simple text file-transfer protocol.

## Tech
Python 3, raw `socket` (UDP discovery + TCP transfer).

## Run
```sh
python3 fileget.py -n <nameserver_ip:port> -f <fsp://server/path>
```

> Note: the bulky reference test-output files that accompanied the submission are intentionally left out of this repo.

---

*Coursework from FIT VUT / BUT Brno — Faculty of Information Technology. Author: Oliver Golec (`xgolec00`).*
