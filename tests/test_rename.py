import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import rename
except ModuleNotFoundError:
    rename = None


class RenameTest(unittest.TestCase):
    def test_title_directive_uses_happ_syntax_and_is_always_present(self):
        import base64
        for text in ['# profile-title: old\nvless://a@example.test:443#x\n', 'vless://a@example.test:443#x\n']:
            out = rename.transform(text).splitlines()
            titles = [line for line in out if line.startswith('#profile-title:')]
            self.assertEqual(len(titles), 1)
            self.assertEqual(base64.b64decode(titles[0].split('base64:', 1)[1]).decode(), '🌐 Белые списки')
            self.assertIn('#profile-update-interval: 1', out)

    def test_upstream_payload_size_and_empty_are_rejected(self):
        self.assertTrue(hasattr(rename, 'validate_source'), 'source validation not implemented')
        with self.assertRaises(ValueError):
            rename.validate_source('')
        with self.assertRaises(ValueError):
            rename.validate_source('<html>error</html>')

    def test_roundtrip_upstream_keeps_every_endpoint_in_order(self):
        from urllib.parse import unquote
        source = '# metadata\nvless://a@example.test:443?security=reality#%F0%9F%87%A9%F0%9F%87%AA\nhysteria2://b@example.test:444#X\ntrojan://c@example.test:445#%F0%9F%87%BA%F0%9F%87%B8\n'
        out = rename.transform(source)
        before = [x.partition('#')[0] for x in source.splitlines() if x.startswith(rename.SCHEMES)]
        after = [x.partition('#')[0] for x in out.splitlines() if x.startswith(rename.SCHEMES)]
        self.assertEqual(before, after)

    def test_refuses_unrecognized_uri_schemes(self):
        with self.assertRaises(ValueError):
            rename.transform('vless://a@example.test:443#x\nvmess://eyJ2IjoiMiJ9\n')

    def test_flag_anycast_and_provider_labels(self):
        from urllib.parse import unquote
        source = 'vless://a@example.test:443#%F0%9F%87%A9%F0%9F%87%AA%20Germany%20%5B%2ACIDR%5D\ntrojan://b@example.test:443#%F0%9F%8C%90%20Anycast%20%F0%9F%87%AE%F0%9F%87%B9%20%F0%9F%87%BA%F0%9F%87%B8%20VK\n'
        a, b = [unquote(x.partition('#')[2]) for x in rename.transform(source).splitlines() if x.startswith(rename.SCHEMES)]
        self.assertIn('🇩🇪 Германия', a)
        self.assertIn('🌐 Anycast 🇮🇹 🇺🇸 · VK', b)

    def test_preserves_credentials_and_unknown_country(self):
        self.assertIsNotNone(rename, 'transform not implemented')
        source = '# profile-update-interval: 1\nvless://abc@example.com:443?security=reality&sni=x%2By#%F0%9F%9B%B8%20%5B%2ACIDR%5D\n'
        output = rename.transform(source)
        entry = output.splitlines()[-1]
        self.assertEqual(entry.split('#')[0], source.splitlines()[-1].split('#')[0])
        self.assertIn('%F0%9F%8C%90', entry)
        self.assertIn('01', entry)


if __name__ == '__main__':
    unittest.main()
