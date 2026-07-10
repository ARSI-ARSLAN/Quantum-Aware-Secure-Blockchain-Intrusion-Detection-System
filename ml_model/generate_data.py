"""
Synthetic IIoT Dataset Generator for QASB-IDS
Generates 10,000 realistic industrial IoT traffic samples
with 5 classes: Normal, DoS, Injection, Malware, Suspicious
"""

import numpy as np
import pandas as pd
import os

def generate_normal(n):
    """Generate normal industrial traffic patterns."""
    return pd.DataFrame({
        'packet_size': np.random.randint(64, 800, n),
        'duration': np.round(np.random.uniform(0.01, 3.0, n), 4),
        'protocol': np.random.choice([0, 1, 2, 3], n, p=[0.4, 0.3, 0.2, 0.1]),
        'src_port': np.random.randint(1024, 65535, n),
        'dst_port': np.random.choice([80, 443, 1883, 8080, 502], n),
        'failed_attempts': np.random.choice([0, 0, 0, 0, 1], n),
        'login_flag': np.random.choice([0, 0, 0, 0, 1], n),
        'request_rate': np.round(np.random.uniform(1, 100, n), 2),
        'entropy_score': np.round(np.random.uniform(0.0, 3.5, n), 4),
        'label': 0
    })

def generate_dos(n):
    """Generate DoS attack traffic — high request rate, large packets."""
    return pd.DataFrame({
        'packet_size': np.random.randint(800, 1500, n),
        'duration': np.round(np.random.uniform(0.001, 0.5, n), 4),
        'protocol': np.random.choice([0, 1], n, p=[0.6, 0.4]),
        'src_port': np.random.randint(1024, 65535, n),
        'dst_port': np.random.choice([80, 443, 8080], n),
        'failed_attempts': np.random.randint(0, 3, n),
        'login_flag': np.random.choice([0, 1], n, p=[0.8, 0.2]),
        'request_rate': np.round(np.random.uniform(500, 1000, n), 2),
        'entropy_score': np.round(np.random.uniform(1.0, 4.0, n), 4),
        'label': 1
    })

def generate_injection(n):
    """Generate injection attacks — high failed attempts, login flag set."""
    return pd.DataFrame({
        'packet_size': np.random.randint(200, 900, n),
        'duration': np.round(np.random.uniform(0.5, 5.0, n), 4),
        'protocol': np.random.choice([0, 2], n, p=[0.5, 0.5]),
        'src_port': np.random.randint(1024, 65535, n),
        'dst_port': np.random.choice([80, 443, 8080, 502], n),
        'failed_attempts': np.random.randint(5, 11, n),
        'login_flag': np.ones(n, dtype=int),
        'request_rate': np.round(np.random.uniform(10, 200, n), 2),
        'entropy_score': np.round(np.random.uniform(2.0, 5.0, n), 4),
        'label': 2
    })

def generate_malware(n):
    """Generate malware traffic — high entropy, unusual ports."""
    return pd.DataFrame({
        'packet_size': np.random.randint(100, 1200, n),
        'duration': np.round(np.random.uniform(1.0, 10.0, n), 4),
        'protocol': np.random.choice([0, 1, 3], n, p=[0.3, 0.3, 0.4]),
        'src_port': np.random.randint(1024, 65535, n),
        'dst_port': np.random.choice([502, 1883, 4840, 47808], n),
        'failed_attempts': np.random.randint(0, 4, n),
        'login_flag': np.random.choice([0, 1], n, p=[0.6, 0.4]),
        'request_rate': np.round(np.random.uniform(5, 150, n), 2),
        'entropy_score': np.round(np.random.uniform(6.0, 8.0, n), 4),
        'label': 3
    })

def generate_suspicious(n):
    """Generate suspicious traffic — moderate anomalies across features."""
    return pd.DataFrame({
        'packet_size': np.random.randint(500, 1300, n),
        'duration': np.round(np.random.uniform(0.1, 7.0, n), 4),
        'protocol': np.random.choice([0, 1, 2, 3], n),
        'src_port': np.random.randint(1024, 65535, n),
        'dst_port': np.random.choice([80, 443, 502, 1883, 8080], n),
        'failed_attempts': np.random.randint(2, 6, n),
        'login_flag': np.random.choice([0, 1], n, p=[0.4, 0.6]),
        'request_rate': np.round(np.random.uniform(100, 500, n), 2),
        'entropy_score': np.round(np.random.uniform(3.5, 6.0, n), 4),
        'label': 4
    })

def generate_dataset(total_samples=10000, output_dir=None):
    """Generate the complete synthetic IIoT dataset."""
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))

    # Distribution: Normal 70%, DoS 12%, Injection 8%, Malware 6%, Suspicious 4%
    n_normal = int(total_samples * 0.70)
    n_dos = int(total_samples * 0.12)
    n_injection = int(total_samples * 0.08)
    n_malware = int(total_samples * 0.06)
    n_suspicious = total_samples - n_normal - n_dos - n_injection - n_malware

    print(f"Generating {total_samples} synthetic IIoT traffic samples...")
    print(f"  Normal:     {n_normal}")
    print(f"  DoS:        {n_dos}")
    print(f"  Injection:  {n_injection}")
    print(f"  Malware:    {n_malware}")
    print(f"  Suspicious: {n_suspicious}")

    df = pd.concat([
        generate_normal(n_normal),
        generate_dos(n_dos),
        generate_injection(n_injection),
        generate_malware(n_malware),
        generate_suspicious(n_suspicious)
    ], ignore_index=True)

    # Shuffle the dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    output_path = os.path.join(output_dir, "iiot_dataset.csv")
    df.to_csv(output_path, index=False)
    print(f"\nDataset saved to: {output_path}")
    print(f"Shape: {df.shape}")
    print(f"\nLabel distribution:\n{df['label'].value_counts().sort_index()}")
    return df

if __name__ == "__main__":
    generate_dataset()
