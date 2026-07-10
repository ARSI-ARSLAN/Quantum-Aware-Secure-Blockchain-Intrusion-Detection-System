"""
IIoT Traffic Simulation Engine for QASB-IDS.
Generates realistic synthetic industrial network traffic.
Supports multi-dataset feature schemas: synthetic, swat, xiiotid.
"""

import random
import numpy as np
import os
import json


DEVICE_PREFIXES = [
    "IIoT-Sensor", "PLC-Unit", "SCADA-Node", "RTU-Module",
    "HMI-Panel", "Gateway-Hub", "Edge-Device", "Actuator"
]

PROTOCOL_MAP = {0: "TCP", 1: "UDP", 2: "HTTP", 3: "MQTT"}

SAVED_MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                               "ml_model", "saved_model")


def generate_device_id():
    """Generate a realistic IIoT device identifier."""
    prefix = random.choice(DEVICE_PREFIXES)
    number = random.randint(1, 50)
    return f"{prefix}-{number:02d}"


def _get_dataset_features(dataset_name):
    """Load feature list from a dataset's meta.json."""
    meta_path = os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_meta.json")
    if os.path.exists(meta_path):
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        return meta.get("features", [])
    return []


# ─── Synthetic Dataset Traffic (9 features) ───────────────────────────────────

def generate_traffic(attack_type="normal"):
    """
    Generate a single realistic IIoT packet with 9 features (synthetic dataset).

    Args:
        attack_type: "normal", "dos", "injection", "malware", or "suspicious"

    Returns:
        dict with packet features
    """
    attack_type = attack_type.lower().strip()

    if attack_type == "dos":
        return {
            "packet_size": random.randint(800, 1500),
            "duration": round(random.uniform(0.001, 0.5), 4),
            "protocol": random.choice([0, 1]),
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([80, 443, 8080]),
            "failed_attempts": random.randint(0, 2),
            "login_flag": random.choice([0, 0, 0, 1]),
            "request_rate": round(random.uniform(500, 1000), 2),
            "entropy_score": round(random.uniform(1.0, 4.0), 4)
        }

    elif attack_type == "injection":
        return {
            "packet_size": random.randint(200, 900),
            "duration": round(random.uniform(0.5, 5.0), 4),
            "protocol": random.choice([0, 2]),
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([80, 443, 8080, 502]),
            "failed_attempts": random.randint(5, 10),
            "login_flag": 1,
            "request_rate": round(random.uniform(10, 200), 2),
            "entropy_score": round(random.uniform(2.0, 5.0), 4)
        }

    elif attack_type == "malware":
        return {
            "packet_size": random.randint(100, 1200),
            "duration": round(random.uniform(1.0, 10.0), 4),
            "protocol": random.choice([0, 1, 3]),
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([502, 1883, 4840, 47808]),
            "failed_attempts": random.randint(0, 3),
            "login_flag": random.choice([0, 1]),
            "request_rate": round(random.uniform(5, 150), 2),
            "entropy_score": round(random.uniform(6.0, 8.0), 4)
        }

    elif attack_type == "suspicious":
        return {
            "packet_size": random.randint(500, 1300),
            "duration": round(random.uniform(0.1, 7.0), 4),
            "protocol": random.choice([0, 1, 2, 3]),
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([80, 443, 502, 1883, 8080]),
            "failed_attempts": random.randint(2, 5),
            "login_flag": random.choice([0, 1, 1]),
            "request_rate": round(random.uniform(100, 500), 2),
            "entropy_score": round(random.uniform(3.5, 6.0), 4)
        }

    else:  # normal
        return {
            "packet_size": random.randint(64, 800),
            "duration": round(random.uniform(0.01, 3.0), 4),
            "protocol": random.choices([0, 1, 2, 3], weights=[40, 30, 20, 10])[0],
            "src_port": random.randint(1024, 65535),
            "dst_port": random.choice([80, 443, 1883, 8080, 502]),
            "failed_attempts": random.choice([0, 0, 0, 0, 1]),
            "login_flag": random.choice([0, 0, 0, 0, 1]),
            "request_rate": round(random.uniform(1, 100), 2),
            "entropy_score": round(random.uniform(0.0, 3.5), 4)
        }


# ─── SWaT Dataset Traffic (51 sensor/actuator features) ──────────────────────

# Realistic ranges for SWaT sensor readings (based on actual SWaT testbed data)
SWAT_FEATURE_RANGES = {
    # Process 1: Raw Water
    "FIT101": (0.0, 5.0),     # Flow meter
    "LIT101": (200.0, 800.0), # Level indicator
    "MV101":  (0, 2),         # Motorized valve (discrete)
    "P101":   (0, 2),         # Pump (discrete)
    "P102":   (0, 2),         # Pump (discrete)
    # Process 2: Chemical dosing
    "AIT201": (100.0, 300.0), # Analyzer
    "AIT202": (5.0, 9.0),     # pH analyzer
    "AIT203": (100.0, 500.0), # ORP analyzer
    "FIT201": (0.0, 5.0),     # Flow meter
    "MV201":  (0, 2),
    "P201":   (0, 2),
    "P202":   (0, 2),
    "P203":   (0, 2),
    "P204":   (0, 2),
    "P205":   (0, 2),
    "P206":   (0, 2),
    # Process 3: Ultrafiltration
    "DPIT301": (-5.0, 50.0),  # Differential pressure
    "FIT301":  (0.0, 5.0),
    "LIT301":  (200.0, 1000.0),
    "MV301":   (0, 2),
    "MV302":   (0, 2),
    "MV303":   (0, 2),
    "MV304":   (0, 2),
    "P301":    (0, 2),
    "P302":    (0, 2),
    # Process 4: Dechlorination
    "AIT401": (100.0, 400.0),
    "AIT402": (100.0, 400.0),
    "FIT401": (0.0, 5.0),
    "LIT401": (200.0, 1000.0),
    "P401":   (0, 2),
    "P402":   (0, 2),
    "P403":   (0, 2),
    "P404":   (0, 2),
    "UV401":  (0, 2),
    # Process 5: Reverse osmosis
    "AIT501": (100.0, 500.0),
    "AIT502": (5.0, 9.0),
    "AIT503": (100.0, 500.0),
    "AIT504": (100.0, 500.0),
    "FIT501": (0.0, 5.0),
    "FIT502": (0.0, 5.0),
    "FIT503": (0.0, 3.0),
    "FIT504": (0.0, 3.0),
    "P501":   (0, 2),
    "P502":   (0, 2),
    "PIT501": (0.0, 100.0),
    "PIT502": (0.0, 100.0),
    "PIT503": (0.0, 100.0),
    # Process 6: Backwash
    "FIT601": (0.0, 5.0),
    "P601":   (0, 2),
    "P602":   (0, 2),
    "P603":   (0, 2),
}


def generate_swat_traffic(attack_type="normal"):
    """
    Generate synthetic traffic matching SWaT dataset feature schema.

    For 'attack' types, some sensor values are pushed to anomalous ranges
    to simulate real ICS attacks (sensor spoofing, actuator manipulation, etc.).
    """
    features = _get_dataset_features("swat")
    if not features:
        features = list(SWAT_FEATURE_RANGES.keys())

    attack_type = attack_type.lower().strip()
    is_attack = attack_type != "normal"

    result = {}
    for feat in features:
        low, high = SWAT_FEATURE_RANGES.get(feat, (0.0, 1.0))

        # Discrete actuator/pump features
        if isinstance(low, int) and isinstance(high, int) and high <= 2:
            if is_attack and random.random() < 0.3:
                # Anomalous: flip state unexpectedly
                result[feat] = random.choice([0, 2]) if random.random() < 0.5 else 1
            else:
                result[feat] = random.choice([0, 1, 2])
        else:
            # Continuous sensor readings
            if is_attack and random.random() < 0.35:
                # Anomalous: push outside normal range or spike
                spike = random.choice(["high", "low", "extreme"])
                if spike == "high":
                    result[feat] = round(random.uniform(high, high * 1.5), 4)
                elif spike == "low":
                    result[feat] = round(random.uniform(low * 0.3, low), 4)
                else:
                    result[feat] = round(random.uniform(high * 1.5, high * 2.5), 4)
            else:
                result[feat] = round(random.uniform(low, high), 4)

    return result


# ─── XIIoTID Dataset Traffic (58 network + system features) ───────────────────

XIIOTID_FEATURE_RANGES = {
    # Network flow features
    "Scr_port": (1024, 65535),
    "Des_port": (1, 65535),
    "Duration": (0.0, 300.0),
    "Scr_bytes": (0, 100000),
    "Des_bytes": (0, 100000),
    "missed_bytes": (0, 5000),
    # Binary flags
    "is_syn_only": (0, 1),
    "Is_SYN_ACK": (0, 1),
    "is_pure_ack": (0, 1),
    "is_with_payload": (0, 1),
    "FIN or RST": (0, 1),
    "Bad_checksum": (0, 1),
    "is_SYN_with_RST": (0, 1),
    # Packet counts
    "Scr_pkts": (0, 5000),
    "Scr_ip_bytes": (0, 500000),
    "Des_pkts": (0, 5000),
    "Des_ip_bytes": (0, 500000),
    # Alert
    "anomaly_alert": (0, 1),
    # Aggregated metrics
    "total_bytes": (0, 1000000),
    "total_packet": (0, 10000),
    "paket_rate": (0.0, 10000.0),
    "byte_rate": (0.0, 1000000.0),
    # Ratios
    "Scr_packts_ratio": (0.0, 1.0),
    "Des_pkts_ratio": (0.0, 1.0),
    "Scr_bytes_ratio": (0.0, 1.0),
    "Des_bytes_ratio": (0.0, 1.0),
    # System metrics
    "Avg_user_time": (0.0, 100.0),
    "Std_user_time": (0.0, 50.0),
    "Avg_nice_time": (0.0, 50.0),
    "Std_nice_time": (0.0, 20.0),
    "Avg_system_time": (0.0, 100.0),
    "Std_system_time": (0.0, 50.0),
    "Avg_iowait_time": (0.0, 100.0),
    "Std_iowait_time": (0.0, 50.0),
    "Avg_ideal_time": (0.0, 100.0),
    "Std_ideal_time": (0.0, 50.0),
    # Disk I/O
    "Avg_tps": (0.0, 1000.0),
    "Std_tps": (0.0, 500.0),
    "Avg_rtps": (0.0, 500.0),
    "Std_rtps": (0.0, 250.0),
    "Avg_wtps": (0.0, 500.0),
    "Std_wtps": (0.0, 250.0),
    # Load / Memory
    "Avg_ldavg_1": (0.0, 10.0),
    "Std_ldavg_1": (0.0, 5.0),
    "Avg_kbmemused": (0, 16000000),
    "Std_kbmemused": (0, 5000000),
    # Process / Context switches
    "Avg_num_Proc/s": (0.0, 500.0),
    "Std_num_proc/s": (0.0, 200.0),
    "Avg_num_cswch/s": (0.0, 50000.0),
    "std_num_cswch/s": (0.0, 20000.0),
    # Security indicators
    "OSSEC_alert": (0, 1),
    "OSSEC_alert_level": (0, 15),
    "Login_attempt": (0, 1),
    "Succesful_login": (0, 1),
    "File_activity": (0, 1),
    "Process_activity": (0, 1),
    "read_write_physical.process": (0, 1),
    "is_privileged": (0, 1),
}

# Attack profiles for XIIoTID attack categories
XIIOTID_ATTACK_PROFILES = {
    "dos": {
        "paket_rate": (5000.0, 10000.0),
        "byte_rate": (500000.0, 1000000.0),
        "total_packet": (5000, 10000),
        "total_bytes": (500000, 1000000),
        "Scr_pkts": (2000, 5000),
        "anomaly_alert": (1, 1),
    },
    "injection": {
        "Bad_checksum": (1, 1),
        "is_SYN_with_RST": (1, 1),
        "OSSEC_alert": (1, 1),
        "OSSEC_alert_level": (8, 15),
        "File_activity": (1, 1),
        "is_privileged": (1, 1),
    },
    "malware": {
        "Process_activity": (1, 1),
        "File_activity": (1, 1),
        "is_privileged": (1, 1),
        "OSSEC_alert": (1, 1),
        "OSSEC_alert_level": (10, 15),
        "Avg_system_time": (50.0, 100.0),
        "Avg_kbmemused": (10000000, 16000000),
    },
    "suspicious": {
        "Login_attempt": (1, 1),
        "Succesful_login": (0, 0),
        "OSSEC_alert": (1, 1),
        "OSSEC_alert_level": (4, 10),
        "anomaly_alert": (1, 1),
    },
}


def generate_xiiotid_traffic(attack_type="normal"):
    """
    Generate synthetic traffic matching XIIoTID dataset feature schema.

    For attack types, specific features are pushed to anomalous ranges
    matching real XIIoTID attack categories.
    """
    features = _get_dataset_features("xiiotid")
    if not features:
        features = list(XIIOTID_FEATURE_RANGES.keys())

    attack_type = attack_type.lower().strip()
    attack_overrides = XIIOTID_ATTACK_PROFILES.get(attack_type, {})

    result = {}
    for feat in features:
        # Check if this feature has an attack override
        if feat in attack_overrides:
            low, high = attack_overrides[feat]
        else:
            low, high = XIIOTID_FEATURE_RANGES.get(feat, (0.0, 1.0))

        # Integer features (binary flags, counts, ports)
        if isinstance(low, int) and isinstance(high, int):
            result[feat] = random.randint(low, high)
        else:
            result[feat] = round(random.uniform(low, high), 4)

    return result


# ─── Unified Entry Points ─────────────────────────────────────────────────────

def generate_traffic_for_dataset(dataset_name, attack_type="normal"):
    """
    Generate traffic appropriate for the specified dataset.

    Args:
        dataset_name: "synthetic", "swat", or "xiiotid"
        attack_type: "normal", "dos", "injection", "malware", or "suspicious"

    Returns:
        dict with feature values matching the dataset's expected schema
    """
    dataset_name = dataset_name.lower().strip()

    if dataset_name == "swat":
        return generate_swat_traffic(attack_type)
    elif dataset_name == "xiiotid":
        return generate_xiiotid_traffic(attack_type)
    else:
        return generate_traffic(attack_type)


def generate_batch(n, attack_type="normal"):
    """Generate a batch of n traffic samples."""
    return [generate_traffic(attack_type) for _ in range(n)]


def generate_mixed_batch(n):
    """Generate a mixed batch of traffic with realistic distribution."""
    types = (
        ["normal"] * int(n * 0.7) +
        ["dos"] * int(n * 0.12) +
        ["injection"] * int(n * 0.08) +
        ["malware"] * int(n * 0.06) +
        ["suspicious"] * int(n * 0.04)
    )
    # Pad to n if needed
    while len(types) < n:
        types.append("normal")

    random.shuffle(types)
    return [(t, generate_traffic(t), generate_device_id()) for t in types[:n]]


if __name__ == "__main__":
    # Quick test for all datasets
    for dataset in ["synthetic", "swat", "xiiotid"]:
        print(f"\n{'='*60}")
        print(f"Dataset: {dataset.upper()}")
        print(f"{'='*60}")
        for t in ["normal", "dos", "injection"]:
            pkt = generate_traffic_for_dataset(dataset, t)
            print(f"\n  {t.upper()} ({len(pkt)} features):")
            for k, v in list(pkt.items())[:5]:
                print(f"    {k}: {v}")
            if len(pkt) > 5:
                print(f"    ... and {len(pkt)-5} more features")
