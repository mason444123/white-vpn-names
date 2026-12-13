#!/usr/bin/env python3
"""Give public proxy endpoints clear labels without altering their connections."""
import base64
import collections
import re
from urllib.parse import quote, unquote

COUNTRIES = {'🇦🇹': 'Австрия', '🇧🇬': 'Болгария', '🇨🇭': 'Швейцария', '🇩🇪': 'Германия', '🇫🇮': 'Финляндия', '🇫🇷': 'Франция', '🇬🇧': 'Великобритания', '🇮🇹': 'Италия', '🇳🇱': 'Нидерланды', '🇳🇴': 'Норвегия', '🇵🇱': 'Польша', '🇷🇺': 'Россия', '🇸🇬': 'Сингапур', '🇹🇷': 'Турция', '🇺🇸': 'США'}
SCHEMES = ('vless://', 'trojan://', 'hysteria2://', 'ss://', 'tuic://')


def validate_source(source):
    if len(source.encode('utf-8')) > 2_000_000 or not any(line.startswith(SCHEMES) for line in source.splitlines()):
        raise ValueError('empty, invalid or oversized upstream')
    return source


def transform(source):
    validate_source(source)
    counter = collections.Counter()
    title = base64.b64encode('🌐 Белые списки'.encode('utf-8')).decode('ascii')
    result = ['#profile-title: base64:' + title, '#profile-update-interval: 1']
    for raw in source.splitlines():
        if re.match(r'^#\s*(profile-title|profile-update-interval)\s*:', raw, re.I):
            continue
        if not raw.startswith(SCHEMES):
            if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*://', raw):
                raise ValueError('unsupported endpoint scheme')
            result.append(raw)
            continue
        base, sep, oldname = raw.partition('#')
        name = unquote(oldname)
        flags = re.findall(r'[🇦-🇿]{2}', name)
        if 'Anycast' in name or len(set(flags)) > 1:
            region = '🌐 Anycast'
            if flags:
                region += ' ' + ' '.join(dict.fromkeys(flags))
        elif flags:
            flag = flags[0]
            region = flag + ' ' + COUNTRIES.get(flag, 'Регион')
        else:
            region = '🌐 Регион неизвестен'
        provider = ' · VK' if re.search(r'\bVK\b', name, re.I) else ''
        counter[region + provider] += 1
        label = f'{region}{provider} · {counter[region + provider]:02d}'
        result.append(base + '#' + quote(label, safe=''))
    if not sum(counter.values()):
        raise ValueError('no supported endpoints')
    return '\n'.join(result) + '\n'


def main():
    import os
    import pathlib
    import tempfile
    import urllib.request
    url = 'https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/WHITE-CIDR-RU-all.txt'
    req = urllib.request.Request(url, headers={'User-Agent': 'white-vpn-names/1.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = response.read(2_000_001)
    source = raw.decode('utf-8-sig')
    output = transform(source)
    source_urls = [x.partition('#')[0] for x in source.splitlines() if x.startswith(SCHEMES)]
    output_urls = [x.partition('#')[0] for x in output.splitlines() if x.startswith(SCHEMES)]
    if source_urls != output_urls:
        raise ValueError('endpoint parameters changed')
    target = pathlib.Path(__file__).parent / 'WHITE-CIDR-RU-renamed.txt'
    temp = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=target.parent, delete=False) as f:
            temp = f.name
            f.write(output)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, target)
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)
    print('validated_and_written', len(output_urls))


if __name__ == '__main__':
    main()
