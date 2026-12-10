import re
import urllib.request

SOURCE_URLS = [
    "https://iptv-org.github.io/iptv/languages/kan.m3u",
    "https://iptv-org.github.io/iptv/languages/hin.m3u",
]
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
  if "," in extinf_line:
    raw_name = extinf_line.split(",", 1)[1].strip().lower()
    clean_name = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", raw_name).strip()
    return clean_name, raw_name
  return "", ""


def has_hd_quality(extinf_line):
  text = extinf_line.lower()
  return "1080" in text or "720" in text


def parse_source_m3u(url):
  req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as response:
    lines = response.read().decode("utf-8", errors="ignore").splitlines()

  items = []
  i = 0
  while i < len(lines):
    line = lines[i].strip()
    if line.startswith("#EXTINF:"):
      block = [line]
      j = i + 1
      stream_url = ""
      while j < len(lines):
        nxt = lines[j].strip()
        if not nxt:
          j += 1
          continue
        if nxt.startswith("#EXTINF:"):
          break
        block.append(nxt)
        if not nxt.startswith("#"):
          stream_url = nxt
          j += 1
          break
        j += 1

      if stream_url:
        clean_name, raw_name = get_display_name(line)
        items.append((block, stream_url, clean_name, raw_name, has_hd_quality(line)))
      i = j
      continue
    i += 1
  return items


def build_playlist():
  entries = load_entries(CHANNELS_FILE)

  source_items = []
  for url in SOURCE_URLS:
    try:
      source_items.extend(parse_source_m3u(url))
    except Exception as e:
      print(f"Error fetching {url}: {e}")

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
      # ಮೊದಲು 1080 / 720 ಇರುವ ಮ್ಯಾಚ್ ಹುಡುಕುವುದು, ನಂತರ ಉಳಿದ ಮ್ಯಾಚ್ ನೋಡುವುದು
      candidates = []
      for block, stream_url, clean_name, raw_name, is_hd in source_items:
        if stream_url in used_urls:
          continue
        if val1 == clean_name or val1 in clean_name or val1 in raw_name:
          candidates.append((is_hd, block, stream_url))

      if not candidates:
        print(f"Not matched: {val1}")
        continue

      # 1080/720 (is_hd=True) ಇರುವುದನ್ನು ಮೊದಲು ಸೇರಿಸುವುದು
      candidates.sort(key=lambda item: 0 if item[0] else 1)
      _, chosen_block, chosen_url = candidates[0]
      output_lines.extend(chosen_block)
      used_urls.add(chosen_url)
      added_count += 1

  with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write("\n".join(output_lines) + "\n")

  print(f"Updated {OUTPUT_FILE} with {added_count} channels.")


if __name__ == "__main__":
  build_playlist()
