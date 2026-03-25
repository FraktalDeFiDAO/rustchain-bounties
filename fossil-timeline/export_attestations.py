#!/usr/bin/env python3
"""
export_attestations.py — RustChain Attestation Data Export for Fossil Record Timeline

Exports full attestation history from RustChain SQLite database to JSON format
for visualization in the fossil timeline viewer.

Usage:
    python3 export_attestations.py [db_path]
    
    db_path: Path to rustchain.db (default: rustchain.db in current dir or ../rustchain.db)

Output:
    attestations.json — JSON array of attestation records

Author: frontend-dev
Bounty: #2311 - The Fossil Record
"""

import sqlite3
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def find_database():
    """Search for rustchain.db in common locations."""
    candidates = [
        "rustchain.db",
        "./rustchain.db",
        "../rustchain.db",
        "../../rustchain.db",
        os.environ.get("RUSTCHAIN_DB_PATH", ""),
        Path.home() / ".rustchain" / "rustchain.db",
        "/var/lib/rustchain/rustchain.db",
    ]
    
    for path in candidates:
        if path and os.path.exists(path):
            return path
    
    return None


def export_attestations(db_path=None):
    """
    Export all attestations from the database.
    
    Expected schema (based on bounty requirements):
    - epoch: integer, the epoch number
    - miner_id: text, wallet ID of the miner
    - architecture: text, CPU architecture family
    - device_name: text, device identifier
    - hardware_fingerprint: text, unique hardware hash
    - rtc_earned: real, RTC tokens earned
    - fingerprint_quality: real, quality score 0-1
    - timestamp: integer, Unix timestamp
    
    Returns:
        list: Array of attestation dictionaries
    """
    # Find database
    if db_path is None:
        db_path = find_database()
    
    if db_path is None or not os.path.exists(db_path):
        print(f"⚠️  Database not found at: {db_path}")
        print("\nSearching for rustchain.db...")
        
        # Try to find any .db file
        for root, dirs, files in os.walk(".."):
            for f in files:
                if f.endswith('.db') and 'rustchain' in f.lower():
                    db_path = os.path.join(root, f)
                    print(f"  Found: {db_path}")
                    break
            if db_path:
                break
    
    if db_path is None or not os.path.exists(db_path):
        print("\n❌ Could not find RustChain database.")
        print("\nGenerating sample data for development...")
        return generate_sample_data()
    
    print(f"📊 Connecting to database: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Try the expected attestation table schema
        query = """
        SELECT 
            epoch,
            miner_id,
            architecture,
            device_name,
            hardware_fingerprint,
            rtc_earned,
            fingerprint_quality,
            timestamp
        FROM attestations
        ORDER BY epoch ASC
        """
        
        try:
            cursor.execute(query)
        except sqlite3.OperationalError as e:
            print(f"⚠️  Standard query failed: {e}")
            print("Attempting alternative schema...")
            
            # Try alternative column names
            alt_queries = [
                """
                SELECT 
                    epoch,
                    miner_id,
                    cpu_architecture as architecture,
                    device_name,
                    fingerprint as hardware_fingerprint,
                    rtc_earned,
                    quality as fingerprint_quality,
                    timestamp
                FROM attestations
                ORDER BY epoch ASC
                """,
                """
                SELECT 
                    epoch,
                    miner_id,
                    'Modern x86' as architecture,
                    device_name,
                    hardware_fingerprint,
                    rtc_earned,
                    1.0 as fingerprint_quality,
                    timestamp
                FROM attestations
                ORDER BY epoch ASC
                """,
            ]
            
            for alt_query in alt_queries:
                try:
                    cursor.execute(alt_query)
                    print("✓ Alternative schema worked")
                    break
                except sqlite3.OperationalError:
                    continue
            else:
                raise Exception("Could not find compatible schema")
        
        rows = cursor.fetchall()
        
        attestations = []
        for row in rows:
            row_dict = dict(row)
            
            # Ensure architecture has a valid value
            arch = row_dict.get('architecture') or 'Modern x86'
            
            # Map common architecture names to our standard names
            arch_mapping = {
                'x86_64': 'Modern x86',
                'amd64': 'Modern x86',
                'arm64': 'Apple Silicon',
                'aarch64': 'Apple Silicon',
                'sparc': 'SPARC',
                'sparc64': 'SPARC',
                'mips': 'MIPS',
                'mips64': 'MIPS',
                'ppc64': 'POWER8',
                'ppc64le': 'POWER8',
                'power8': 'POWER8',
                '68k': '68K',
                'm68k': '68K',
                'g3': 'G3/G4',
                'g4': 'G3/G4',
                'ppc': 'G3/G4',
                'powerpc': 'G3/G4',
                'g5': 'G5',
            }
            
            row_dict['architecture'] = arch_mapping.get(arch.lower(), arch)
            
            attestations.append(row_dict)
        
        conn.close()
        
        print(f"✅ Exported {len(attestations)} attestations")
        return attestations
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        print("\nGenerating sample data for development...")
        return generate_sample_data()


def generate_sample_data():
    """
    Generate realistic sample attestation data for development/testing.
    Simulates mining history across multiple architecture families.
    """
    import random
    import hashlib
    
    print("🔨 Generating sample attestation data...")
    
    # Architecture families with their first appearance epochs
    architectures = [
        ('68K', 1),              # Genesis - deepest fossil
        ('G3/G4', 5),            # Early adopters
        ('G5', 10),              # PowerMac era
        ('SPARC', 15),           # Enterprise servers
        ('MIPS', 20),            # Embedded systems
        ('POWER8', 25),          # Modern enterprise
        ('Apple Silicon', 30),   # M1/M2 era
        ('Modern x86', 1),       # Always present
    ]
    
    # Device name templates per architecture
    device_templates = {
        '68K': ['Macintosh SE/30', 'Macintosh IIci', 'Quadra 700'],
        'G3/G4': ['PowerBook G3', 'PowerMac G4', 'iBook G4', 'PowerMac G4 Cube'],
        'G5': ['PowerMac G5', 'Xserve G5', 'iMac G5'],
        'SPARC': ['SPARCstation 10', 'UltraSPARC T2', 'SPARC T4'],
        'MIPS': ['SGI Indy', 'Cisco Router 7200', 'PlayStation 2'],
        'POWER8': ['Power Systems S822', 'Power Systems E870'],
        'Apple Silicon': ['MacBook Air M1', 'MacBook Pro M2', 'Mac mini M1', 'iMac M3'],
        'Modern x86': ['Intel Core i7', 'AMD Ryzen 9', 'Intel Xeon E5', 'AMD EPYC'],
    }
    
    # Miner ID prefixes
    miner_prefixes = ['RTCbc', 'RTC', 'miner_']
    
    attestations = []
    current_epoch = 1
    max_epochs = 50
    
    # Track miners per architecture
    active_miners = {arch: [] for arch, _ in architectures}
    
    for epoch in range(1, max_epochs + 1):
        # New miners may join each epoch
        for arch, first_epoch in architectures:
            if epoch >= first_epoch:
                # 10% chance of new miner joining per epoch
                if random.random() < 0.3:
                    miner_id = f"{random.choice(miner_prefixes)}{hashlib.md5(f'{arch}{epoch}{random.random()}'.encode()).hexdigest()[:32]}"
                    device = random.choice(device_templates[arch])
                    active_miners[arch].append({
                        'miner_id': miner_id,
                        'device': device,
                        'joined_epoch': epoch
                    })
        
        # Each active miner has 50% chance of attesting this epoch
        for arch, _ in architectures:
            for miner in active_miners[arch]:
                if random.random() < 0.5:
                    # Calculate RTC earned (older archs earn more due to antiquity multiplier)
                    arch_multiplier = {
                        '68K': 3.0,
                        'G3/G4': 2.5,
                        'G5': 2.0,
                        'SPARC': 1.8,
                        'MIPS': 1.6,
                        'POWER8': 1.4,
                        'Apple Silicon': 1.0,
                        'Modern x86': 1.0,
                    }.get(arch, 1.0)
                    
                    base_rtc = random.uniform(1.0, 5.0)
                    rtc_earned = round(base_rtc * arch_multiplier, 4)
                    
                    # Fingerprint quality (0.7 - 1.0)
                    fingerprint_quality = round(random.uniform(0.7, 1.0), 4)
                    
                    # Generate hardware fingerprint
                    fingerprint = hashlib.sha256(
                        f"{miner['miner_id']}{miner['device']}{epoch}".encode()
                    ).hexdigest()[:16]
                    
                    attestations.append({
                        'epoch': epoch,
                        'miner_id': miner['miner_id'],
                        'architecture': arch,
                        'device_name': miner['device'],
                        'hardware_fingerprint': fingerprint,
                        'rtc_earned': rtc_earned,
                        'fingerprint_quality': fingerprint_quality,
                        'timestamp': int(datetime(2024, 1, 1).timestamp()) + (epoch * 3600)  # 1 hour per epoch
                    })
    
    print(f"✅ Generated {len(attestations)} sample attestations across {max_epochs} epochs")
    return attestations


def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    attestations = export_attestations(db_path)
    
    # Write to JSON file
    output_file = 'attestations.json'
    with open(output_file, 'w') as f:
        json.dump(attestations, f, indent=2)
    
    print(f"\n📁 Data written to: {os.path.abspath(output_file)}")
    
    # Print summary statistics
    if attestations:
        epochs = set(a['epoch'] for a in attestations)
        archs = set(a['architecture'] for a in attestations)
        miners = set(a['miner_id'] for a in attestations)
        total_rtc = sum(a['rtc_earned'] for a in attestations)
        
        print(f"\n📊 Summary:")
        print(f"   Epochs: {min(epochs)} - {max(epochs)} ({len(epochs)} total)")
        print(f"   Architectures: {len(archs)}")
        print(f"   Unique miners: {len(miners)}")
        print(f"   Total RTC earned: {total_rtc:.2f}")
        
        print(f"\n   By architecture:")
        for arch in sorted(archs):
            count = sum(1 for a in attestations if a['architecture'] == arch)
            rtc = sum(a['rtc_earned'] for a in attestations if a['architecture'] == arch)
            print(f"   - {arch}: {count} attestations, {rtc:.2f} RTC")


if __name__ == "__main__":
    main()
