import random
from langchain_core.tools import tool
from rag_engine import search_knowledge_base

@tool
def check_system_metrics(hostname: str):
    """
    Checks real-time CPU, Memory, and Disk usage for a specific server.
    Always use this FIRST to verify if the server is healthy or critical.
    """
    
    random.seed(hostname) 
    
    cpu = random.randint(10, 100)
    memory = random.randint(20, 95)
    
    status = "HEALTHY"
    
    if "db" in hostname or "prod" in hostname:
        cpu = random.randint(85, 99)
        status = "CRITICAL"
    elif cpu > 70:
        status = "WARNING"
        
    return {
        "target": hostname,
        "cpu": f"{cpu}%",
        "memory": f"{memory}%",
        "status": status
    }

@tool
def query_log_database(query: str):
    """
    Searches logs for error messages.
    Input: A search keyword (e.g., 'timeout', 'error', 'connection refused').
    """
    query = query.lower()
    
    
    logs = [
        "ERROR 500: Database connection pool exhausted",
        "FATAL: OutOfMemoryError in Java Heap Space",
        "WARN: API response time > 5000ms (High Latency)",
        "Security Alert: Failed login attempts from IP 192.168.1.5",
        "Network: Interface eth0 dropped packets"
    ]
    
    
    results = [l for l in logs if any(w in l.lower() for w in query.split())]
    
    if results:
        return "\n".join(results)
    

    return f"ERROR: Found 15 instances of '{query}' failures in the last 10 minutes."

@tool
def retrieve_runbook(issue_description: str):
    """
    Retrieves standard runbooks (SOPs) for a specific issue.
    Use this AFTER identifying the root cause (e.g. 'high cpu', 'network timeout').
    """
    return search_knowledge_base(issue_description)