"""Remote financial rules shared by the YAML and INI generators."""
from typing import NamedTuple


class ClassicalRuleSet(NamedTuple):
    name: str
    policy: str
    url: str
    interval: int = 86400


def finance_rulesets(primary: str, *, stash: bool = False) -> tuple[ClassicalRuleSet, ...]:
    platform = 'Stash' if stash else 'Clash'
    base = f'https://raw.githubusercontent.com/forecho/broker-rules/main/rule/{platform}'
    # Broker has specific subdomains of appsflyersdk.com, which Bank matches in full.
    return (
        ClassicalRuleSet('Broker', primary, f'{base}/Broker.yaml'),
        ClassicalRuleSet('Bank', '🎯 全球直连', f'{base}/Bank.yaml'),
        ClassicalRuleSet('Topstep', '🎯 全球直连', f'{base}/Topstep.yaml'),
    )
