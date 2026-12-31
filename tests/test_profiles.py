"""Profile boundaries: custom-only never adds AWAvenue, each scheme selects one source."""
from pathlib import Path
import sys
import unittest
import yaml
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import rules
from filter_profiles import FILTER_PROFILES, DEFAULT_PROFILE, profile_settings

class FilterProfileTests(unittest.TestCase):
    def test_all_schemes_generate_the_complete_matrix_without_cross_profile_rules(self):
        outputs = rules.prepare_outputs(ROOT)
        self.assertEqual(len(outputs), 180)
        settings = rules.load_yaml(ROOT / 'config/settings.yaml')['filter']
        personal = rules.load_yaml(ROOT / 'rules/custom.yaml')
        self.assertEqual(DEFAULT_PROFILE, 'ads-only')
        for path, text in outputs.items():
            profile = path.split('/')[0]
            rule_url = FILTER_PROFILES[profile]['ruleUrl']
            with self.subTest(path=path):
                primary = '🚀 故障转移' if Path(path).stem.endswith('-fallback') else '🚀 手动选择'
                platform = 'Stash' if '/subconverter-stash/' in path else 'Clash'
                base = f'https://raw.githubusercontent.com/forecho/broker-rules/main/rule/{platform}'
                routes = [('Broker', primary), ('Bank', '🎯 全球直连'), ('Topstep', '🎯 全球直连')]
                fmt = 'yaml' if path.endswith('.yaml') else 'stash' if platform == 'Stash' else 'ini'
                custom = rules._personal_for(personal, Path(path).stem, fmt)
                start = len(custom['before_filter']) + int(bool(rule_url)) + len(custom['after_filter'])
                self.assertEqual(text.count('forecho/broker-rules/'), 3)
                if profile == 'custom-only':
                    self.assertNotIn('AWAvenue-Ads-Rule', text)
                    self.assertNotIn(settings['name'], text)
                    self.assertNotIn(settings['group'], text)
                else:
                    self.assertIn(rule_url, text)
                    for other in FILTER_PROFILES.values():
                        if other['ruleUrl'] and other['ruleUrl'] != rule_url:
                            self.assertNotIn(other['ruleUrl'], text)
                if path.endswith('.yaml'):
                    config = yaml.safe_load(text)
                    self.assertEqual(config['rules'][0], 'DOMAIN,qlxft.ourduda.com,DIRECT')
                    self.assertEqual(config['rules'][start:start + 3],
                                     [f'RULE-SET,{name},{policy}' for name, policy in routes])
                    for name, _ in routes:
                        self.assertEqual(config['rule-providers'][name], {
                            'type': 'http', 'behavior': 'classical', 'format': 'yaml',
                            'url': f'{base}/{name}.yaml', 'path': f'./rule_provider/{name}.yaml',
                            'interval': 86400,
                        })
                    if rule_url:
                        self.assertEqual(config['proxy-groups'][-1]['name'], settings['group'])
                        self.assertEqual(config['rule-providers'][settings['name'] + '-' + profile]['url'], rule_url)
                else:
                    routing = [line for line in text.splitlines() if line.startswith('ruleset=')]
                    self.assertEqual(routing[0], 'ruleset=DIRECT,[]DOMAIN,qlxft.ourduda.com')
                    self.assertEqual(routing[start:start + 3], [
                        f'ruleset={policy},clash-classic:{base}/{name}.yaml,86400' for name, policy in routes
                    ])

    def test_category_mapping_matches_the_official_four_subscriptions(self):
        self.assertEqual(FILTER_PROFILES['ads-only']['categories'], ['ads'])
        self.assertTrue(FILTER_PROFILES['ads-unwanted']['ruleUrl'].endswith('-No.Privacy.yaml'))
        self.assertTrue(FILTER_PROFILES['ads-privacy']['ruleUrl'].endswith('-No.Unwelcome.yaml'))
        self.assertEqual(set(FILTER_PROFILES['full-protection']['categories']), {'ads','privacy','unwanted'})
        settings = rules.load_yaml(ROOT / 'config/settings.yaml')
        self.assertFalse(profile_settings(settings, 'custom-only')['filter']['enabled'])
        self.assertTrue(profile_settings(settings, 'ads-only')['filter']['enabled'])
        with self.assertRaises(ValueError):
            profile_settings({'ads': {'enabled': True}}, 'ads-only')
        with self.assertRaises(ValueError):
            rules.prepare_outputs(ROOT, profiles=['removed-profile'])
