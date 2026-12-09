import re
import urllib.request

SOURCE_URL = "https://iptv-org.github.io/iptv/countries/in.m3u"
CHANNELS_FILE = "channels.txt"
OUTPUT_FILE = "diya.m3u8"


def load_entries(filename):
  entries = []
  with open(filename, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line or line.startswith("#"):
        continue

      if "|" in line:
        name, url = [part.strip() for part in line.split("|", 1)]
        if name and url:
          entries.append(("custom", name, url))
      else:
        entries.append(("filter", line.lower(), None))
  return entries


def get_display_name(extinf_line):
  # ಕೊನೆಯ comma ನಂತರ ಇರುವ ಚಾನೆಲ್ ಹೆಸರು (ಉದಾ: "Colors Kannada HD (1080i)")
  if "," in extinf_line:
    raw_name = extinf_line.split(",", 1)[1].strip().lower()
    # (1080p), [Not 24/7] ಮುಂತಾದವುಗಳನ್ನು ತೆಗೆದು ಶುದ್ಧ ಹೆಸರು ಪಡೆಯುವುದು
    clean_name = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", raw_name).strip()
    return clean_name, raw_name
  return "", ""


def parse_source_m3u(url):
  req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as response:
    lines = response.read().decode("utf-8", errors="ignore").splitlines()

  items = []
  i = 0
  while i < len(lines):
    line = lines[i].strip()
    if line.startswith("#EXTINF:"):
      next_line = lines[i + 1].strip() if (i + 1) < len(lines) else ""
      if next_line and not next_line.startswith("#"):
        clean_name, raw_name = get_display_name(line)
        items.append((line, next_line, clean_name, raw_name))
        i += 2
        continue
    i += 1
  return items


def build_playlist():
  entries = load_entries(CHANNELS_FILE)
  source_items = parse_source_m3u(SOURCE_URL)

  output_lines = ["#EXTM3U"]
  used_urls = set()
  added_count = 0

  for kind, val1, val2 in entries:
    if kind == "custom":
      if val2 not in used_urls:
        output_lines.append(f"#EXTINF:-1,{val1}")
        output_lines.append(val2)
        used_urls.add(val2)
        added_count += 1
    else:
      matched = False
      # ಮೊದಲು ನಿಖರ ಹೆಸರಿಗೆ (exact clean_name) ಹೊಂದಿಕೆಯಾಗುತ್ತದೆಯೇ ಎಂದು ನೋಡುವುದು
      for extinf, stream_url, clean_name, _ in source_items:
        if stream_url in used_urls:
          continue
        if val1 == clean_name:
          output_lines.append(extinf)
          output_lines.append(stream_url)
          used_urls.add(stream_url)
          added_count += 1
          matched = True
          break

      # ನಿಖರ ಹೆಸರು ಸಿಗದಿದ್ದರೆ ಭಾಗಶಃ ಹೊಂದಿಕೆಯನ್ನು (partial match) ಪರಿಶೀಲಿಸುವುದು
      if not matched:
        for extinf, stream_url, _, raw_name in source_items:
          if stream_url in used_urls:
            continue
          if val1 in raw_name:
            output_lines.append(extinf)
            output_lines.append(stream_url)
            used_urls.add(stream_url)
            added_count += 1
            matched = True
            break

      if not matched:
        print(f"Not matched: {val1}")

  with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write("\n".join(output_lines) + "\n")

  print(f"Updated {OUTPUT_FILE} with {added_count} channels.")


if __name__ == "__main__":
  build_playlist()
