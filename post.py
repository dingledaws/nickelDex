import os
import json
import requests
from datetime import datetime, timezone

# --- Config ---
METALS_API_KEY = os.environ["METALS_API_KEY"]
TWITTER_API_KEY = os.environ["TWITTER_API_KEY"]
TWITTER_API_SECRET = os.environ["TWITTER_API_SECRET"]
TWITTER_ACCESS_TOKEN = os.environ["TWITTER_ACCESS_TOKEN"]
TWITTER_ACCESS_SECRET = os.environ["TWITTER_ACCESS_SECRET"]

# US Nickel: 5 grams total, 75% copper (3.75g), 25% nickel (1.25g)
NICKEL_WEIGHT_G = 5.0
COPPER_FRACTION = 0.75
NICKEL_FRACTION = 0.25

# 1 troy ounce = 31.1035 grams
TROY_OZ_TO_GRAMS = 31.1035


def get_metal_prices():
    """Fetch copper and nickel spot prices from metals.dev (USD per troy ounce)."""
    url = "https://api.metals.dev/v1/latest"
    params = {
        "api_key": METALS_API_KEY,
        "currency": "USD",
        "unit": "toz",
    }
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "success":
        raise Exception(f"Metals API error: {data}")

    metals = data["metals"]
    copper_per_toz = metals["copper"]
    nickel_per_toz = metals["nickel"]

    return copper_per_toz, nickel_per_toz


def calculate_nickel_melt_value(copper_per_toz, nickel_per_toz):
    """Calculate the melt value of a US nickel (5g coin, 75% Cu / 25% Ni)."""
    copper_per_gram = copper_per_toz / TROY_OZ_TO_GRAMS
    nickel_per_gram = nickel_per_toz / TROY_OZ_TO_GRAMS

    copper_value = (NICKEL_WEIGHT_G * COPPER_FRACTION) * copper_per_gram
    nickel_value = (NICKEL_WEIGHT_G * NICKEL_FRACTION) * nickel_per_gram

    total_value = copper_value + nickel_value
    return total_value, copper_value, nickel_value, copper_per_gram, nickel_per_gram


def build_tweet(copper_per_toz, nickel_per_toz):
    """Build the tweet text."""
    total, cu_val, ni_val, cu_g, ni_g = calculate_nickel_melt_value(
        copper_per_toz, nickel_per_toz
    )

    now = datetime.now(timezone.utc)
    time_label = "AM" if now.hour < 12 else "PM"
    date_str = now.strftime("%b %d, %Y")

    # Determine if the nickel is worth more or less than face value
    face_value = 0.05
    diff = total - face_value
    diff_pct = (diff / face_value) * 100

    if total > face_value:
        verdict = f"📈 {diff_pct:+.1f}% above face value"
    else:
        verdict = f"📉 {diff_pct:+.1f}% below face value"

    tweet = (
        f"🪙 Nickel Melt Value — {time_label} Update ({date_str})\n"
        f"\n"
        f"A US nickel is worth ${total:.4f} in metal\n"
        f"\n"
        f"Cu (75%): ${cu_val:.4f} — ${copper_per_toz:.2f}/oz\n"
        f"Ni (25%): ${ni_val:.4f} — ${nickel_per_toz:.2f}/oz\n"
        f"\n"
        f"{verdict}\n"
        f"Face value: $0.05"
    )

    return tweet


def post_tweet(text):
    """Post a tweet using Twitter API v2 with OAuth 1.0a."""
    from requests_oauthlib import OAuth1

    auth = OAuth1(
        TWITTER_API_KEY,
        TWITTER_API_SECRET,
        TWITTER_ACCESS_TOKEN,
        TWITTER_ACCESS_SECRET,
    )

    url = "https://api.x.com/2/tweets"
    payload = {"text": text}

    resp = requests.post(url, json=payload, auth=auth, timeout=30)
    resp.raise_for_status()
    return resp.json()


def main():
    print("Fetching metal prices...")
    copper_price, nickel_price = get_metal_prices()
    print(f"  Copper: ${copper_price:.4f}/toz")
    print(f"  Nickel: ${nickel_price:.4f}/toz")

    tweet = build_tweet(copper_price, nickel_price)
    print(f"\nTweet ({len(tweet)} chars):\n{tweet}\n")

    if os.environ.get("DRY_RUN", "false").lower() == "true":
        print("DRY RUN — skipping post.")
        return

    result = post_tweet(tweet)
    print(f"Posted! Tweet ID: {result['data']['id']}")


if __name__ == "__main__":
    main()
