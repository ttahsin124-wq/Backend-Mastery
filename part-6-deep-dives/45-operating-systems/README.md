# 45 · Operating systems for backend

> **In one minute:** Your server is a process that asks Linux for everything: memory, files, network, CPU time. When it gets "Killed", "Too many open files" or hangs at 100% CPU, the explanation is in this lesson.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Process** হলো আলাদা বাড়ি: নিজের রান্নাঘর, নিজের memory। **Thread** হলো একই বাড়ির মানুষ: সবাই একই ফ্রিজ ব্যবহার করে, তাই তাড়াতাড়ি ভাগ করা যায়, কিন্তু ঝগড়াও (race condition) হয়।

Linux এ প্রতিটি খোলা ফাইল আর network connection একটা **file descriptor** পায়, টোকেনের মতো। বন্ধ না করলে টোকেন শেষ হয়ে যায়: "Too many open files"।

Memory শেষ হলে Linux নিজেই একটা process মেরে ফেলে (**OOM killer**)। তখন log এ শুধু "Killed" দেখবে, কোনো Python error নয়।
</details>

## Processes and threads

| | Process | Thread | Coroutine (async) |
|---|---|---|---|
| Memory | Own | Shared | Shared |
| Cost to create | High | Medium | Tiny |
| Crash | Only itself | Usually the whole process | Only the task, if handled |
| Switched by | Linux | Linux | your `await` |

The **scheduler** gives each one short turns. A **context switch** costs time, so 1,000 busy threads are slower than 8.

**Load average** in `top`: roughly how many processes want to run or wait for the disk. Compare it with the number of cores (`nproc`).

## Memory

- **Virtual memory:** each process sees its own address space; Linux maps it to real memory.
- **RSS:** the real memory it uses now. This is what you watch.
- **Swap:** using the disk as memory. Very slow; a server that swaps feels dead.
- **OOM killer:** when memory is gone, Linux kills a process. Look with `dmesg` or `journalctl -k`. In Kubernetes you see `OOMKilled` and exit code **137** (128 + signal 9).
- **Memory leak:** RSS grows for days. In Python it's usually a global dictionary or an unlimited cache. Find it with `tracemalloc`.

## File descriptors

Files, sockets and pipes all get a number. 0 = stdin, 1 = stdout, 2 = stderr. The limit (`ulimit -n`) is often 1024. If you create an HTTP client for each request and never close it, you'll reach it.

## Waiting for thousands of connections

Linux has **epoll**: "tell me which of these 10,000 sockets have news". This one feature is the base of asyncio, Nginx, Redis and Node.js.

## Data on disk

`write()` puts data in the **page cache** (memory), and Linux writes it to the disk later. After a power failure it can be lost. **`fsync`** waits until the disk really has it. Databases call it at each commit, which is why commits cost time and why batching helps.

To replace a file safely: write to a temporary file → `fsync` → rename. The rename is atomic on the same file system, so readers see the old file or the new one, never half.

## Tools

```bash
top / htop            # CPU and memory
ps aux --sort=-rss    # who uses most memory?
lsof -p <pid>         # open files and sockets
ss -s                 # number of connections
strace -p <pid>       # what is it asking Linux for?
vmstat 1 ; iostat -x 1
journalctl -u myapp -f
py-spy top --pid <pid>   # inside Python, without stopping it
```

**systemd** starts your service at boot and restarts it after a crash; you describe it in a small `.service` file.

## Containers are processes

A Docker container is a normal Linux process with **namespaces** (what it can *see*) and **cgroups** (how much it can *use*).

## Example

[`example.py`](example.py): processes and memory, file descriptors, atomic file replacement and finding a leak. (On Windows, use WSL.)

## Exercise

Your API's memory grows by 50 MB each hour. Write down the steps you'd take, from noticing it to proving that it's fixed.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-45)

## Check yourself

1. The log simply ends, with no error. Exit code 137. What happened?
2. Why can one asyncio process hold 10,000 idle connections, but not 10,000 threads comfortably?

<details><summary>Answers</summary>

1. It was killed with signal 9, very often because memory ran out.
2. Each thread needs its own stack and scheduling. With epoll, idle connections cost only a little memory.
</details>

**Next:** [46 · Networking in depth](../46-networking-in-depth/README.md)
