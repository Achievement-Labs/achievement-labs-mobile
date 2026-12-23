#!/usr/bin/env python3
"""Build the AltStore/SideStore source for the iOS app from this repository's GitHub releases.

Usage:
  altstore_source.py <releases.json> <output dir>   write <output dir>/altstore.json and the app icon
  altstore_source.py --self-test                     check the builder against a synthetic release list

releases.json is the GitHub "list releases" response. Every published (non-draft) release with an
AchievementLabs-iOS-<version>-UNSIGNED.ipa asset becomes one version, newest first. Only assets hosted on
github.com under Achievement-Labs/achievement-labs-mobile are listed, so a fork's releases are never offered.
The build number comes from the "(N)" on the release notes' first line, the same format the release
notes already use ("Achievement Labs iOS 0.14.1 (36)").
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = 'Achievement-Labs/achievement-labs-mobile'
PAGES = 'https://achievement-labs.github.io/achievement-labs-mobile'
ASSET = re.compile(r'^AchievementLabs-iOS-(\d+\.\d+\.\d+)-UNSIGNED\.ipa$')
DOWNLOAD = re.compile(r'^https://github\.com/' + re.escape(REPO) + r'/releases/download/[^/\s]+/[^/\s]+$')
BUILD = re.compile(r'\((\d+)\)')

DESCRIPTION = (
    'Achievement Labs for iPhone and iPad: browse your Xbox library and achievements, run game sessions '
    'with title spoofing and auto unlock, and import Xbox 360 profiles.\n\n'
    'Achievement Labs is an independent project. It is not affiliated with, endorsed by or connected to '
    'Gamerscore Labs, XAU Mobile, or any other app or project, or with Microsoft or Xbox. If you did not get '
    'this app from the GitHub releases page or the official Discord server, then you may have a compromised '
    'application.'
)


def key(version):
    return tuple(int(p) for p in version.split('.'))


def notes(body):
    """The release's bullet points, or its first paragraph after the title line."""
    lines = (body or '').replace('\r\n', '\n').split('\n')
    bullets = [l[2:].strip() for l in lines if l.startswith('- ')]
    if bullets:
        return '\n'.join('• ' + b for b in bullets)
    rest = '\n'.join(lines[1:]).strip().split('\n\n')[0].strip()
    return rest or 'Bug fixes and improvements.'


def versions(releases):
    found = {}
    for release in releases:
        if not isinstance(release, dict) or release.get('draft') is not False:
            continue
        body = release.get('body') or ''
        first = body.replace('\r\n', '\n').split('\n', 1)[0]
        for asset in release.get('assets') or []:
            match = ASSET.match(str(asset.get('name', '')))
            url = str(asset.get('browser_download_url', ''))
            size = asset.get('size')
            if not match or not DOWNLOAD.match(url) or not isinstance(size, int) or size <= 0:
                continue
            version = match.group(1)
            build = BUILD.search(first)
            entry = {
                'version': version,
                'buildVersion': build.group(1) if build else version,
                'date': release.get('published_at') or release.get('created_at'),
                'localizedDescription': notes(body),
                'downloadURL': url,
                'size': size,
                'minOSVersion': '17.0',
            }
            if version not in found:
                found[version] = entry
    return [found[v] for v in sorted(found, key=key, reverse=True)]


def source(releases):
    listed = versions(releases)
    if not listed:
        raise SystemExit('No published iOS IPA releases found.')
    return {
        'name': 'Achievement Labs',
        'identifier': 'org.achievementlabs.source',
        'subtitle': 'Official Achievement Labs iOS releases',
        'description': 'The official source for Achievement Labs. Releases come only from the Achievement-Labs/achievement-labs-mobile GitHub repository.',
        'iconURL': PAGES + '/icon.png',
        'website': 'https://github.com/' + REPO,
        'tintColor': '#86D7AC',
        'featuredApps': ['org.achievementlabs.mobile'],
        'apps': [{
            'name': 'Achievement Labs',
            'bundleIdentifier': 'org.achievementlabs.mobile',
            'developerName': 'Achievement Labs',
            'subtitle': 'Xbox achievements on the go',
            'localizedDescription': DESCRIPTION,
            'iconURL': PAGES + '/icon.png',
            'tintColor': '#86D7AC',
            'category': 'utilities',
            'versions': listed,
            'appPermissions': {
                'entitlements': [],
                'privacy': {
                    'NSCameraUsageDescription': 'Scan your own Achievement Labs sign-in, event-token and saved queue QR codes.',
                },
            },
        }],
        'news': [],
    }


def self_test():
    url = 'https://github.com/' + REPO + '/releases/download/ios-v{0}/AchievementLabs-iOS-{0}-UNSIGNED.ipa'
    sample = [
        {'draft': False, 'published_at': '2026-12-23T03:00:00Z', 'body': 'Achievement Labs iOS 0.14.1 (36)\r\n\r\n- Fixes tokens.\r\n- Adds a disclaimer.\r\n\r\nThe IPA is unsigned.',
         'assets': [{'name': 'AchievementLabs-iOS-0.14.1-UNSIGNED.ipa', 'browser_download_url': url.format('0.14.1'), 'size': 2165126},
                    {'name': 'SHA256.txt', 'browser_download_url': url.format('x'), 'size': 10}]},
        {'draft': False, 'published_at': '2026-12-10T00:00:00Z', 'body': 'Achievement Labs Android 0.8.0 (22)\n\n- Android only.',
         'assets': [{'name': 'AchievementLabs-Android-0.8.0.apk', 'browser_download_url': url.format('a'), 'size': 5}]},
        {'draft': True, 'body': 'Achievement Labs iOS 0.15.0 (37)', 'assets': [{'name': 'AchievementLabs-iOS-0.15.0-UNSIGNED.ipa', 'browser_download_url': url.format('0.15.0'), 'size': 9}]},
        {'draft': False, 'published_at': '2026-11-01T00:00:00Z', 'body': 'No build number here\n\nOlder notes.',
         'assets': [{'name': 'AchievementLabs-iOS-0.9.0-UNSIGNED.ipa', 'browser_download_url': url.format('0.9.0'), 'size': 100}]},
        {'draft': False, 'published_at': '2026-11-02T00:00:00Z', 'body': 'Fork (99)',
         'assets': [{'name': 'AchievementLabs-iOS-9.9.9-UNSIGNED.ipa', 'browser_download_url': 'https://github.com/someone/fork/releases/download/v/AchievementLabs-iOS-9.9.9-UNSIGNED.ipa', 'size': 100}]},
        {'draft': False, 'published_at': '2026-11-03T00:00:00Z', 'body': 'Achievement Labs iOS 0.14.0 (35)\n\n- Earlier.',
         'assets': [{'name': 'AchievementLabs-iOS-0.14.0-UNSIGNED.ipa', 'browser_download_url': url.format('0.14.0'), 'size': 2000000}]},
    ]
    out = source(sample)
    listed = out['apps'][0]['versions']
    assert [v['version'] for v in listed] == ['0.14.1', '0.14.0', '0.9.0'], listed  # newest first; no draft, Android or fork
    assert listed[0]['buildVersion'] == '36' and listed[0]['size'] == 2165126 and listed[0]['date'] == '2026-12-23T03:00:00Z'
    assert listed[0]['localizedDescription'] == '• Fixes tokens.\n• Adds a disclaimer.', listed[0]['localizedDescription']
    assert listed[2]['buildVersion'] == '0.9.0' and listed[2]['localizedDescription'] == 'Older notes.'
    assert all(v['downloadURL'].startswith('https://github.com/' + REPO + '/') for v in listed)
    assert out['apps'][0]['bundleIdentifier'] == 'org.achievementlabs.mobile'
    json.dumps(out)
    try:
        source([sample[1]])
    except SystemExit:
        pass
    else:
        raise AssertionError('a release list without iOS IPAs must fail')
    print('altstore_source self-test passed')


def main(argv):
    if argv[1:] == ['--self-test']:
        return self_test()
    if len(argv) != 3:
        raise SystemExit(__doc__)
    releases = json.loads(Path(argv[1]).read_text(encoding='utf-8'))
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    data = source(releases)
    (out / 'altstore.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    shutil.copyfile(ROOT / 'assets' / 'achievement-labs-icon.png', out / 'icon.png')
    print('Wrote altstore.json with versions: ' + ', '.join(v['version'] for v in data['apps'][0]['versions']))


if __name__ == '__main__':
    main(sys.argv)
