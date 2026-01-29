import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

runbooks_data = [
    """
    TITLE: High CPU Usage in Database
    SYMPTOMS: Slow query response, high load average, connection timeouts.
    ROOT CAUSE: Often caused by unoptimized queries, stuck backup processes, or vacuuming.
    RESOLUTION:
    1. Run `top` to identify the PID consuming CPU.
    2. Check `pg_stat_activity` for long-running queries (>5 min).
    3. If query is stuck, terminate using `SELECT pg_terminate_backend(pid)`.
    4. Verify if automated backup is running.
    """,
    """
    TITLE: Network Latency / Packet Loss
    SYMPTOMS: Ping timeouts, intermittent connection errors, slow file transfers.
    ROOT CAUSE: Saturated bandwidth, faulty switch port, or firewall misconfiguration.
    RESOLUTION:
    1. Run `mtr <destination_ip>` to trace the route.
    2. Check interface errors: `netstat -i`.
    3. Verify Firewall rules: `sudo iptables -L -n`.
    4. If packet loss > 1%, escalate to Network Engineering.
    """,
    """
    TITLE: Disk Full / No Space Left on Device
    SYMPTOMS: 'No space left on device' error, services failing to start.
    ROOT CAUSE: Log files not rotating, or large temporary artifacts.
    RESOLUTION:
    1. Identify large directories: `du -sh /* | sort -hr`.
    2. Check docker overlay size: `docker system df`.
    3. Truncate logs: `truncate -s 0 /var/log/syslog`.
    """,
    """
    TITLE: Application 504 Gateway Timeout
    SYMPTOMS: Users see 504 error, load balancer logs show timeout.
    ROOT CAUSE: Backend application is unresponsive or overloaded.
    RESOLUTION:
    1. Check application logs for 'Out of Memory' or 'Deadlock'.
    2. Restart the application service: `systemctl restart app-service`.
    3. Check Load Balancer health checks.
    """
]


embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

print("⚡ Building RAG Knowledge Base...")
docs = [Document(page_content=text) for text in runbooks_data]
vector_db = FAISS.from_documents(docs, embeddings)

def search_knowledge_base(query: str):
    """Searches the vector DB for the most relevant runbook."""
    results = vector_db.similarity_search(query, k=1)
    if results:
        return results[0].page_content
    return "No specific runbook found. Follow general troubleshooting steps."