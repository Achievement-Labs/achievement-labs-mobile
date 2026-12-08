"""CI only: download the published signed mobile catalog index and a few reference titles.

python3 mobile/tools/fetch_catalog_sample.py OUTPUT_DIR

Writes OUTPUT_DIR/index.json, index.json.sig and titles/<file> for the reference titles the unit
tests check (LABS_CATALOG_V2). The apps verify the signature themselves; this script only copies
bytes. When the feed is not published yet it prints a warning and exits 0 without writing, so the
published-catalog tests skip instead of failing; the synthetic signed-catalog tests always run.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = 'https://achievement-labs.github.io/achievement-labs-catalog/mobile/v2/'
REFERENCE = ('1766089184', '515050978', '2154930', '345903534')


def get(path, limit):
    with urllib.request.urlopen(BASE + path, timeout=60) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f'{path} exceeds {limit} bytes')
    return data


def main(out):
    try:
        index = get('index.json', 8 * 1024 * 1024)
        signature = get('index.json.sig', 1024)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            print('::warning::The signed mobile/v2 catalog is not published yet; published-catalog tests will skip.')
            return 0
        raise
    titles = json.loads(index)['titles']
    (out / 'titles').mkdir(parents=True, exist_ok=True)
    for tid in REFERENCE:
        path = titles[tid].get('path')
        if path:  # a title with a reason (for example a blocked edition) has no file
            (out / path).write_bytes(get(path, 4 * 1024 * 1024))
    (out / 'index.json.sig').write_bytes(signature)
    (out / 'index.json').write_bytes(index)
    env = os.environ.get('GITHUB_ENV')
    if env:
        with open(env, 'a', encoding='utf-8') as handle:
            handle.write(f'LABS_CATALOG_V2={out.resolve()}\n')
    print(f'catalog revision {json.loads(index)["revision"]}: {len(titles)} titles indexed, {len(REFERENCE)} reference titles downloaded')
    return 0


if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1])))
