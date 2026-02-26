import schedule
import time
import logging
from extract_data import run_extraction

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("Scheduler")

def job():
    logger.info("Running scheduled extraction job...")
    try:
        run_extraction()
    except Exception as e:
        logger.error(f"Error running extraction job: {e}")

# Schedule the job every day at a specific time, e.g., 00:00
# schedule.every().day.at("00:00").do(job)

# For testing, run every minute
schedule.every(1).minutes.do(job)

def run_scheduler():
    logger.info("Scheduler started. Running initial job immediately...")
    job()
    logger.info("Scheduler waiting for future jobs...")
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    run_scheduler()
