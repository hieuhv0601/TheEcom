# app/log_cleaner.py

import os
import time

def clean_old_logs(log_dir="logs", days_to_keep=30):
    """Xóa các file log cũ hơn days_to_keep ngày trong log_dir."""

    now = time.time()
    cutoff = now - (days_to_keep * 86400)  # 86400 giây = 1 ngày

    deleted_files = 0

    for filename in os.listdir(log_dir):
        file_path = os.path.join(log_dir, filename)

        if os.path.isfile(file_path):
            # Chỉ xử lý file backup: server.log.x (không xóa server.log hiện tại)
            if filename.startswith("server.log.") and filename[len("server.log."):].isdigit():
                file_mtime = os.path.getmtime(file_path)
                if file_mtime < cutoff:
                    os.remove(file_path)
                    deleted_files += 1
                    print(f"[LogCleaner] Deleted old log file: {filename}")

    if deleted_files == 0:
        print("[LogCleaner] No old log files to clean.")

if __name__ == "__main__":
    clean_old_logs()
