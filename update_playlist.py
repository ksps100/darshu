import urllib.request

SOURCE_URL = "https://iptv-org.github.io/iptv/countries/in.m3u"
CHANNELS_FILE = "channels.txt"
OUTPUT_FILE = "diya.m3u8"


def load_entries(filename):
  name_filters = []
  custom_streams = []

  with open(filename, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line or line.startswith("#"):
        continue

      if "|" in line:
        name, url = [part.strip() for part in line.split("|", 1)]
        if name and url:
          custom_streams.append((name, url))
      else:
        name_filters.append(line.lower())

  return name_filters, custom_streams


def build_playlist():
  name_filters, custom_streams = load_entries(CHANNELS_FILE)

  req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as response:
    lines = response.read().decode("utf-8", errors="ignore").splitlines()

  output_lines = ["#EXTM3U"]
  matched_count = 0

  i = 0
  while i < len(lines):
    line = lines[i].strip()
    if line.startswith("#EXTINF:"):
      next_line = lines[i + 1].strip() if (i + 1) < len(lines) else ""
      if next_line and not next_line.startswith("#"):
        if any(ch in line.lower() for ch in name_filters):
          output_lines.append(line)
          output_lines.append(next_line)
          matched_count += 1
        i += 2
        continue
    i += 1

  for name, url in custom_streams:
    output_lines.append(f"#EXTINF:-1,{name}")
    output_lines.append(url)
    matched_count += 1

  with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write("\n".join(output_lines) + "\n")

  print(f"Updated {OUTPUT_FILE} with {matched_count} channels.")


if __name__ == "__main__":
  build_playlist()
