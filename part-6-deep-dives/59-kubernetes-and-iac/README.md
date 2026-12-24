# 59 · Kubernetes, infrastructure as code and cloud basics

> **In one minute:** You tell Kubernetes the state you want ("three copies of this image") and it keeps working until reality matches. Infrastructure as code does the same for servers, networks and databases. Both are powerful, and both are too much for a small project.

<details><summary><b>বাংলায় সহজ করে</b></summary>

Kubernetes হলো একজন পরিশ্রমী ম্যানেজার। তুমি বলো "সবসময় ৩ জন cashier থাকবে"। একজন অসুস্থ হলে সে নিজেই আরেকজন বসায়। কীভাবে করবে বলতে হয় না, শুধু **কী চাও** বলতে হয়।

**Terraform:** বাড়ির নকশা কাগজে আঁকা। নকশা থাকলে একই বাড়ি বারবার বানানো যায়, আর নকশা দেখে বোঝা যায় কী বদলেছে। Website এ ঢুকে click করে বানালে পরে কেউ মনে রাখতে পারে না কী করা হয়েছিল।

ছোট project এর জন্য Kubernetes হলো একটা চায়ের দোকানে ৫০ জন ম্যানেজার রাখা। আগে Docker Compose দিয়ে শুরু করো।
</details>

## Objects you need to know

| Object | Job |
|---|---|
| **Pod** | One or more containers together; comes and goes |
| **Deployment** | Keeps N equal pods running; rolling updates and going back |
| **StatefulSet** | Pods with a fixed name and disk (databases) |
| **Job / CronJob** | Runs once / on a schedule |
| **Service** | A stable name and address for changing pods |
| **Ingress / Gateway API** | The door from outside: domains, TLS, paths |
| **ConfigMap / Secret** | Settings. A Secret is only base64, so protect access to it. |
| **Namespace** | Separate rooms |
| **HPA** | More pods when there is more load |

## A deployment to learn from

[`deployment.yaml`](deployment.yaml) contains the parts people forget:

- **Probes:** readiness and liveness (lesson 13), and a *startup* probe for slow starts
- **`requests`** (reserved, used for placing the pod) and **`limits`** (the maximum). Over the memory limit → killed; over the CPU limit → slowed down.
- `preStop` sleep and a grace period (lesson 26)
- Not root, no privilege escalation, read-only file system
- **PodDisruptionBudget:** during maintenance, never fewer than two

```bash
kubectl get pods
kubectl describe pod <name>        # read the Events at the bottom!
kubectl logs <name> --previous     # logs of the crashed one
kubectl rollout undo deployment/api
kubectl port-forward service/api 8000:80
```

| You see | Usually |
|---|---|
| `ImagePullBackOff` | Wrong image name or no access |
| `CrashLoopBackOff` | The app exits: read `--previous` logs |
| `OOMKilled` | Memory limit too low, or a leak |
| `Pending` | No machine has enough room for the `requests` |

**Migrations:** run them as a Job *before* the new version, not in every pod at the start.

## Around it

- **Helm:** packages with variables. **Kustomize:** small differences between environments.
- **GitOps** (Argo CD, Flux): the cluster follows a Git repository. Going back = `git revert`.
- **Service mesh** (Istio, Linkerd): mTLS, retries and measurements between services without changing code. Only for many services.
- **Operators:** programs that run complicated software for you, for example CloudNativePG for PostgreSQL.

## Infrastructure as code

```hcl
resource "aws_s3_bucket" "files" {
  bucket = "myapp-files-prod"
}
```

`terraform plan` shows what will change, `terraform apply` does it. (**OpenTofu** is an open-source fork.)

Rules: keep the **state file** in shared, locked storage, never in Git (it can contain secrets) · read the plan, especially every line with *destroy* · separate state for test and production · no changes by hand, or you get **drift**. **Ansible** is different: it sets up software *inside* existing servers.

## Cloud vocabulary

| Need | AWS | Google Cloud | Azure |
|---|---|---|---|
| Virtual server | EC2 | Compute Engine | Virtual Machines |
| Containers without servers | Fargate | Cloud Run | Container Apps |
| Functions | Lambda | Cloud Run functions | Functions |
| Files | S3 | Cloud Storage | Blob Storage |
| PostgreSQL | RDS, Aurora | Cloud SQL | Database for PostgreSQL |
| Queue | SQS | Pub/Sub | Service Bus |
| Permissions | IAM | IAM | Entra ID, RBAC |

**Region** = a place; **availability zone** = separate data centres in it. Put copies in two or three zones.

**Give programs roles, not keys.** Temporary credentials from the platform can't be left behind in a repository.

## Money

Surprises come from: outgoing traffic, NAT gateways, logs, forgotten test servers, and an endless loop of function calls. On the first day set a **budget alert**, and label resources with an owner.

## Exercise

Install `kind` or `minikube`, load the capstone's image and run it with `deployment.yaml`. Then delete a pod and watch. Break the image name and find the reason with `describe`.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-59)

## Check yourself

1. The new version starts, but no traffic arrives. What do you check?
2. When would you *not* use Kubernetes?

<details><summary>Answers</summary>

1. The readiness probe, and whether the Service's labels match the pods.
2. For one or a few services and a small team. A platform or one server with Compose is cheaper and simpler.
</details>

**Next:** [60 · AI backends: agents and MCP](../60-ai-agents-and-mcp/README.md)
