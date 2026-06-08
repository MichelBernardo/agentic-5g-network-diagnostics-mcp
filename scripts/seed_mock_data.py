import os
import json
import psycopg2
from pgvector.psycopg2 import register_vector
from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()

embedder = NVIDIAEmbeddings(model="nvidia/nv-embedqa-e5-v5")

# DB parameters
DB_PARAMS = {
    "dbname": "diagnostics_db",
    "user": "admin",
    "password": "admin",
    "host": "localhost",
    "port": "5433"
}

# Mocked Data: Open RAN Policies (RAG)
MOCK_POLICIES = [
    {
        "equipment": "Intel_L1_Accelerator",
        "section": "Slicing Limitations",
        "content": "The current L1 accelerator card (Intel) used for the F1 interface between the O-DU and O-CU has restricted support for Network Slicing. Currently, hardware-based allocation of PRBs (Physical Resource Blocks) only supports the eMBB profile. Attempts to instantiate slices for URLLC (Ultra-Reliable Low-Latency Communication) or mMTC (Massive Machine Type Communications) profiles will result in a fallback to software processing, increasing MAC layer latency."
    },
    {
        "equipment": "5G_Controller",
        "section": "Backhaul Routing Policies",
        "content": "To maintain the SLA requirements for the 5G project, all traffic identified with QCI (QoS Class Identifier) levels 1 or 2 must be prioritized and routed through low-latency fiber optic interfaces. If the O-CU throughput exceeds 10 Gbps, load balancing must transfer the signaling traffic to the secondary interface."
    },
    {
        "equipment": "O-RU_Radio_Unit",
        "section": "Power Management",
        "content": "During off-peak hours (02:00 to 05:00), if 5G NR cell utilization drops below 15%, the O-RU must enter partial sleep mode (Sleep Mode T1), deactivating secondary MIMO transmission antennas."
    }
]

# Mocked Data: Telemetry Logs
MOCK_LOGS = [
    {
        "component": "O-DU_MAC_Scheduler",
        "message": "Failed to allocate hardware resources to Slice ID 4 (URLLC). Intel's L1 controller rejected the request. Initiating fallback to software processing.",
        "metrics": {"latency_ms": 12.5, "cpu_usage_percent": 88, "slice_type": "URLLC"}
    },
    {
        "component": "5G_Transport_Node",
        "message": "Jitter alarm detected in the GTP-U tunnel of the F1-U interface. SLA requirements may be compromised.",
        "metrics": {"jitter_ms": 4.2, "packet_loss_percent": 0.01, "throughput_gbps": 8.5}
    },
    {
        "component": "O-CU_CP",
        "message": "RRC signaling overload detected. mMTC type devices attempting simultaneous registration.",
        "metrics": {"active_connections": 45000, "rrc_setup_success_rate": 92.5}
    }
]

def get_embedding(text: str) -> list[float]:
    """Generates text embedding using NVIDIA via Langchain."""
    return embedder.embed_query(text)

def seed_database():
    print("Connecting to the database...")
    conn = psycopg2.connect(**DB_PARAMS)
    register_vector(conn)
    cursor = conn.cursor()

    try:
        # Insert Policies (with Embeddings)
        print("Generating embeddings via NVIDIA AI Endpoints and inserting Open RAN policies...")
        for policy in MOCK_POLICIES:
            embedding = get_embedding(policy["content"])
            cursor.execute(
                """
                INSERT INTO policies (equipment_name, section_title, content, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                (policy["equipment"], policy["section"], policy["content"], embedding)
            )
        
        # Insert Telemetry Logs
        print("Inserting simulated telemetry logs...")
        for log in MOCK_LOGS:
            cursor.execute(
                """
                INSERT INTO telemetry_logs (timestamp, component, message, metrics)
                VALUES (%s, %s, %s, %s)
                """,
                (datetime.now(), log["component"], log["message"], json.dumps(log["metrics"]))
            )

        conn.commit()
        print("✅ Seed completed successfully! The database is ready for integration with the MCP server.")

    except Exception as e:
        conn.rollback()
        print(f"❌ Error during seed: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    seed_database()