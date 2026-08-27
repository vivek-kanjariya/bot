# -*- coding: utf-8 -*-
import requests
import random
import time
import urllib3
import threading
import logging
import os

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("Engine")

def load_dataset(filepath: str = "optimized_targets.csv"):
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        targets = [line.strip() for line in f if line.strip()]
    return targets

def check_username_worker(username, index):
    time.sleep(random.uniform(0.1, 0.5))
    url = f"https://instagram.com{username}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        # NO PROXIES: High speed cloud network routing direct to Instagram targets
        x = requests.get(url, headers=headers, verify=False, timeout=5)
        if x.status_code == 200:
            logger.info(f"SKIP -> Taken: {username} | Line: {index}")
        elif x.status_code == 404:
            logger.critical(f"🎯 MATCH FOUND AVAILABLE: {username}")
            with open("available.txt", "a", encoding="utf-8") as f2:
                f2.write(f"{username}\n")
        elif x.status_code == 429:
            logger.warning(f"⚠️ INSTAGRAM BLOCKED GITHUB IP (429) -> Cooling down worker node...")
            time.sleep(10)
    except Exception as e:
        pass

def main():
    targets = load_dataset("optimized_targets.csv")
    if not targets: 
        logger.warning("Target queue empty! Ensure ML.py ran correctly.")
        return

    # Keep thread count balanced to maximize length of run before a 429 block hits
    MAX_THREADS = 3
    active_threads = []
    logger.info(f"Starting Direct No-Proxy scanning pool (Workers: {MAX_THREADS})...")
    
    # Check the first 2,000 targets in this scheduled window block
    for current_index, username in enumerate(targets[:2000]):
        while threading.active_count() > MAX_THREADS:
            time.sleep(0.05)
        t = threading.Thread(target=check_username_worker, args=(username, current_index), daemon=True)
        t.start()
        active_threads.append(t)
        time.sleep(0.2)

    for t in active_threads:
        t.join()

if __name__ == "__main__":
    main()
