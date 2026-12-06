from getpass import getpass
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


SETTINGS_FILE = Path(__file__).resolve().parent.parent / ".env"
DEFAULT_LANGUAGE = "en"
LANG_DIR = Path(__file__).with_name("lang")

API_KEY_SETTING = "GOOGLE_CLOUD_TRANSLATION_API_KEY"
SOURCE = "ENG_TRACK_TRANSLATION_SOURCE"
TARGET = "ENG_TRACK_TRANSLATION_TARGET"
LIMIT = "ENG_TRACK_MONTHLY_API_TRANS_WORD_LIMIT"
DEFAULT_MONTHLY_WORD_LIMIT = 2000


def load_messages(language):
    folders = {"en": "en", "zh-TW": "zh"}
    folder = LANG_DIR / folders[language]
    messages = {}

    for name in ("menus", "settings", "manual", "single", "batch", "edit", "quiz", "retry", "statistics"):
        path = folder / f"{name}.json"
        section = json.loads(path.read_text(encoding="utf-8"))

        duplicates = messages.keys() & section.keys()
        if duplicates:
            keys = ", ".join(sorted(duplicates))
            raise ValueError(f"Duplicate message keys in {path}: {keys}")

        messages.update(section)

    return messages


def read_setting(name, path):
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, separator, value = line.partition("=")
            if separator and key.strip() == name:
                return value.strip()
    return None


def ensure_settings_file(path=SETTINGS_FILE):
    defaults = {
        "ENG_TRACK_LANGUAGE": DEFAULT_LANGUAGE,
        SOURCE: "en",
        TARGET: "zh-TW",
        LIMIT: str(DEFAULT_MONTHLY_WORD_LIMIT),
    }

    try:
        with path.open("x", encoding="utf-8") as file:
            for name, value in defaults.items():
                file.write(f"{name}={value}\n")
    except FileExistsError:
        for name, value in defaults.items():
            if read_setting(name, path) in (None, ""):
                save_setting(name, value, path)


def load_language(path=SETTINGS_FILE):
    ensure_settings_file(path)
    language = read_setting("ENG_TRACK_LANGUAGE", path)
    return language if language in ("en", "zh-TW") else DEFAULT_LANGUAGE


def save_setting(name, value, path):
    """Update one setting, or remove it if value is None."""
    if value is not None and ("\n" in value or "\r" in value):
        raise ValueError("A setting must fit on one line.")

    lines = path.read_text(encoding="utf-8").splitlines()
    updated = []

    for line in lines:
        key, separator, _ = line.partition("=")
        if separator and key.strip() == name:
            continue
        updated.append(line)

    if value is not None:
        updated.append(f"{name}={value}")

    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as temp:
            temp_path = Path(temp.name)
            for line in updated:
                temp.write(line + "\n")
        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def save_language(language, path=SETTINGS_FILE):
    if language not in ("en", "zh-TW"):
        raise ValueError(f"Unsupported language: {language}")
    save_setting("ENG_TRACK_LANGUAGE", language, path)


def load_api_key(path=SETTINGS_FILE):
    return read_setting(API_KEY_SETTING, path) or None


def parse_word_limit(value):
    if value and re.fullmatch(r"[0-9]{1,18}", value) and int(value) > 0:
        return int(value)
    return None


def load_translation_settings(path=SETTINGS_FILE):
    ensure_settings_file(path)
    return (
        read_setting(SOURCE, path),
        read_setting(TARGET, path),
        parse_word_limit(read_setting(LIMIT, path)),
    )


def configure_translation(messages, path=SETTINGS_FILE):
    while True:
        source, target, limit = load_translation_settings(path)

        print("\n---")
        print(f"{messages['translation_option']}")
        print()
        print(f"1. {messages['source']} ({source})")
        print(f"2. {messages['target']} ({target})")
        print(f"3. {messages['limit']} ({limit or messages['unset']})")
        print(f"0. {messages['back']}")

        print()
        choice = input(messages["choose_option"]).strip()
        if choice in ("", "0"):
            return
        if choice not in ("1", "2", "3"):
            continue

        print("\n----")
        is_limit = choice == "3"
        if is_limit:
            print(messages["billing_note"])
            print("https://console.cloud.google.com/billing/reports")
            print("https://cloud.google.com/translate/pricing")
            print()
        else:
            print("https://cloud.google.com/translate/docs/languages")

        prompt = messages["limit_prompt" if is_limit else "code_prompt"]
        while True:
            value = input(prompt).strip()
            if not value:
                break

            if is_limit:
                limit = parse_word_limit(value)
                if limit is None:
                    print(messages["invalid_limit"])
                    continue
                save_setting(LIMIT, str(limit), path)
            else:
                if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*", value):
                    print(messages["invalid_code"])
                    continue
                save_setting(SOURCE if choice == "1" else TARGET, value, path)
            break

        
def show_api_guide(messages):
    print("\n---")
    print(messages["api_guide_option"])
    print()
    print("\n".join(messages["api_guide_lines"]))
    print()


def configure_api_key(messages, path=SETTINGS_FILE):
    has_key = bool(load_api_key(path))

    print(f"\n---\n{messages['api_key_option']}\n")
    print(messages["api_key_explanation"])
    status = "api_key_saved_status" if has_key else "api_key_missing_status"
    print()
    print(messages[status])
    print()

    if not has_key:
        print("----")
        print(messages["key_guide"])
        print("----\n")

    action = messages["replace_key"] if has_key else messages["add_key"]
    print(f"1. {action}")
    
    if has_key:
        print(f"2. {messages['remove_key']}")
    print(f"0. {messages['back']}")
    
    while True:
        allowed = ("1", "2") if has_key else ("1")
        print()
        choice = input(messages["choose_option"]).strip()
        if choice in allowed:
            break
        else: 
            return
        
    if choice == "1":
        print()
        key = getpass(messages["enter_key"]).strip()
        if key:
            save_setting(API_KEY_SETTING, key, path)
            print()
            print(messages["key_saved"])
        else:
            return
        
    elif choice == "2":
        save_setting(API_KEY_SETTING, None, path)
        print()
        print(messages["key_removed"])


def open_settings(path=SETTINGS_FILE):
    language = load_language(path)
    messages = load_messages(language)

    while True:
        print(f"\n--\n{messages['settings_title']}")
        print()
        print(f"1. {messages['language_option']}")
        print(f"2. {messages['api_key_option']}")
        print(f"3. {messages['translation_option']}")
        print(f"4. {messages['api_guide_option']}")
        print(f"0. {messages['back']}")

        print()
        choice = input(messages["settings_prompt"]).strip()
            
        if choice in ("", "0"):
            return
        if choice == "4":
            show_api_guide(messages)
            input(messages["press_enter_to_return"])
            continue
        if choice == "3":
            configure_translation(messages, path)
            continue
        if choice == "2":
            configure_api_key(messages, path)
            continue
        if choice != "1":
            continue

        print()
        print("1. English")
        print("2. 繁體中文")
        while True:
            choice = input("Choose / 請選擇 (1/2): ").strip()
            if choice in ("1", "2"):
                break

        selected = "en" if choice == "1" else "zh-TW"
        if selected != language:
            save_language(selected, path)
            language = selected
            messages = load_messages(language)


if __name__ == "__main__":
    open_settings()