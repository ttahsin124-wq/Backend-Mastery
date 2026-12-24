# 20 · Object storage and file uploads

> **In one minute:** Put photos, videos and PDFs in **object storage** (like Amazon S3), not in your database or on the server's disk. Store only the file's *key* in the database.

<details><summary><b>বাংলায় সহজ করে</b></summary>

ছবি, video, PDF রাখবে object storage এ (যেমন S3)। Database এ রাখবে শুধু ফাইলের ঠিকানা (**key**)।

**Presigned URL** হলো সীমিত সময়ের gate pass: "এই একটা ঘরে, এই একটা কাজে, ৫ মিনিটের জন্য ঢুকতে পারবে"। এতে বড় ফাইল তোমার server এর উপর দিয়ে যায় না।

File এর নাম বা extension বিশ্বাস কোরো না, user যা খুশি লিখতে পারে। ভেতরের প্রথম কয়েকটা byte দেখো, আর নামটা নিজে বানাও।
</details>

🎥 Videos 24–25

## Why not the server's disk?

With three servers, the photo is on one and the next request goes to another. When a container restarts, its disk is gone. Object storage is shared, very durable, and grows without planning.

| | Object storage | Disk | Database |
|---|---|---|---|
| Good for | Files | Temporary work | Facts about files |
| Examples | S3, Cloudflare R2, Google Cloud Storage | | PostgreSQL |

Words: a **bucket** holds **objects**; each object has a **key** (`users/42/9f3c.jpg`), content and metadata. "Folders" are only part of the key's name.

## Presigned URLs: don't carry the file yourself

```mermaid
sequenceDiagram
    participant C as Client
    participant B as Backend
    participant S as Storage
    C->>B: I want to upload photo.jpg (2 MB, image/jpeg)
    B->>B: Allowed? Choose the key
    B-->>C: a URL that works for 5 minutes
    C->>S: PUT the file directly
    C->>B: Done
    B->>S: Is it really there? Which size and type?
    B->>B: Save the key in the database
```

A 2 GB video never touches your backend. The URL contains a **signature**, so nobody can change the key or the time limit. [`example.py`](example.py) builds the signing idea from zero.

For downloads: keep the bucket **private**, check permission, then give a short-lived URL. For public images, put a CDN in front.

**Multipart upload:** big files are sent in parts, in parallel, and only a failed part is sent again.

## Small uploads through FastAPI

```python
@app.post("/avatar")
def upload(file: UploadFile): ...
```

`UploadFile` keeps large files on disk instead of in memory. Limit the size with `FastAPI(max_body_size=5_000_000)`.

## Upload security

- **Choose the name yourself** (a UUID). A user's file name could be `../../etc/passwd`.
- **Check the content**, not the extension or `Content-Type`. Both are controlled by the user. Look at the first bytes ("magic numbers") or open the image with a library.
- **Limit the size**, and the image dimensions too. A tiny file can expand to a gigantic picture.
- **Serve user files from another domain**, so an uploaded HTML file can't act as your site.
- Scan for viruses if other people will download the files.

## Keep it tidy

- **Lifecycle rules** delete temporary files automatically and move old ones to cheaper storage.
- **Orphans:** files uploaded but never saved in the database. Upload to `tmp/` and move them after confirmation.
- Leaving the network ("egress") usually costs money, so check the price before you choose a provider.

## Practise for free

Run an S3-compatible server on your own computer with Docker and use the `boto3` library against it. Amazon, Cloudflare R2 and others accept the same calls.

## Exercise

Extend the example so the signed URL also fixes the maximum file size.

Tried it yourself? → [Solution](../../solutions/20_signed_max_size.py)

## Check yourself

1. Why is a presigned URL safer than giving the client your storage password?
2. Why is `Content-Type: image/png` not proof?

<details><summary>Answers</summary>

1. It allows one action, on one key, for a few minutes.
2. The client writes that header and can write anything.
</details>

**Next:** [Part 3 · 21 · Configuration](../../part-3-production-quality/21-configuration/README.md)
