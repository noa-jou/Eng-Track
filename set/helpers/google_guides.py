from .google_urls import URLS


def show_api_guide(messages):
    """Display the Google Cloud Translation setup guide."""

    print("\n---")
    print(messages["settings_api_guide_option"])
    print()

    print(
        "\n".join(
            messages["settings_api_guide_lines"]
        ).format(**URLS)
    )

    print()


def show_limit_notice(notice):
    """Display a translation allowance notice and related URLs."""

    print(notice)
    print()
    print(URLS["quotas_url"])
    print(URLS["price_url"])
    print(URLS["billing_url"])
