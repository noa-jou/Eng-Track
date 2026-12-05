from datetime import datetime

from setting.settings import LIMIT, SETTINGS_FILE, read_setting, save_setting


USED_PREFIX = "ENG_TRACK_MONTHLY_API_USED_WORD_"


def current_usage(path=SETTINGS_FILE):
    key = USED_PREFIX + datetime.now().strftime("%Y%m")
    used = read_setting(key, path)

    if used is None:
        # The first visit in a new month replaces the previous month's counter.
        for line in path.read_text(encoding="utf-8").splitlines():
            old_key = line.partition("=")[0].strip()
            suffix = old_key.removeprefix(USED_PREFIX)
            if old_key.startswith(USED_PREFIX) and len(suffix) == 6 and suffix.isdigit():
                save_setting(old_key, None, path)
        save_setting(key, "0", path)
        return key, 0

    return key, int(used)


def remaining_words(path=SETTINGS_FILE):
    _, used = current_usage(path)
    limit = int(read_setting(LIMIT, path))
    return max(0, limit - used)


def count_success(path=SETTINGS_FILE):
    key, used = current_usage(path)
    save_setting(key, str(used + 1), path)
