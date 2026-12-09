import urllib.request

SOURCE_URL = "https://iptv-org.github.io/iptv/countries/in.m3u"
CHANNELS_FILE = "channels.txt"
OUTPUT_FILE = "playlist.m3u8"


def load_channels(filename):
  with open(filename, "r", encoding="utf-8") as f:
    return [line.strip().lower() for line in f if line.strip()]


def build_playlist():
  wanted_channels = load_channels(CHANNELS_FILE)

  req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as response:
    lines = response.read().decode("utf-8", errors="ignore").splitlines()

  output_lines = ["#EXTM3U"]
  matched_count = 0

  i = 0
  while i < len(lines):
    line = lines[i].strip()
    if line.startswith("#EXTINF:"):
      channel_info = line.lower()
      # ಮುಂದಿನ ಸಾಲಿನಲ್ಲಿ stream URL ಇದೆಯೇ ಎಂದು ನೋಡುವುದು
      next_line = lines[i + 1].strip() if (i + 1) < len(lines) else ""

      if next_line and not next_line.startswith("#"):
        if any(ch in channel_info for ch in wanted_channels):
          output_lines.append(line)
          output_lines.append(next_line)
          matched_count += 1
        i += 2
        continue
    i += 1

  with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write("\n".join(output_lines) + "\n")

  print(f"Updated {OUTPUT_FILE} with {matched_count} matched entries.")


if __name__ == "__main__":
  build_playlist()
